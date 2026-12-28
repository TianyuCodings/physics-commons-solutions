#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005714 (PC-5714):
Microscopic coupled-channel mechanisms of magnetic Feshbach resonances in
ultracold alkali atom-dimer and dimer-dimer collisions.

Uses ONLY Python 3 standard library, numpy, and scipy (zero network calls,
zero external data file dependencies). Every spectroscopic constant and
experimental resonance parameter is taken verbatim from directly opened
primary sources cited in SOLUTION.md.
"""

import time
from math import factorial
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, minimize
from scipy.special import gamma as gamma_fn
from scipy.stats import f as f_dist, mannwhitneyu

T_START = time.perf_counter()

# ============================================================================
# Exact CODATA / atomic constants
# ============================================================================
H_PLANCK = 6.62607015e-34           # J s
HBAR = H_PLANCK / (2.0 * np.pi)     # J s
KB = 1.380649e-23                   # J / K
AMU_KG = 1.66053906660e-27          # kg / u
AMU_TO_ME = 1822.888486209          # m_e / u
A0_M = 5.29177210903e-11            # m / a_0
HARTREE_MHZ = 6.579683920502e9      # MHz / E_h
HARTREE_CM1 = 219474.6313632        # cm^-1 / E_h
CM1_TO_MHZ = HARTREE_MHZ / HARTREE_CM1
MHZ_TO_UK = (H_PLANCK * 1e6 / KB) * 1e6     # 47.9924307 uK / MHz
MU_B_MHZ_G = 1.39962449361          # MHz / G
MU_B_CM1_G = MU_B_MHZ_G / CM1_TO_MHZ
G_S = 2.00231930436                 # electron spin g-factor
E_A0_TO_DEBYE = 2.541746473         # Debye / (e a_0)
AU_EFIELD_KVCM = 5.14220674763e6    # (kV/cm) per a.u. electric field

# Atomic masses (u)
M_6LI = 6.0151228874
M_23NA = 22.9897692820
M_39K = 38.9637064864
M_40K = 39.96399848


def trapz_compat(y, x):
    return np.trapezoid(y, x) if hasattr(np, "trapezoid") else np.trapz(y, x)


# ============================================================================
# Shared exact Racah angular-momentum algebra (Wigner 3j, 6j, Percival-Seaton)
# ============================================================================
def w3j(j1, j2, j3, m1, m2, m3):
    if m1 + m2 + m3 != 0:
        return 0.0
    if abs(m1) > j1 or abs(m2) > j2 or abs(m3) > j3:
        return 0.0
    if j3 < abs(j1 - j2) or j3 > j1 + j2:
        return 0.0
    j1, j2, j3, m1, m2, m3 = int(j1), int(j2), int(j3), int(m1), int(m2), int(m3)
    tri = (
        factorial(j1 + j2 - j3)
        * factorial(j1 - j2 + j3)
        * factorial(-j1 + j2 + j3)
        / factorial(j1 + j2 + j3 + 1)
    )
    pref = (-1) ** (j1 - j2 - m3) * np.sqrt(
        tri
        * factorial(j1 + m1)
        * factorial(j1 - m1)
        * factorial(j2 + m2)
        * factorial(j2 - m2)
        * factorial(j3 + m3)
        * factorial(j3 - m3)
    )
    t_min = max(0, j2 - j3 - m1, j1 - j3 + m2)
    t_max = min(j1 + j2 - j3, j1 - m1, j2 + m2)
    s = sum(
        (-1) ** t
        / (
            factorial(t)
            * factorial(j3 - j2 + t + m1)
            * factorial(j3 - j1 + t - m2)
            * factorial(j1 + j2 - j3 - t)
            * factorial(j1 - t - m1)
            * factorial(j2 - t + m2)
        )
        for t in range(t_min, t_max + 1)
    )
    return pref * s


def w6j(j1, j2, j3, j4, j5, j6):
    def td(a, b, c):
        if c < abs(a - b) or c > a + b:
            return None
        return np.sqrt(
            factorial(a + b - c)
            * factorial(a - b + c)
            * factorial(-a + b + c)
            / factorial(a + b + c + 1)
        )

    d1, d2, d3, d4 = td(j1, j2, j3), td(j1, j5, j6), td(j4, j2, j6), td(j4, j5, j3)
    if None in (d1, d2, d3, d4):
        return 0.0
    t_min = max(j1 + j2 + j3, j1 + j5 + j6, j4 + j2 + j6, j4 + j5 + j3)
    t_max = min(j1 + j2 + j4 + j5, j2 + j3 + j5 + j6, j3 + j1 + j6 + j4)
    s = sum(
        ((-1) ** t * factorial(t + 1))
        / (
            factorial(t - j1 - j2 - j3)
            * factorial(t - j1 - j5 - j6)
            * factorial(t - j4 - j2 - j6)
            * factorial(t - j4 - j5 - j3)
            * factorial(j1 + j2 + j4 + j5 - t)
            * factorial(j2 + j3 + j5 + j6 - t)
            * factorial(j3 + j1 + j6 + j4 - t)
        )
        for t in range(t_min, t_max + 1)
    )
    return d1 * d2 * d3 * d4 * s


def pk_me(np_, Lp, n, L, N, k):
    """Exact Percival-Seaton matrix element <n' L' N | P_k(cos theta) | n L N>."""
    return (
        (-1) ** (n + np_ + N)
        * np.sqrt((2 * np_ + 1) * (2 * n + 1) * (2 * Lp + 1) * (2 * L + 1))
        * w3j(np_, k, n, 0, 0, 0)
        * w3j(Lp, k, L, 0, 0, 0)
        * w6j(np_, Lp, N, L, n, k)
    )


def cos_theta_r_me(np_, Lp, Np, n, L, N, M):
    """Exact matrix element <n' L' N' M | cos(theta_r) | n L N M>."""
    if Lp != L:
        return 0.0
    return (
        (-1) ** (Np - M + L + N + 1)
        * np.sqrt((2 * Np + 1) * (2 * N + 1) * (2 * np_ + 1) * (2 * n + 1))
        * w3j(Np, 1, N, -M, 0, M)
        * w6j(np_, Np, L, N, n, 1)
        * w3j(np_, 1, n, 0, 0, 0)
    )


# ============================================================================
# Shared exact 1D -C6/R^6 normalized Magnus propagator
# ============================================================================
def vdw_scales(mu_au, C6_au):
    R6 = (2.0 * mu_au * C6_au) ** 0.25
    abar = (2.0 * np.pi / gamma_fn(0.25) ** 2) * R6
    Ebar_MHz = (1.0 / (2.0 * mu_au * abar**2)) * HARTREE_MHZ
    return R6, abar, Ebar_MHz


def magnus_1d(x_grid, eps, L, y0, inward=False):
    xs = x_grid[::-1] if inward else x_grid
    u, up = 1.0, y0
    hs = xs[1:] - xs[:-1]
    xms = 0.5 * (xs[1:] + xs[:-1])
    k2s = eps + xms ** (-6) - L * (L + 1) * xms ** (-2)
    for h, k2 in zip(hs, k2s):
        if k2 > 0.0:
            k = k2**0.5
            kh = k * h
            c, s = np.cos(kh), np.sin(kh)
            un = c * u + (s / k) * up
            upn = -k * s * u + c * up
        elif k2 < 0.0:
            kap = (-k2) ** 0.5
            kh = kap * h
            c, s = np.cosh(kh), np.sinh(kh)
            un = c * u + (s / kap) * up
            upn = kap * s * u + c * up
        else:
            un = u + h * up
            upn = up
        nrm = (un * un + upn * upn) ** 0.5
        u, up = un / nrm, upn / nrm
    return u, up


# ============================================================================
# PILLAR 1A: 39K + 23Na39K Coupled-Channel Parity & Anisotropic Stark Analysis
#            (Borgloh et al., Feb 2026, arXiv:2602.23929)
# ============================================================================
def run_pillar_1a():
    print("=" * 78)
    print("PILLAR 1A: 39K + 23Na39K Parity-Allowed (n,L)N Coupled-Channel Stark Analysis")
    print("=" * 78)

    # Constants from Zuchowski et al. (1302.2746) & Aldegunde & Hutson (1708.05734)
    mu_39 = (M_39K * (M_23NA + M_39K)) / (M_23NA + 2 * M_39K) * AMU_TO_ME
    B0_40_MHz = 2821.7297  # 1708.05734
    mu_dim40 = M_23NA * M_40K / (M_23NA + M_40K)
    mu_dim39 = M_23NA * M_39K / (M_23NA + M_39K)
    B0_39_MHz = B0_40_MHz * (mu_dim40 / mu_dim39)  # 2848.18 MHz
    d_au = 2.72 / E_A0_TO_DEBYE
    C60 = 5698.0
    C6_ind = 334.0
    C6_disp = 5364.0
    alpha_bar, d_alpha = 358.1, 247.2  # FF-CCSD(T), 1302.2746
    C62_nom = C6_ind + (d_alpha / (3.0 * alpha_bar)) * C6_disp  # 1568.3 a.u.
    drop_0_90 = 1.5 * C62_nom / (C60 + C62_nom)  # 32.4% vs Shammout 2303.11891 ~30%

    print(f"B0(23Na39K) = {B0_39_MHz:.2f} MHz, C6,0 = {C60:.0f} a.u., C6,2 = {C62_nom:.1f} a.u. (0->90 deg drop = {drop_0_90*100:.1f}%)")
    assert abs(C62_nom - 1568.3) < 0.2
    assert abs(drop_0_90 - 0.324) < 0.005

    # Exact verification of Percival-Seaton P2 diagonal values for (n=1, L=1)
    p2_vals = [pk_me(1, 1, 1, 1, N, 2) for N in (0, 1, 2)]
    assert np.allclose(p2_vals, [0.4, -0.2, 0.04], atol=1e-12)

    # Free Na39K Stark shifts at E = 0.40 kV/cm (within Borgloh's 0-0.48 kV/cm range)
    def free_stark(E_kvcm, nmax=8):
        E_au = E_kvcm / AU_EFIELD_KVCM
        out = {}
        for m in (0, 1):
            ns = list(range(m, nmax + 1))
            H = np.zeros((len(ns), len(ns)))
            for i, n in enumerate(ns):
                H[i, i] = B0_39_MHz * n * (n + 1)
                for j, np_ in enumerate(ns):
                    if abs(np_ - n) == 1:
                        c1 = (
                            (-1) ** (np_ - m)
                            * np.sqrt((2 * np_ + 1) * (2 * n + 1))
                            * w3j(np_, 1, n, -m, 0, m)
                            * w3j(np_, 1, n, 0, 0, 0)
                        )
                        H[i, j] -= d_au * E_au * HARTREE_MHZ * c1
            out[m] = eigh(H, eigvals_only=True)
        return out[0][0], out[0][1] - 2 * B0_39_MHz, out[1][0] - 2 * B0_39_MHz

    dE00, dE10, dE11 = free_stark(0.40)
    print(f"Free Na39K Stark at 0.40 kV/cm: dE(0,0)={dE00:.4f}, dE(1,0)={dE10:+.4f}, dE(1,+-1)={dE11:+.4f} MHz")

    # Exact zero-parameter Clebsch-Gordan recoupling ratios in pure (n=1, L=1) manifold
    cg_ratios = {}
    for N in (0, 1, 2):
        for M in range(N + 1):
            # p(m_n=0) = |<1,0; 1,M | N,M>|^2 = (2N+1) * w3j(1,1,N,0,M,-M)^2
            p0 = (2 * N + 1) * w3j(1, 1, N, 0, M, -M) ** 2
            # Relative to free (1,0): p0*(+1) + (1-p0)*(-1/2)
            r10 = p0 - 0.5 * (1.0 - p0)
            r11 = -2.0 * r10
            cg_ratios[(N, M)] = (p0, r10, r11)
    assert abs(cg_ratios[(2, 0)][1] - 0.500) < 1e-12
    assert abs(cg_ratios[(1, 0)][2] - 1.000) < 1e-12
    assert abs(cg_ratios[(1, 1)][2] - (-0.500)) < 1e-12
    assert abs(cg_ratios[(2, 2)][2] - 1.000) < 1e-12
    print("Zero-parameter Clebsch-Gordan (n=1,L=1) exact ratios:")
    print(f"  |(1,1) N=2, M=0>:  mu_rel^2(1,0)   = {cg_ratios[(2,0)][1]:+.3f} (Res L obs: 0.51 +- 0.05)")
    print(f"  |(1,1) N=1, M=0>:  mu_rel^2(1,+-1) = {cg_ratios[(1,0)][2]:+.3f} (|1,0>_Ks obs: 1.11 +- 0.07)")
    print(f"  |(1,1) N=1, M=-1>: mu_rel^2(1,+-1) = {cg_ratios[(1,1)][2]:+.3f} (WRONG SIGN -> rules out Borgloh dm_mol=0!)")
    print(f"  |(1,1) N=2, M=-2>: mu_rel^2(1,+-1) = {cg_ratios[(2,2)][2]:+.3f}")

    # Exact radial expectations of bin-2/3 (L=1) state at Borgloh binding energies (5.49, 5.62, 5.96 GHz below n=1)
    R = np.linspace(15.0, 90.0, 260)
    dR = R[1] - R[0]
    idx = np.arange(len(R))
    diff = idx[:, None] - idx[None, :]
    with np.errstate(divide="ignore"):
        T_rad = np.where(diff == 0, np.pi**2 / 3.0, 2.0 * ((-1.0) ** diff) / (diff**2)) / (2.0 * mu_39 * dR**2)

    radial_B = []
    for name, Eb_target in [("Res H", 5490.5), ("|1,0>_Ks", 5616.7), ("Res L", 5957.9)]:
        best = None
        for R_w in np.linspace(15.5, 19.0, 36):
            V0 = -C60 / R**6 + (C60 * R_w**6) / R**12 + 2.0 / (2.0 * mu_39 * R**2)
            ev, vec = eigh(T_rad + np.diag(V0))
            bnds = ev[ev < 0] * HARTREE_MHZ
            k = int(np.argmin(np.abs(bnds + Eb_target)))
            err = abs(bnds[k] + Eb_target)
            if best is None or err < best[0]:
                psi2 = vec[:, k] ** 2
                R_avg = float(np.sum(psi2 * R))
                B_avg = float(np.sum(psi2 / (2.0 * mu_39 * R**2)) * HARTREE_MHZ)
                V2_outer = float(-C62_nom / R_avg**6 * HARTREE_MHZ)
                P_sr = float(np.sum(psi2[R < 20.0]))
                best = (err, R_avg, B_avg, V2_outer, P_sr)
        radial_B.append(best[2])
        print(f"  Radial DVR ({name:8s}, Eb={Eb_target:.1f} MHz): <R>={best[1]:.1f} a0, B_cplx={best[2]:.1f} MHz, -C62/<R>^6={best[3]:.0f} MHz, P(R<20)={best[4]:.3f}")
    B_cplx_mean = float(np.mean(radial_B))

    # Coupled-channel angular Stark Hamiltonian H = B0*n(n+1) + B_cplx*L(L+1) + V2*P2 + V1*P1 - d*E*cos(theta_r)
    def angular_cc(M_fixed, V2_MHz, B_cplx=62.1, V1_MHz=0.0, nmax=5, Lmax=5, E_kvcm=0.40):
        chans = [
            (n, L, N)
            for n in range(nmax + 1)
            for L in range(Lmax + 1)
            for N in range(abs(n - L), n + L + 1)
            if abs(M_fixed) <= N <= max(nmax, Lmax) + 1
        ]
        nch = len(chans)
        H0 = np.zeros((nch, nch))
        HE = np.zeros((nch, nch))
        dE_fac = d_au * (E_kvcm / AU_EFIELD_KVCM) * HARTREE_MHZ
        for i, (ni, Li, Ni) in enumerate(chans):
            H0[i, i] = B0_39_MHz * ni * (ni + 1) + B_cplx * Li * (Li + 1)
            for j in range(i, nch):
                nj, Lj, Nj = chans[j]
                if Ni == Nj:
                    p2 = pk_me(ni, Li, nj, Lj, Ni, 2)
                    if p2 != 0.0:
                        H0[i, j] += V2_MHz * p2
                        if j != i:
                            H0[j, i] += V2_MHz * p2
                    if V1_MHz != 0.0:
                        p1 = pk_me(ni, Li, nj, Lj, Ni, 1)
                        if p1 != 0.0:
                            H0[i, j] += V1_MHz * p1
                            if j != i:
                                H0[j, i] += V1_MHz * p1
                if abs(ni - nj) == 1 and Li == Lj and abs(Ni - Nj) <= 1:
                    c = cos_theta_r_me(ni, Li, Ni, nj, Lj, Nj, M_fixed)
                    if c != 0.0:
                        HE[i, j] -= dE_fac * c
                        if j != i:
                            HE[j, i] -= dE_fac * c
        ev0, vec0 = eigh(H0)
        evE, vecE = eigh(H0 + HE)
        res = {}
        for k in range(nch):
            wts = vec0[:, k] ** 2
            w_even = sum(wts[i] for i, (n, L, N) in enumerate(chans) if (n + L) % 2 == 0)
            w_n1 = sum(wts[i] for i, (n, L, N) in enumerate(chans) if n == 1)
            if w_even > 0.999 and w_n1 > 0.6:
                dom = chans[int(np.argmax(wts))]
                if dom[2] <= 2:
                    w11 = sum(wts[i] for i, (n, L, N) in enumerate(chans) if n == 1 and L == 1)
                    w13 = sum(wts[i] for i, (n, L, N) in enumerate(chans) if n == 1 and L == 3)
                    kE = int(np.argmax(np.abs(vecE.T @ vec0[:, k])))
                    dE = evE[kE] - ev0[k]
                    res[(dom[2], dom[1])] = (ev0[k] - 2 * B0_39_MHz, w_n1, w11, w13, dE / dE10, dE / dE11)
        return res

    # Verify N=1 angular-momentum parity protection across V2 in [-5000, -100] MHz
    print("\nCoupled-channel Stark ratios (nmax=Lmax=5, B_cplx=62.1 MHz, E=0.40 kV/cm):")
    n1_m0_vals = []
    for V2 in (-100.0, -500.0, -1500.0, -2800.0, -4600.0):
        r0 = angular_cc(0, V2, B_cplx_mean, nmax=5, Lmax=5)
        r1 = angular_cc(1, V2, B_cplx_mean, nmax=5, Lmax=5)
        r2 = angular_cc(2, V2, B_cplx_mean, nmax=5, Lmax=5)
        n1_m0_vals.append(r0[(1, 1)][5])
        print(
            f"  V2={V2:+6.0f} MHz | N=1,M=0 mu2(1,+-1)={r0[(1,1)][5]:+.4f} (w11={r0[(1,1)][2]:.3f}) | "
            f"N=1,M=1 mu2(1,+-1)={r1[(1,1)][5]:+.4f} | "
            f"N=2,M=1 mu2(1,0)={r1[(2,1)][4]:+.4f} (w13={r1[(2,1)][3]:.3f}) | "
            f"N=0,M=0 mu2(1,0)={r0[(0,1)][4]:+.4f} | N=2,M=2 mu2(1,+-1)={r2[(2,1)][5]:+.4f}"
        )

    # Assertions for Pillar 1A key claims
    assert all(0.999 <= v <= 1.010 for v in n1_m0_vals), "N=1,M=0 must be protected near +1.00!"
    r1_2800 = angular_cc(1, -2800.0, B_cplx_mean, nmax=5, Lmax=5)
    assert abs(r1_2800[(2, 1)][4] - 0.51) < 0.05, "N=2,M=-1 must match Res L (0.51+-0.05) at V2=-2.8 GHz!"
    assert r1_2800[(1, 1)][5] < 0.0, "N=1,M=-1 has wrong Stark sign at V2=-2.8 GHz!"
    r0_4600 = angular_cc(0, -4600.0, B_cplx_mean, nmax=5, Lmax=5)
    assert abs(r0_4600[(0, 1)][4] - 0.51) < 0.05, "N=0,M=0 matches Res L at strong V2=-4.6 GHz!"

    # Basis truncation check (nmax=Lmax = 2, 3, 4, 5) at V2 = -2500 MHz
    print("\nBasis truncation convergence (V2=-2500 MHz, M=0):")
    conv_n2 = {}
    for nm in (2, 3, 4, 5):
        rm = angular_cc(0, -2500.0, B_cplx_mean, nmax=nm, Lmax=nm)
        conv_n2[nm] = rm[(2, 1)][4]
        print(f"  nmax=Lmax={nm}: N=0 mu2(1,0)={rm[(0,1)][4]:+.4f} | N=1 mu2(1,+-1)={rm[(1,1)][5]:+.4f} | N=2(L=1) mu2(1,0)={rm[(2,1)][4]:+.4f}")
    jump_2_3 = (conv_n2[3] - conv_n2[2]) / conv_n2[2]
    diff_4_5 = abs(conv_n2[5] - conv_n2[4])
    print(f"  L=3 truncation jump (nmax 2->3): {jump_2_3*100:+.1f}%; convergence (4->5): {diff_4_5:.4f}")
    assert jump_2_3 > 0.30 and diff_4_5 < 0.005


# ============================================================================
# PILLAR 1B: 40K + 23Na40K Exact Magnus-Wronskian QDT, WKB No-Go, Low-Field
#            Drift & Su 2022/2025 Photoexcitation Widths
# ============================================================================
def run_pillar_1b():
    print("\n" + "=" * 78)
    print("PILLAR 1B: 40K + 23Na40K Single-Channel No-Go, Low-Field Drift & Broad Resonances")
    print("=" * 78)

    mu_40 = (M_40K * (M_23NA + M_40K)) / (M_23NA + 2 * M_40K) * AMU_TO_ME
    C6_40 = 5698.0
    R6_40, abar_40, Ebar_40 = vdw_scales(mu_40, C6_40)
    EBAR_OVER_E6 = (R6_40 / abar_40) ** 2
    print(f"40K+Na40K: R6={R6_40:.2f} a0, abar={abar_40:.2f} a0 ({abar_40*0.529177:.2f} A), Ebar={Ebar_40:.3f} MHz")
    assert abs(abar_40 * 0.529177 - 38.0) < 0.1 and abs(Ebar_40 - 14.34) < 0.05

    # Exact Magnus-Wronskian solver on -C6/R^6
    X_MIN, X_M = 0.07, 0.45
    X_ZERO = np.geomspace(X_MIN, 25.0, 1200)
    X_IN = np.geomspace(X_MIN, X_M, 420)

    def a_from_Phi(Phi):
        th = Phi - 0.5 / X_MIN**2
        y0 = 1.5 / X_MIN + (1.0 / X_MIN**3) / np.tan(th)
        u, up = magnus_1d(X_ZERO, 0.0, 0, y0, inward=False)
        return (25.0 - u / up) / (abar_40 / R6_40)

    Phi0_cal = (0.0 - np.arctan(1.0 - a_from_Phi(0.0))) % np.pi
    max_gf_err = max(abs(a_from_Phi(p) - (1.0 - np.tan(p - Phi0_cal))) for p in (0.3, 1.1, 2.2))
    print(f"Gribakin-Flambaum calibration: Phi0={Phi0_cal:.5f} (3pi/8={3*np.pi/8:.5f}), max err={max_gf_err:.2e}")
    assert abs(Phi0_cal - 3 * np.pi / 8) < 0.005 and max_gf_err < 0.02

    def wronskian(E_ebar, a_over_abar, L, dPhi=0.0):
        Phi = Phi0_cal + np.arctan(1.0 - a_over_abar) + dPhi
        th = Phi - 0.5 / X_MIN**2
        y0 = 1.5 / X_MIN + (1.0 / X_MIN**3) / np.tan(th)
        eps = -E_ebar * EBAR_OVER_E6
        kap = (-eps) ** 0.5
        x_out = np.geomspace(X_M, max(3.5, X_M + 15.0 / kap), 300)
        uL, upL = magnus_1d(X_IN, eps, L, y0, inward=False)
        uR, upR = magnus_1d(x_out, eps, L, -kap, inward=True)
        return uL * upR - upL * uR

    def find_bins(a_over_abar, L, n_bins=2, dPhi=0.0):
        eg = np.geomspace(0.05, 1200.0, 110)
        ws = [wronskian(e, a_over_abar, L, dPhi) for e in eg]
        roots = []
        for i in range(len(eg) - 1):
            if ws[i] * ws[i + 1] < 0:
                roots.append(brentq(wronskian, eg[i], eg[i + 1], args=(a_over_abar, L, dPhi), xtol=1e-8))
                if len(roots) >= n_bins:
                    break
        return roots

    # Verify Frye & Hutson (2212.08030) exact bin boundaries
    b_L0 = find_bins(1e8, 0, 1)[0]
    b_L1 = find_bins(2.0, 1, 1)[0]
    b_L2 = find_bins(1.0, 2, 1)[0]
    print(f"vdW bin-1 boundaries (E/Ebar): L=0:{b_L0:.2f} (FH:36.1), L=1:{b_L1:.2f} (FH:61.7), L=2:{b_L2:.2f} (FH:93.4)")
    assert abs(b_L0 - 36.1) < 0.3 and abs(b_L1 - 61.7) < 0.5 and abs(b_L2 - 93.4) < 0.8

    # Single-channel (n=0) bound states + Monte Carlo C6 (+-5%) and a_bg (+-1 sigma) propagation
    rng = np.random.default_rng(42)
    for label, abg, abg_err in [("Su 2022 (-692+-36 a0)", -692.0, 36.0), ("Su 2025 (-2902+-182 a0)", -2902.0, 182.0)]:
        print(f"  {label}:")
        for L in (0, 1, 2, 3):
            r0 = find_bins(abg / abar_40, L, 2)
            mc = []
            for _ in range(80):
                c6_s = C6_40 * (1.0 + 0.05 * rng.normal())
                abg_s = abg + abg_err * rng.normal()
                _, ab_s, eb_s = vdw_scales(mu_40, c6_s)
                e_s = brentq(wronskian, r0[0] * 0.8, r0[0] * 1.2, args=(abg_s / ab_s, L, 0.0), xtol=1e-6)
                mc.append(e_s * eb_s)
            eb1 = r0[0] * Ebar_40
            print(f"    L={L}: bin1 = {eb1:5.1f} +- {np.std(mc):4.1f} MHz | bin2 = {r0[1]*Ebar_40:6.1f} MHz")
            if L <= 2:
                assert eb1 > 300.0, "Single-channel L<=2 bin1 must lie >300 MHz below threshold!"

    # WKB short-range centrifugal phase shift on deep D_e = 7125 cm^-1 well
    D_e_au = 7125.0 / HARTREE_CM1
    R_grid = np.linspace(6.0, X_MIN * R6_40, 1500)
    V_sr = -1.0 / (1.0 / D_e_au + R_grid**6 / C6_40)
    k0 = np.sqrt(2.0 * mu_40 * (-V_sr))
    print("Short-range WKB centrifugal phase shift vs required phase shift to hit 7.5 MHz (Su 2022 a_bg):")
    for L in (1, 2, 3):
        kL = np.sqrt(np.maximum(0.0, 2.0 * mu_40 * (-V_sr) - (L + 0.5) ** 2 / R_grid**2))
        dphi_cent = float(trapz_compat(k0 - kL, R_grid))
        dphis = np.linspace(-np.pi, 0.0, 150)
        ws = [wronskian(7.5 / Ebar_40, -692.0 / abar_40, L, dp) for dp in dphis]
        req = None
        for i in range(len(dphis) - 1):
            if ws[i] * ws[i + 1] < 0:
                req = abs(brentq(lambda dp: wronskian(7.5 / Ebar_40, -692.0 / abar_40, L, dp), dphis[i], dphis[i + 1]))
                break
        ratio = req / dphi_cent
        print(f"  L={L}: dPhi_cent={dphi_cent:.4f} rad, required={req:.3f} rad ({req/np.pi:.3f} pi) -> {ratio:.0f}x too small!")
        if L <= 2:
            assert ratio > 180.0

    # Exact 40K Breit-Rabi and all 28 low-field resonances from Wang et al. NJP 2021 (2103.07130 Table II)
    I_40K = 4.0
    A_HF_40K = -285.7308
    G_I_40K = -1.2981 / (4.0 * 1836.15267343)

    def br_40K(f, mf, B, A_hf=A_HF_40K):
        if abs(mf) == 4.5:
            ms = 0.5 if mf > 0 else -0.5
            mi = mf - ms
            return A_hf * mi * ms + (G_S * ms - G_I_40K * mi) * MU_B_MHZ_G * B
        mi1, ms1 = mf - 0.5, 0.5
        mi2, ms2 = mf + 0.5, -0.5
        h11 = A_hf * mi1 * ms1 + (G_S * ms1 - G_I_40K * mi1) * MU_B_MHZ_G * B
        h22 = A_hf * mi2 * ms2 + (G_S * ms2 - G_I_40K * mi2) * MU_B_MHZ_G * B
        h12 = 0.5 * A_hf * np.sqrt((I_40K - mi1) * (I_40K + mi1 + 1.0))
        tr = 0.5 * (h11 + h22)
        rad = np.sqrt(0.25 * (h11 - h22) ** 2 + h12**2)
        return tr - rad if f == 4.5 else tr + rad

    # Verbatim 28 low-field resonances (mf_in, B0_G, delta_G, mf_res, M_N) from Wang 2021 (2103.07130) Table II
    wang_low = [
        (-4.5, 20.9, 3.2, -3.5, 0), (-4.5, 19.4, 2.6, -3.5, 0), (-4.5, 19.0, 1.0, -3.5, 0),
        (-4.5, 21.8, 3.9, -3.5, 0), (-4.5, 19.3, 5.4, -3.5, 0), (-4.5, 19.3, 2.9, -3.5, 0),
        (-4.5, 16.6, 0.7, -3.5, -1), (-4.5, 20.9, 3.9, -3.5, 0), (-4.5, 17.1, 0.9, -3.5, -1),
        (-4.5, 20.1, 1.7, -3.5, 0),
        (-3.5, 19.6, 2.0, -2.5, -1), (-3.5, 22.4, 2.8, -2.5, 0), (-3.5, 23.6, 3.6, -2.5, 0),
        (-3.5, 24.3, 2.5, -2.5, 0), (-3.5, 23.5, 5.2, -2.5, 0), (-3.5, 22.9, 5.9, -2.5, 0),
        (-3.5, 23.1, 4.0, -2.5, 0), (-3.5, 24.8, 5.7, -2.5, 0), (-3.5, 19.8, 0.6, -2.5, -1),
        (-3.5, 24.9, 1.5, -2.5, 0),
        (-2.5, 26.8, 3.9, -1.5, 0), (-2.5, 29.7, 5.2, -1.5, 0), (-2.5, 31.7, 1.9, -1.5, 0),
        (-2.5, 26.1, 4.9, -1.5, 0), (-2.5, 27.2, 1.0, -1.5, 0), (-2.5, 25.1, 0.4, -1.5, -1),
        (-2.5, 29.7, 3.0, -1.5, 0), (-2.5, 31.2, 3.1, -1.5, 0),
    ]
    assert len(wang_low) == 28

    def fit_low(mode):
        if mode == "free":
            def loss(p):
                errs = []
                for mfi, Bexp, _, mfr, mn in wang_low:
                    Eb = p[0] if mn == 0 else p[1]
                    f = lambda B: (br_40K(4.5, mfr, B) - br_40K(4.5, mfr, 0.0)) - (br_40K(4.5, mfi, B) - br_40K(4.5, mfi, 0.0)) - Eb
                    errs.append((brentq(f, 0.01, 100.0) - Bexp) ** 2)
                return np.sqrt(np.mean(errs))
            res = minimize(loss, [7.2, 5.9], method="Nelder-Mead")
        elif mode == "g_eff":
            def loss(p):
                EbA, EbB, g_eff = p
                errs = []
                for mfi, Bexp, _, mfr, mn in wang_low:
                    Eb = EbA if mn == 0 else EbB
                    f = lambda B: g_eff * mfr * MU_B_MHZ_G * B - (br_40K(4.5, mfi, B) - br_40K(4.5, mfi, 0.0)) - Eb
                    if f(0.01) * f(100.0) > 0:
                        return 1e6
                    errs.append((brentq(f, 0.01, 100.0) - Bexp) ** 2)
                return np.sqrt(np.mean(errs))
            res = minimize(loss, [15.8, 13.3, 0.125], method="Nelder-Mead")
        elif mode == "admix":
            def loss(p):
                EbA, EbB, p72 = p
                if not (0.0 <= p72 <= 0.6):
                    return 1e6
                errs = []
                for mfi, Bexp, _, mfr, mn in wang_low:
                    Eb = EbA if mn == 0 else EbB
                    f = lambda B: (
                        (1.0 - p72) * (br_40K(4.5, mfr, B) - br_40K(4.5, mfr, 0.0))
                        + p72 * (br_40K(3.5, mfr, B) - br_40K(3.5, mfr, 0.0))
                        - (br_40K(4.5, mfi, B) - br_40K(4.5, mfi, 0.0))
                        - Eb
                    )
                    if f(0.01) * f(100.0) > 0:
                        return 1e6
                    errs.append((brentq(f, 0.01, 100.0) - Bexp) ** 2)
                return np.sqrt(np.mean(errs))
            res = minimize(loss, [14.2, 12.0, 0.19], method="Nelder-Mead")
        return float(res.fun), res.x

    rms_free, p_free = fit_low("free")
    rms_geff, p_geff = fit_low("g_eff")
    rms_adm, p_adm = fit_low("admix")
    N_lf = len(wang_low)
    F_geff = ((N_lf * rms_free**2 - N_lf * rms_geff**2) / 1.0) / (N_lf * rms_geff**2 / (N_lf - 3))
    p_val_g = float(f_dist.sf(F_geff, 1, N_lf - 3))
    print(f"\nWang 2021 28 low-field resonances fit (in Gauss):")
    print(f"  Free 40K (g=2/9=0.2222)  : RMS = {rms_free:.3f} G, EbA={p_free[0]:.2f}, EbB={p_free[1]:.2f} MHz")
    print(f"  Effective g_eff={p_geff[2]:.4f}: RMS = {rms_geff:.3f} G, EbA={p_geff[0]:.2f}, EbB={p_geff[1]:.2f} MHz, F={F_geff:.1f}, p={p_val_g:.2e}")
    print(f"  f=9/2+7/2 admix p72={p_adm[2]:.3f}: RMS = {rms_adm:.3f} G, EbA={p_adm[0]:.2f}, EbB={p_adm[1]:.2f} MHz")
    assert rms_free > 3.8 and rms_geff < 1.3 and p_val_g < 1e-12

    # Su 2022 (2203.04584) and Su 2025 (2511.06772) broad resonances: bare crossing & photoexcitation widths
    print("\nSu 2022 (47.5 G) & Su 2025 (217.3 G) broad-resonance bare crossings & trap-laser widths:")
    for name, B0, Del, abg, gam, game in [
        ("Su 2022 (|-3/2,-4>+|9/2,-9/2>)", 47.5, -4.3, -692.0, 2.4, 0.4),
        ("Su 2025 (|+3/2,-4>+|9/2,-9/2>)", 217.3, -23.1, -2902.0, 2.7, 0.5),
    ]:
        rbg = abg / abar_40
        Bc = B0 - Del * rbg * (1.0 - rbg) / (1.0 + (1.0 - rbg) ** 2)
        dmu72 = ((br_40K(3.5, -3.5, B0 + 0.01) - br_40K(3.5, -3.5, B0 - 0.01)) - (br_40K(4.5, -4.5, B0 + 0.01) - br_40K(4.5, -4.5, B0 - 0.01))) / 0.02
        dmu92 = ((br_40K(4.5, -3.5, B0 + 0.01) - br_40K(4.5, -3.5, B0 - 0.01)) - (br_40K(4.5, -4.5, B0 + 0.01) - br_40K(4.5, -4.5, B0 - 0.01))) / 0.02
        G72, G72e = abs(dmu72) * gam, abs(dmu72) * game
        G92 = abs(dmu92) * gam
        sres72 = abs((abg / abar_40) * (dmu72 * Del / Ebar_40))
        print(f"  {name}: B_c={Bc:.2f} G | f=7/2: dmu={dmu72:.3f} MHz/G, Gamma/h={G72:.2f}+-{G72e:.2f} MHz, s_res={sres72:.1f} | f=9/2: Gamma/h={G92:.2f} MHz")
        assert 5.0 <= G72 <= 8.5 and G92 < 0.8


# ============================================================================
# PILLAR 2: 23Na + 23Na6Li(a^3 Sigma^+) Exact 2D-Desaturated 25-Resonance MQDT
#           Inversion, Brody Paradox Resolution & Karman-Basis CC Sensitivity
# ============================================================================
def run_pillar_2():
    print("\n" + "=" * 78)
    print("PILLAR 2: 23Na + 23Na6Li MQDT Inversion, Brody Paradox & CC Sensitivity")
    print("=" * 78)

    m_NaLi = M_23NA + M_6LI
    mu_kg = (M_23NA * m_NaLi) / (M_23NA + m_NaLi) * AMU_KG
    mu_au = (M_23NA * m_NaLi) / (M_23NA + m_NaLi) * AMU_TO_ME
    abar_m = 56.1 * A0_M
    K_univ_cgs = (2.0 * H_PLANCK / mu_kg) * abar_m * 1e6
    T_K = 1.55e-6
    omega_ax = 2.0 * np.pi * 54.7e3  # Son 2022 (2109.03944): 45 kHz Na, alpha_NaLi/alpha_Na=2.8
    l_o = np.sqrt(HBAR / (mu_kg * omega_ax))
    L_log = np.log(0.915 * HBAR * omega_ax / (np.pi * KB * T_K))

    def son_K(B, B_res, Delta, Gamma_b, y=0.0094, q=1.60, abar=abar_m):
        gb = max(Gamma_b, 1e-12)
        s = q * (1.0 - Delta / (B - B_res - 0.5j * gb))
        a_t = abar * (s + y * (1.0 + (1.0 - s) ** 2) / (1j + y * (1.0 - s)))
        beta = -np.imag(a_t)
        fl = np.abs(1.0 + (a_t / (np.sqrt(np.pi) * l_o)) * L_log) ** (-2)
        ke = np.sqrt(np.pi) / l_o
        den = 1.0 + (ke**2) * fl * (np.abs(a_t) ** 2) + 2.0 * ke * fl * beta
        return (fl / den) * (beta / abar) * K_univ_cgs

    def pk_fwhm(Delta, Gamma_b, y=0.0094, q=1.60, abar=abar_m):
        Gc = 2.0 * y * q * Delta / (1.0 + (y * (q - 1.0)) ** 2)
        Gt = Gamma_b + Gc
        span = max(25.0 * Gt, 5.0 * Delta, 5.0)
        dB = np.concatenate([np.linspace(-span, -3 * Gt, 150), np.linspace(-3 * Gt, 3 * Gt, 901), np.linspace(3 * Gt, span, 150)])
        ks = son_K(dB, 0.0, Delta, Gamma_b, y, q, abar)
        k_bg = son_K(1e5, 0.0, Delta, Gamma_b, y, q, abar)
        ip = int(np.argmax(ks))
        k_pk = float(ks[ip])
        half = 0.5 * (k_pk + k_bg)
        iL = np.where(ks[: ip + 1] <= half)[0]
        iR = np.where(ks[ip:] <= half)[0]
        if len(iL) == 0 or len(iR) == 0:
            return k_pk, 2.0 * span
        il, ir = iL[-1], ip + iR[0]
        xL = dB[il] + (half - ks[il]) / (ks[il + 1] - ks[il]) * (dB[il + 1] - dB[il])
        xR = dB[ir - 1] + (half - ks[ir - 1]) / (ks[ir] - ks[ir - 1]) * (dB[ir] - dB[ir - 1])
        return k_pk, float(xR - xL)

    # Validate against Son 2022 (2109.03944)
    k978, fw978 = pk_fwhm(28.0, 0.0)
    k1030, fw1030 = pk_fwhm(0.21, 5.38)
    print(f"Son 2022 validation: 978.6 G -> FWHM={fw978:.3f} G (Park obs: 4.9(3) G), K_pk={k978:.2e}; 1030.8 G -> FWHM={fw1030:.3f} G")
    assert abs(fw978 - 4.9) < 0.15 and abs(fw1030 - 5.38) < 0.1

    # Verbatim 25 resonances from Park et al. PRX 13, 031018 (2023) [2303.00863] Table I
    upper_tab = [
        (203.7, 5.3, 1.5e-11), (237.9, 6.3, 7.1e-11), (372.0, 20.0, 2.3e-11),
        (657.8, 5.2, 1.0e-10), (884.3, 10.0, 6.0e-11), (978.2, 4.9, 7.4e-10),
        (1029.7, 10.0, 1.5e-11), (1135.2, 15.0, 3.0e-11),
    ]
    lower_tab = [
        (82.5, 1.3, 1.0e-10), (145.0, 18.0, 5.3e-11), (309.0, 13.0, 1.9e-11),
        (361.82, 1.0, 4.5e-11), (449.8, 3.1, 6.0e-11), (478.0, 35.0, 3.4e-11),
        (561.8, 2.4, 8.0e-11), (590.7, 9.0, 8.0e-11), (642.3, 3.0, 2.9e-11),
        (661.5, 3.9, 2.4e-11), (722.5, 2.7, 8.0e-11), (860.8, 2.1, 2.4e-10),
        (963.3, 6.0, 2.0e-10), (1030.1, 3.3, 9.0e-11), (1083.3, 4.0, 5.0e-11),
        (1176.3, 3.2, 8.0e-11), (1269.2, 2.6, 3.3e-11),
    ]

    def invert_res(K_t, W_t, y=0.0094, q=1.60, abar=abar_m):
        k_bg = son_K(1e5, 0.0, 1.0, 1.0, y, q, abar)
        def obj(x):
            kp, fw = pk_fwhm(np.exp(x[0]), np.exp(x[1]), y, q, abar)
            return np.log(kp / K_t) ** 2 + np.log(fw / W_t) ** 2
        d0 = max(1e-3, (K_t - k_bg) / (2.0 * q * K_univ_cgs) * W_t)
        res = minimize(obj, [np.log(d0), np.log(max(1e-2, W_t))], method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-9, "maxiter": 400})
        if K_t > 2e-10 or res.fun > 1e-4:
            res2 = minimize(obj, [np.log(20.0), np.log(0.2)], method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-9, "maxiter": 400})
            if res2.fun < res.fun:
                res = res2
        Del, Gb = float(np.exp(res.x[0])), float(np.exp(res.x[1]))
        Gc = 2.0 * y * q * Del / (1.0 + (y * (q - 1.0)) ** 2)
        f_op = Gc / (Gc + Gb)
        tau_ns = 1e3 / (2.0 * np.pi * 2.0 * MU_B_MHZ_G * Gb)
        return Del, Gb, Gc, f_op, tau_ns, float(res.fun)

    inv_up = [invert_res(K, W) for _, W, K in upper_tab]
    inv_lo = [invert_res(K, W) for _, W, K in lower_tab]
    assert max(x[5] for x in inv_up + inv_lo) < 1e-8
    n_cc = sum(1 for x in inv_up + inv_lo if x[3] < 0.02)
    assert n_cc == 24, f"Expected 24/25 CC-dominated resonances, got {n_cc}"
    assert abs(inv_up[5][0] - 26.28) < 0.2 and inv_up[5][3] > 0.70  # 978.2 G
    assert abs(inv_up[6][0] - 0.208) < 0.01  # 1029.7 G matches Son's 0.21(4) G!

    gb_up_cc = [x[1] for x in inv_up if x[3] < 0.5]
    gb_lo = [x[1] for x in inv_lo]
    _, p_mw_cc = mannwhitneyu(gb_up_cc, gb_lo, alternative="greater")
    _, p_mw_all = mannwhitneyu([x[1] for x in inv_up], gb_lo, alternative="greater")
    print(f"25-resonance 2D-desaturated MQDT inversion: {n_cc}/25 closed-channel dominated (f_open <= 1.3%)")
    print(f"  978.2 G: Delta={inv_up[5][0]:.2f} G (Son: 28(2)), Gb={inv_up[5][1]:.2f} G, f_open={inv_up[5][3]*100:.1f}%")
    print(f"  1029.7 G: Delta={inv_up[6][0]:.3f} G (Son: 0.21(4)), Gb={inv_up[6][1]:.2f} G")
    print(f"  Zeeman-decay broadening: med Gb_upper(7 CC)={np.median(gb_up_cc):.2f} G vs Gb_lower(17)={np.median(gb_lo):.2f} G ({np.median(gb_up_cc)/np.median(gb_lo):.2f}x, Mann-Whitney p={p_mw_cc:.4f}; all 8: p={p_mw_all:.4f})")
    assert p_mw_cc < 0.015

    # Propagate y=0.0094(47), q=1.60(7), abar=56.1(8) a0 uncertainty on representative resonances (978.2 G & 860.8 G)
    rng = np.random.default_rng(123)
    d978_mc, d860_mc, f860_mc, gb860_mc = [], [], [], []
    for _ in range(40):
        ys = max(0.003, 0.0094 + 0.0047 * rng.normal())
        qs = 1.60 + 0.07 * rng.normal()
        abs_ = 56.1 * (1.0 + 0.015 * rng.normal()) * A0_M
        r978 = invert_res(7.4e-10, 4.9, ys, qs, abs_)
        r860 = invert_res(2.4e-10, 2.1, ys, qs, abs_)
        d978_mc.append(r978[0])
        d860_mc.append(r860[0])
        gb860_mc.append(r860[1])
        f860_mc.append(r860[3])
    p16_978, p50_978, p84_978 = np.percentile(d978_mc, [16, 50, 84])
    p16_860, p50_860, p84_860 = np.percentile(d860_mc, [16, 50, 84])
    p16_f86, p50_f86, p84_f86 = np.percentile(np.array(f860_mc) * 100.0, [16, 50, 84])
    print(f"  MQDT (y,q,abar) MC propagation (median [16-84%]): 978.2 G Delta={p50_978:.1f} [{p16_978:.1f}, {p84_978:.1f}] G; 860.8 G Delta={p50_860:.2f} [{p16_860:.2f}, {p84_860:.2f}] G, f_open={p50_f86:.2f}% [{p16_f86:.2f}, {p84_f86:.2f}]%")
    # Summary of all 24 CC-dominated resonances: Delta range, tau_b range
    cc_all = [x for x in inv_up + inv_lo if x[3] < 0.02]
    print(f"  24 CC-dominated summary: Delta in [{min(x[0] for x in cc_all):.3f}, {max(x[0] for x in cc_all):.3f}] G (med {np.median([x[0] for x in cc_all]):.3f} G), tau_b in [{min(x[4] for x in cc_all):.1f}, {max(x[4] for x in cc_all):.1f}] ns")

    # Brody parameter paradox resolution (Park 2023 Appendix A)
    B_lo = np.array([x[0] for x in lower_tab])
    sp = np.diff(B_lo)
    s_norm = sp / np.mean(sp)

    def brody_mle(s):
        def nll(eta):
            if eta <= -0.95 or eta > 5.0:
                return 1e9
            a = gamma_fn((eta + 2.0) / (eta + 1.0)) ** (eta + 1.0)
            return -np.sum(np.log(a * (eta + 1.0)) + eta * np.log(s) - a * (s ** (eta + 1.0)))
        return float(minimize(lambda x: nll(x[0]), [0.8], method="Nelder-Mead").x[0])

    eta_obs = brody_mle(s_norm)
    print(f"\nBrody paradox resolution: N=17 lower, mean spacing={np.mean(sp):.2f} G, min={np.min(sp):.2f} G, exact MLE eta={eta_obs:.3f}")
    assert abs(eta_obs - 1.079) < 0.01

    rng_b = np.random.default_rng(2026)
    def goe_pos(n_lv, span=1420.0):
        if n_lv <= 1:
            return rng_b.uniform(0.0, span, size=n_lv)
        M = rng_b.normal(size=(50, 50))
        ev = np.linalg.eigvalsh((M + M.T) / np.sqrt(2.0))[12:38]
        ds = np.diff(ev)
        pos = np.cumsum(ds[: n_lv + 2] / np.mean(ds))
        return ((pos - pos[0]) / (pos[-1] - pos[0]) * span)[1:-1]

    def sim_brody(mode, w_merge, n_trials=250):
        etas = []
        for _ in range(n_trials):
            n_raw = 17 if w_merge == 0 else int(round(17 + 0.35 * w_merge))
            n1 = max(2, int(round(n_raw / 6.0)))
            n2 = max(3, int(round(n_raw * 5.0 / 18.0)))
            n3 = max(5, n_raw - n1 - n2)
            if mode == "3GOE":
                p = np.concatenate([goe_pos(n1), goe_pos(n2), goe_pos(n3)])
            else:
                p = rng_b.uniform(0.0, 1420.0, size=n_raw)
            p.sort()
            if w_merge > 0:
                m = [p[0]]
                for x in p[1:]:
                    if x - m[-1] < w_merge:
                        m[-1] = 0.5 * (m[-1] + x)
                    else:
                        m.append(x)
                p = np.array(m)
            if len(p) >= 12:
                ds = np.diff(p)
                etas.append(brody_mle(ds / np.mean(ds)))
        etas = np.array(etas)
        return float(np.mean(etas)), float(np.std(etas)), float(np.mean(etas >= eta_obs))

    res_3goe_0 = sim_brody("3GOE", 0.0)
    res_3goe_12 = sim_brody("3GOE", 12.6)
    res_3goe_16 = sim_brody("3GOE", 16.0)
    res_pois_16 = sim_brody("Poisson", 16.0)
    print(f"  3-block GOE (w_merge=0 G)   : eta = {res_3goe_0[0]:.3f} +- {res_3goe_0[1]:.3f}, P(>=obs) = {res_3goe_0[2]:.3f}")
    print(f"  3-block GOE (w_merge=12.6 G): eta = {res_3goe_12[0]:.3f} +- {res_3goe_12[1]:.3f}, P(>=obs) = {res_3goe_12[2]:.3f}")
    print(f"  3-block GOE (w_merge=16.0 G): eta = {res_3goe_16[0]:.3f} +- {res_3goe_16[1]:.3f}, P(>=obs) = {res_3goe_16[2]:.3f}")
    print(f"  Poisson     (w_merge=16.0 G): eta = {res_pois_16[0]:.3f} +- {res_pois_16[1]:.3f}, P(>=obs) = {res_pois_16[2]:.3f}")
    assert res_3goe_0[0] < 0.55 and res_3goe_16[0] > 0.80 and res_3goe_16[2] > 0.15 and res_pois_16[2] < 0.10

    # Karman-basis coupled-channel Johnson log-derivative propagation (N_max truncation & PES lambda-scaling)
    B0_au = (4.616e3 / CM1_TO_MHZ) / HARTREE_CM1
    C6_au = 4026.0
    Re_au, th_e = 7.48, np.deg2rad(117.3)
    B_DAMP = 0.42

    def f6_damp(R):
        x = B_DAMP * R
        return 1.0 - np.exp(-x) * (1 + x + x**2 / 2 + x**3 / 6 + x**4 / 24 + x**5 / 120 + x**6 / 720)

    V_disp_e = -f6_damp(Re_au) * C6_au / Re_au**6
    V0_tgt = -560.0 / HARTREE_CM1
    V2_tgt = +309.6 / HARTREE_CM1
    V1_tgt = -3.0 * np.cos(th_e) * V2_tgt
    D_SR = -(V0_tgt - V_disp_e)

    def quartet_pes(R, lam=0.0):
        f6 = f6_damp(R)
        V0 = -f6 * C6_au / R**6 + D_SR * np.exp(-1.1 * (R - Re_au)) - (1.0 + lam) * 2.0 * D_SR * np.exp(-0.55 * (R - Re_au))
        g_an = np.exp(-0.22 * (R - Re_au) ** 2)
        V1 = (1.0 + lam) * V1_tgt * g_an
        V2 = (1.0 + lam) * V2_tgt * g_an - f6 * (0.15 * C6_au) / R**6
        return V0, V1, V2

    ang_cache = {}
    def get_ang(J, Nmax):
        key = (J, Nmax)
        if key not in ang_cache:
            chans = [(N, L) for N in range(Nmax + 1) for L in range(abs(N - J), N + J + 1) if (N + L) % 2 == 0]
            nch = len(chans)
            P1, P2 = np.zeros((nch, nch)), np.zeros((nch, nch))
            for i, (Ni, Li) in enumerate(chans):
                for j in range(i, nch):
                    Nj, Lj = chans[j]
                    P1[i, j] = P1[j, i] = pk_me(Ni, Li, Nj, Lj, J, 1)
                    P2[i, j] = P2[j, i] = pk_me(Ni, Li, Nj, Lj, J, 2)
            drot = np.array([B0_au * N * (N + 1) for N, L in chans])
            dL = np.array([L * (L + 1) / (2.0 * mu_au) for N, L in chans])
            ang_cache[key] = (nch, P1, P2, drot, dL)
        return ang_cache[key]

    def cc_nodes(E_au, J, Nmax, lam=0.0):
        nch, P1, P2, drot, dL = get_ang(J, Nmax)
        Y = 1e6 * np.eye(nch)
        nodes = 0
        for Ra, Rb, ns in ((4.8, 15.0, 100), (15.0, 60.0, 90)):
            Rs = np.linspace(Ra, Rb, ns + 1)
            h = Rs[1] - Rs[0]
            Rms = 0.5 * (Rs[:-1] + Rs[1:])
            V0s, V1s, V2s = quartet_pes(Rms, lam)
            for s in range(ns):
                Wm = 2.0 * mu_au * (np.diag(V0s[s] + drot + dL / Rms[s] ** 2 - E_au) + V1s[s] * P1 + V2s[s] * P2)
                ev, Q = eigh(Wm)
                neg, pos = ev < -1e-14, ev > 1e-14
                y1, y2 = np.full(nch, 1.0 / h), np.full(nch, 1.0 / h)
                if np.any(neg):
                    k = np.sqrt(-ev[neg]); kh = k * h
                    nodes += int(np.sum(np.floor(kh / np.pi)))
                    y1[neg] = k / np.tan(kh); y2[neg] = k / np.sin(kh)
                if np.any(pos):
                    kap = np.sqrt(ev[pos]); kh = kap * h
                    y1[pos] = kap / np.tanh(kh)
                    y2[pos] = np.where(kh < 50.0, kap / np.sinh(kh), 0.0)
                A = Q.T @ Y @ Q + np.diag(y1)
                nodes += int(np.sum(np.linalg.eigvalsh(A) < 0.0))
                X = np.linalg.solve(A, np.diag(y2))
                Y = Q @ (np.diag(y1) - y2[:, None] * X) @ Q.T
        return nodes

    def bisect_cc(E_lo, E_hi, J, Nmax, lam=0.0, tol_cm1=3e-4):
        n_lo, n_hi = cc_nodes(E_lo, J, Nmax, lam), cc_nodes(E_hi, J, Nmax, lam)
        roots = []
        def rec(ea, eb, na, nb):
            if nb <= na:
                return
            if (eb - ea) * HARTREE_CM1 < tol_cm1:
                roots.extend([0.5 * (ea + eb)] * (nb - na))
                return
            em = 0.5 * (ea + eb)
            nm = cc_nodes(em, J, Nmax, lam)
            rec(ea, em, na, nm); rec(em, eb, nm, nb)
        rec(E_lo, E_hi, n_lo, n_hi)
        return sorted([-e * HARTREE_CM1 / (4.0 * MU_B_CM1_G) for e in roots])

    E_w1 = -2.0 * MU_B_CM1_G * 1420.0 / HARTREE_CM1
    E_w2 = -4.0 * MU_B_CM1_G * 1420.0 / HARTREE_CM1
    E_z = -1e-9

    print("\nKarman-basis coupled-channel N_max convergence & +-3% PES scaling propagation:")
    for nm in (2, 4, 6, 8, 10, 12):
        r1 = cc_nodes(E_z, 1, nm) - cc_nodes(E_w1, 1, nm)
        r21 = cc_nodes(E_z, 2, nm) - cc_nodes(E_w1, 2, nm)
        r22 = cc_nodes(E_z, 2, nm) - cc_nodes(E_w2, 2, nm)
        tot = r1 + r21 + r22
        print(f"  N_max={nm:2d}: J1(dM1)={r1}, J2(dM1)={r21}, J2(dM2)={r22}, Total={tot}, f(J2)={(r21+r22)/max(tot,1):.3f}")

    tots_lam, fJ2_lam = [], []
    for lam in np.linspace(-0.03, 0.03, 9):
        r1 = cc_nodes(E_z, 1, 10, lam) - cc_nodes(E_w1, 1, 10, lam)
        r21 = cc_nodes(E_z, 2, 10, lam) - cc_nodes(E_w1, 2, 10, lam)
        r22 = cc_nodes(E_z, 2, 10, lam) - cc_nodes(E_w2, 2, 10, lam)
        tot = r1 + r21 + r22
        tots_lam.append(tot); fJ2_lam.append((r21 + r22) / max(tot, 1))
    B_00 = bisect_cc(E_w2, E_z, 2, 10, 0.0)
    B_01 = bisect_cc(E_w2, E_z, 2, 10, 0.0001)
    B_12 = bisect_cc(E_w2, E_z, 2, 12, 0.0)
    dBdlam = float(np.median([abs(b2 - b1) / 0.0001 for b1, b2 in zip(B_00, B_01)]))
    crit_pct = 74.17 / dBdlam * 100.0
    print(f"  +-3% PES ensemble (Nmax=10): Total = {np.mean(tots_lam):.1f}+-{np.std(tots_lam):.1f}, f(J2) = {np.mean(fJ2_lam):.3f}+-{np.std(fJ2_lam):.3f} (Karman: 5/6=0.833)")
    print(f"  Individual J=2 (dM=2) positions: Nmax=10 -> {[round(b,1) for b in B_00]} G; Nmax=12 -> {[round(b,1) for b in B_12]} G")
    print(f"  Position sensitivity |dB0/dlam| = {dBdlam:.0f} G ({dBdlam*1e-3:.1f} G per 0.1%) -> critical PES accuracy = {crit_pct:.3f}%")
    assert 0.70 <= np.mean(fJ2_lam) <= 0.98 and dBdlam > 5e4


# ============================================================================
# PILLAR 3: 23Na6Li + 23Na6Li Hyperfine Propagation, Exact Magnus p-Wave Width,
#           3D & Quasi-2D Thermal-Unitarity Ceiling & Inhomogeneity Trilemma
# ============================================================================
def run_pillar_3():
    print("\n" + "=" * 78)
    print("PILLAR 3: 23Na6Li + 23Na6Li Hyperfine Crossings, Exact p-Wave Ceiling & Q2D Trilemma")
    print("=" * 78)

    m_NaLi = M_23NA + M_6LI
    mu_au = 0.5 * m_NaLi * AMU_TO_ME
    mu_kg = 0.5 * m_NaLi * AMU_KG
    C6_au = 5879.0
    R6_au, abar_au, _ = vdw_scales(mu_au, C6_au)
    R_vdw_au = 0.5 * R6_au
    E_vdw_uK = (1.0 / (2.0 * mu_au * R_vdw_au**2)) * HARTREE_MHZ * MHZ_TO_UK
    E6_uK = E_vdw_uK / 4.0
    V_p_uK = (2.0 / (3.0 * mu_au * (3.0 * mu_au * C6_au) ** 0.5)) * HARTREE_MHZ * MHZ_TO_UK
    hw_z_uK = (H_PLANCK * 68.0e3 / KB) * 1e6  # 3.2635 uK (2208.05557 Methods: 68 kHz)
    l_z_m = np.sqrt(HBAR / (mu_kg * 2.0 * np.pi * 68.0e3))
    print(f"NaLi+NaLi: R_vdW={R_vdw_au:.2f} a0, E_vdW={E_vdw_uK:.2f} uK, V_p={V_p_uK:.2f} uK, hbar*omega_z={hw_z_uK:.3f} uK")

    # 1. Exact N=0 hyperfine crossings + Rvachov (1707.03925) uncertainty propagation + exact N=0<->2 invariance
    G_I1 = +2.217522 / (1.5 * 1836.15267343)
    G_I2 = +0.822047 / (1.0 * 1836.15267343)
    basis = [(ms, m1, m2) for ms in (-1, 0, 1) for m1 in (-1.5, -0.5, 0.5, 1.5) for m2 in (-1, 0, 1)]
    idx_a = basis.index((-1, -1.5, -1))

    def build_H_N0(B, a1=433.2, a2=74.6):
        n = len(basis)
        H = np.zeros((n, n))
        for i, (ms, m1, m2) in enumerate(basis):
            H[i, i] = a1 * ms * m1 + a2 * ms * m2 + (G_S * ms - G_I1 * m1 - G_I2 * m2) * MU_B_MHZ_G * B
            for j in range(i + 1, n):
                msp, m1p, m2p = basis[j]
                val = 0.0
                if m2 == m2p:
                    if msp == ms + 1 and m1p == m1 - 1:
                        val += 0.5 * a1 * np.sqrt((1 - ms) * (2 + ms) * (1.5 + m1) * (2.5 - m1))
                    elif msp == ms - 1 and m1p == m1 + 1:
                        val += 0.5 * a1 * np.sqrt((1 + ms) * (2 - ms) * (1.5 - m1) * (2.5 + m1))
                if m1 == m1p:
                    if msp == ms + 1 and m2p == m2 - 1:
                        val += 0.5 * a2 * np.sqrt((1 - ms) * (2 + ms) * (1 + m2) * (2 - m2))
                    elif msp == ms - 1 and m2p == m2 + 1:
                        val += 0.5 * a2 * np.sqrt((1 + ms) * (2 - ms) * (1 - m2) * (2 + m2))
                if val != 0.0:
                    H[i, j] = H[j, i] = val
        return H

    def crossings(a1=433.2, a2=74.6):
        H1 = build_H_N0(334.918, a1, a2)
        H2 = build_H_N0(334.928, a1, a2)
        ev1, v1 = eigh(H1)
        ev2 = eigh(H2, eigvals_only=True)
        Ea1, Ea2 = H1[idx_a, idx_a], H2[idx_a, idx_a]
        out = []
        for k in range(len(ev1)):
            if abs(ev1[k] - Ea1) < 5.0 and abs(v1[idx_a, k]) < 0.5:
                MF = sum(basis[int(np.argmax(v1[:, k] ** 2))])
                k2 = int(np.argmin(np.abs(ev2 - ev1[k])))
                dmu = (ev2[k2] - ev1[k]) / 0.01 - (Ea2 - Ea1) / 0.01
                Bc = 334.918 - (ev1[k] - Ea1) / dmu
                out.append((MF, Bc, dmu))
        return sorted(out, key=lambda x: x[1])

    c0 = crossings(433.2, 74.6)
    ca1 = crossings(433.3, 74.6)
    ca2 = crossings(433.2, 74.7)
    print("\nHyperfine crossings near 334.918(5) G (propagating a1=433.2(1), a2=74.6(1) MHz):")
    for i, (MF, Bc, dmu) in enumerate(c0):
        sig = np.hypot(ca1[i][1] - Bc, ca2[i][1] - Bc)
        print(f"  b_{i+1} (M_F={MF:+.1f}): B_cross = {Bc:.4f} +- {sig:.4f} G, dmu = {dmu:+.3f} MHz/G ({dmu*MHZ_TO_UK/1e3:.4f} uK/mG)")
    sp12 = (c0[1][1] - c0[0][1]) * 1e3
    sp23 = (c0[2][1] - c0[1][1]) * 1e3
    sig_sp12 = np.hypot((ca1[1][1] - ca1[0][1]) - (c0[1][1] - c0[0][1]), (ca2[1][1] - ca2[0][1]) - (c0[1][1] - c0[0][1])) * 1e3
    print(f"  Coherent-error-canceled spacings: b2-b1 = {sp12:.1f} +- {sig_sp12:.2f} mG, b3-b2 = {sp23:.1f} mG (>3.4x obs 25 mG!)")
    assert abs(c0[0][1] - 334.8945) < 0.002 and sp12 > 90.0 and sig_sp12 < 0.5

    # Exact 216-state N=0 <-> N=2 spin-spin mixing shift verification (B0=4616 MHz, lam_s=-566.6 MHz)
    # Build spin-2 tensor T^(2)_q on S=1 basis {-1, 0, +1}
    Sz = np.diag([-1.0, 0.0, 1.0])
    Sp = np.array([[0.0, 0.0, 0.0], [np.sqrt(2.0), 0.0, 0.0], [0.0, np.sqrt(2.0), 0.0]])
    Sm = Sp.T
    T2 = {
        0: (3.0 * Sz @ Sz - 2.0 * np.eye(3)) / np.sqrt(6.0),
        1: -(Sz @ Sp + Sp @ Sz) / 2.0,
        -1: +(Sz @ Sm + Sm @ Sz) / 2.0,
        2: (Sp @ Sp) / 2.0,
        -2: (Sm @ Sm) / 2.0,
    }
    # Verify exact scalar invariance sum_q T2_q^\dagger T2_q = (5/3) I_3!
    inv_check = sum(T.T @ T for T in T2.values())
    assert np.allclose(inv_check, (5.0 / 3.0) * np.eye(3), atol=1e-12)
    # Full 216x216 Hamiltonian at B=334.918 G (N=0: 36 states, N=2: 5x36=180 states, spin-spin coupling)
    lam_s_MHz = -566.6
    B0_NaLi_MHz = 4616.0
    pref_ss = (2.0 * np.sqrt(6.0) / 3.0) * lam_s_MHz / np.sqrt(5.0)
    H0_36 = build_H_N0(334.918)
    H216 = np.zeros((216, 216))
    H216[:36, :36] = H0_36
    I12 = np.eye(12)  # nuclear spin identity (4 x 3)
    for iq, q in enumerate((-2, -1, 0, 1, 2)):
        sl = slice(36 + iq * 36, 36 + (iq + 1) * 36)
        H216[sl, sl] = H0_36 + 6.0 * B0_NaLi_MHz * np.eye(36)
        # Coupling <N=2, mN=-q | C^2_{-q} | N=0, 0> * (-1)^q * T2_q (on spin) x I_12 (on nuclear spin)
        blk = ((-1) ** q) * pref_ss * np.kron(T2[q], I12)
        H216[:36, sl] = blk
        H216[sl, :36] = blk.T
    ev216, v216 = eigh(H216)
    ev36, v36 = eigh(H0_36)
    # Match |a> and b1,b2,b3 energies in N=0 vs N=0+2!
    ka_216 = int(np.argmax(np.abs(v216[idx_a, :])))
    Ea_shift = ev216[ka_216] - H0_36[idx_a, idx_a]
    rel_shifts = []
    for k in range(36):
        if abs(ev36[k] - H0_36[idx_a, idx_a]) < 5.0 and abs(v36[idx_a, k]) < 0.5:
            ov = np.abs(v216[:36, :].T @ v36[:, k])
            k2 = int(np.argmax(ov))
            rel_shift_kHz = (ev216[k2] - ev36[k] - Ea_shift) * 1e3
            rel_shifts.append(rel_shift_kHz)
    max_rel_kHz = max(abs(x) for x in rel_shifts)
    max_rel_mG = max_rel_kHz / 3.194
    print(f"  216-state N=0<->2 spin-spin mixing: common shift={Ea_shift:.3f} MHz, rel shifts={[round(float(x), 2) for x in rel_shifts]} kHz (max {max_rel_mG:.2f} mG, <<79 mG hf err)")
    assert max_rel_mG < 6.0

    # 2. Exact Magnus 1D -C6/R^6 p-wave universal transmission & Breit-Wigner shape-resonance width
    X_MIN_P, X_MAX_P = 0.08, 40.0
    X_GRID_P = np.geomspace(X_MIN_P, X_MAX_P, 1400)

    def p_cot_delta(E_uK, Phi_sr):
        eps = E_uK / E6_uK
        k = np.sqrt(eps)
        th = Phi_sr - 0.5 / X_MIN_P**2
        y0 = 1.5 / X_MIN_P + (1.0 / X_MIN_P**3) / np.tan(th)
        u, up = magnus_1d(X_GRID_P, eps, 1, y0, inward=False)
        z = k * X_MAX_P
        F1 = np.sin(z) / z - np.cos(z)
        F1p = k * (np.cos(z) / z - np.sin(z) / z**2 + np.sin(z))
        G1 = np.cos(z) / z + np.sin(z)
        G1p = k * (-np.sin(z) / z - np.cos(z) / z**2 + np.cos(z))
        return up * G1 - u * G1p, u * F1p - up * F1

    def p_univ_P(E_uK):
        eps = E_uK / E6_uK
        k = np.sqrt(eps)
        u, up = 1.0 + 0.0j, 1.5 / X_MIN_P - 1.0j / X_MIN_P**3
        hs = X_GRID_P[1:] - X_GRID_P[:-1]
        xms = 0.5 * (X_GRID_P[1:] + X_GRID_P[:-1])
        k2s = eps + xms ** (-6) - 2.0 * xms ** (-2)
        for h, k2 in zip(hs, k2s):
            if k2 > 0:
                kk = k2**0.5; kh = kk * h; c, s = np.cos(kh), np.sin(kh)
                un = c * u + (s / kk) * up; upn = -kk * s * u + c * up
            else:
                kap = (-k2) ** 0.5; kh = kap * h; c, s = np.cosh(kh), np.sinh(kh)
                un = c * u + (s / kap) * up; upn = kap * s * u + c * up
            nrm = np.sqrt(abs(un) ** 2 + abs(upn) ** 2)
            u, up = un / nrm, upn / nrm
        z = k * X_MAX_P
        F1 = np.sin(z) / z - np.cos(z)
        F1p = k * (np.cos(z) / z - np.sin(z) / z**2 + np.sin(z))
        G1 = np.cos(z) / z + np.sin(z)
        G1p = k * (-np.sin(z) / z - np.cos(z) / z**2 + np.cos(z))
        Hp, Hpp = G1 + 1j * F1, G1p + 1j * F1p
        Hm, Hmp = G1 - 1j * F1, G1p - 1j * F1p
        det = Hm * Hpp - Hp * Hmp
        Ain = (Hpp * u - Hp * up) / det
        Aout = (-Hmp * u + Hm * up) / det
        return float(1.0 - abs(Aout / Ain) ** 2)

    P_42 = p_univ_P(4.2)
    c_p = P_42 / (4.2 / E_vdw_uK) ** 1.5
    k_42_SI = np.sqrt(2.0 * mu_kg * (4.2e-6 * KB)) / HBAR
    beta_univ_T = ((6.0 * np.pi * HBAR / (mu_kg * k_42_SI)) * P_42 * 1e6 / 4.2) * 1.5
    phis = np.linspace(0.0, np.pi, 90)
    nums = [p_cot_delta(4.2, p)[0] for p in phis]
    for i in range(len(phis) - 1):
        if nums[i] * nums[i + 1] < 0:
            pr = brentq(lambda p: p_cot_delta(4.2, p)[0], phis[i], phis[i + 1], xtol=1e-11)
            if abs(p_cot_delta(4.2, pr)[1]) > 1e-3:
                phi_r42 = pr
                break
    dE = 4.2e-4
    np_, dp_ = p_cot_delta(4.2 + dE, phi_r42)
    nm_, dm_ = p_cot_delta(4.2 - dE, phi_r42)
    Gamma1_42_uK = -2.0 / ((np_ / dp_ - nm_ / dm_) / (2.0 * dE))
    C_p = Gamma1_42_uK / (E_vdw_uK * (4.2 / E_vdw_uK) ** 1.5)
    ratio_Cp_cp = C_p / c_p
    K_ceil_3D = ratio_Cp_cp * (8.0 * np.sqrt(np.pi) / 3.0) * (1.5**1.5 * np.exp(-1.5))
    C_max_42_f1 = K_ceil_3D * (E_vdw_uK / 4.2)
    f_res_min = 230.0 / C_max_42_f1
    print(f"\nExact Magnus 1D -C6/R^6 p-wave results (T=4.2 uK):")
    print(f"  c_p={c_p:.4f} -> beta_p^univ/T = {beta_univ_T:.3e} cm^3 s^-1 uK^-1 (Park: 1.2e-12)")
    print(f"  C_p={C_p:.4f} -> Gamma1(4.2 uK) = {Gamma1_42_uK:.4f} uK ({Gamma1_42_uK/MHZ_TO_UK*1e3:.2f} kHz), C_p/c_p = {ratio_Cp_cp:.4f}")
    print(f"  Exact 3D ceiling: C_max^3D(T) = {K_ceil_3D:.4f} * f_res * (E_vdW/T) -> at 4.2 uK: {C_max_42_f1:.1f}*f_res (opt Gamma2=Gamma1: {0.5*C_max_42_f1:.1f}*f_res)")
    print(f"  Park f_res=0.10 PBS example: C_max^3D <= {0.10*C_max_42_f1:.1f} vs obs 230 ({230.0/(0.10*C_max_42_f1):.2f}x violation!)")
    print(f"  Exact 3D lower bound (with +-10% C6 -> +-5% E_vdW): f_res >= {f_res_min:.3f} +- {0.05*f_res_min:.3f}")
    assert abs(beta_univ_T - 1.195e-12) < 1e-14
    assert 380.0 < C_max_42_f1 < 405.0 and f_res_min > 0.55

    # 3. Exact Quasi-2D flux partition & thermal + 25 mG inhomogeneity trilemma check
    def q2d_w(T):
        x = hw_z_uK / T
        fac = (2.0 / 3.0) * np.sqrt(2.0 * x)
        return (
            fac * (1.0 / x) * np.sqrt((1.0 - np.exp(-x)) / (1.0 + np.exp(-x))),
            fac * np.exp(-x) * (1.0 - np.exp(-x)) / ((1.0 - np.exp(-2.0 * x)) ** 1.5),
        )

    K_unit_2D = (4.0 * HBAR / mu_kg) * np.sqrt(2.0 * np.pi) * l_z_m * 1e6
    wi42, wa42 = q2d_w(4.2)
    x42 = hw_z_uK / 4.2
    A_in = (wi42 * beta_univ_T * 4.2) / (2.0 * K_unit_2D * np.sqrt((1 - np.exp(-x42)) / (1 + np.exp(-x42))) * (hw_z_uK / E_vdw_uK) ** 0.5 * (4.2 / E_vdw_uK))
    A_ax = (wa42 * beta_univ_T * 4.2) / (K_unit_2D * (1 - np.exp(-x42)) * np.exp(-x42) * (1 - np.exp(-2 * x42)) ** (-1.5) * (hw_z_uK / E_vdw_uK) ** 1.5)
    g1_ax = ratio_Cp_cp * E_vdw_uK * A_ax * (hw_z_uK / E_vdw_uK) ** 1.5
    g1_in_42 = ratio_Cp_cp * E_vdw_uK * A_in * (hw_z_uK / E_vdw_uK) ** 0.5 * (4.2 / E_vdw_uK)
    bg42 = beta_univ_T * 4.2 * (wi42 + wa42)
    c_ax_42 = (K_unit_2D * (1 - np.exp(-x42)) * np.exp(-x42) * (2 * np.pi * g1_ax / 4.2)) / bg42
    c_in_42 = (2 * K_unit_2D * (1 - np.exp(-x42)) * (2 * np.pi * np.exp(-1.0) * g1_in_42 / 4.2)) / bg42
    print(f"\nQuasi-2D (hbar*omega_z={hw_z_uK:.3f} uK, K_unit_2D={K_unit_2D:.2e} cm^3/s):")
    print(f"  Flux split at 1.8 uK: axial={q2d_w(1.8)[1]/sum(q2d_w(1.8))*100:.1f}%, in-plane={q2d_w(1.8)[0]/sum(q2d_w(1.8))*100:.1f}% | 4.2 uK: axial={wa42/(wi42+wa42)*100:.1f}%, in-plane={wi42/(wi42+wa42)*100:.1f}%")
    print(f"  Q2D single-mode ceilings at 4.2 uK: Axial(m=0,n_z=1)={c_ax_42:.1f}, In-plane(|m|=1,n_z=0)={c_in_42:.1f}, Sum={c_ax_42+c_in_42:.1f}")
    assert abs(A_ax / A_in - 2.0) < 1e-6 and c_ax_42 > 250.0 and c_in_42 > 250.0

    # Verify 3D thermal + 25 mG inhomogeneity trilemma (f_res=1.0, |a,b1> dmu=3.729 MHz/G)
    Es = np.geomspace(1e-3, 55.0, 1200)
    g1_3d = C_p * E_vdw_uK * (Es / E_vdw_uK) ** 1.5
    Pu_3d = c_p * (Es / E_vdw_uK) ** 1.5
    dBs = np.linspace(-200.0, 200.0, 401)
    sigB = 25.0 / (2.0 * np.sqrt(2.0 * np.log(2.0)))
    kern = np.exp(-0.5 * (dBs / sigB) ** 2)
    kern /= np.sum(kern)
    dmu_uK = c0[0][2] * MHZ_TO_UK / 1e3
    Ts = (1.33, 1.8, 3.0, 4.2, 4.4)
    norms = {T: trapz_compat(np.exp(-Es / T) * Pu_3d, Es) for T in Ts}

    def eval_chevy_3d(E0, Vc, gd, f_res=1.0):
        C_raw = {T: np.empty(len(dBs)) for T in Ts}
        for ib, dB in enumerate(dBs):
            Del = dmu_uK * dB
            s2 = (g1_3d * gd * Vc**2) / np.abs((Es - E0 + 0.5j * g1_3d) * (Es - Del + 0.5j * gd) - Vc**2) ** 2
            assert np.all(s2 <= 1.0 + 1e-10)
            for T in Ts:
                C_raw[T][ib] = (1.0 - f_res) + f_res * trapz_compat(np.exp(-Es / T) * s2, Es) / norms[T]
        C_c = {T: np.convolve(C_raw[T], kern, mode="same") for T in Ts}
        ip = int(np.argmax(C_c[4.2]))
        c42 = C_c[4.2]
        ab = dBs[c42 >= 0.5 * (c42[ip] + 1.0)]
        fw = float(ab[-1] - ab[0])
        le = float(np.polyfit(np.log(Ts), np.log([C_c[T][ip] * T for T in Ts]), 1)[0])
        return float(C_c[1.8][ip]), float(C_c[4.2][ip]), le, fw

    print("\n3D Chevy B-independent trilemma under 25 mG inhomogeneity (f_res=1.0, dmu=3.73 MHz/G):")
    for E0, Vc, gd in ((6.0, 2.0, 4.0), (6.5, 1.0, 2.2), (9.0, 2.0, 4.0)):
        c18, c42, le, fw = eval_chevy_3d(E0, Vc, gd, 1.0)
        print(f"  E0={E0:4.1f}, Vc={Vc:3.1f}, gd={gd:3.1f} uK -> C(1.8)={c18:5.1f}, C(4.2)={c42:5.1f}, l={le:.2f}, FWHM={fw:4.1f} mG")
        # Every point violates at least one of: C(4.2)>=200, l>=1.2, FWHM<=35 mG!
        assert not (c42 >= 200.0 and le >= 1.2 and fw <= 35.0)


if __name__ == "__main__":
    run_pillar_1a()
    run_pillar_1b()
    run_pillar_2()
    run_pillar_3()
    elapsed = time.perf_counter() - T_START
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (exit 0) in {elapsed:.2f} s.")
    print("=" * 78)
