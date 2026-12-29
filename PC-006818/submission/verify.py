#!/usr/bin/env python3
"""
Verification script for PC-006818 (Revised):
1. Quasistatic Reactive-Depolarization Upper Bounds:
   - Theorem 1A: xy-translationally invariant layered planar stacks (rank-1 coupling)
   - Theorem 1B: Arbitrary 3D laterally structured bodies (gratings, pillars, pores,
     rough surfaces) and arbitrary 3D substrates (shape-independent, domain-monotonic),
     plus resonant-dimer counterexample to planar-stack O(ln^4 zeta) scaling.
2. Sharpened Metallic s-Wave Constants (Local & Specular Kliewer-Fuchs Anomalous Skin
   Effect) and Quantitative Resolution of Dedkov (2021, 2026) vs Rekhviashvili (2025, 2026).
3. Electrostatic Patch-Potential Ohmic Friction vs Trapped-Charge Noise Floor and
   Particle-Surface Benchmarks (Layered and Arbitrary-3D Substrates).
4. Quantitative Audit of arXiv:2403.06051.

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

# Dedkov (2021) JETP Lett. 114, 713 [Pis'ma ZhETF 114, 779] Au Bloch-Gruneisen parameters
WP_AU_DED = 9.03 * E_CHG / HBAR   # 1.37185e16 s^-1
THETA_D_AU = 170.0                # K

def nu_BG_Au_dedkov(T):
    """Bloch-Gruneisen scattering rate (s^-1) from Dedkov (2021) Eq. (6)."""
    val, _ = integrate.quad(
        lambda x: (x**5) / (np.sinh(0.5 * x)**2) if x < 500.0 else 0.0,
        0.0, THETA_D_AU / T, epsabs=1e-14, epsrel=1e-11
    )
    return 0.0212 * ((T / THETA_D_AU)**5) * val * E_CHG / HBAR

def eps_Au(w, gam=GAM_AU_300):
    return 1.0 - WP_AU**2 / (w * (w + 1j * gam))

def eps_Cu(w, gam=GAM_CU_273):
    return 1.0 - WP_CU**2 / (w * (w + 1j * gam))

# =============================================================================
# Gauss-Legendre helper for accurate x = kappa * d integration
# =============================================================================
def make_gl_x_grid(x_max=22.0, n_lo=40, n_hi=56):
    """Two-panel Gauss-Legendre quadrature on [0, 1] and [1, x_max]."""
    p1, w1 = np.polynomial.legendre.leggauss(n_lo)
    x1, wx1 = 0.5 * (p1 + 1.0), 0.5 * w1
    p2, w2 = np.polynomial.legendre.leggauss(n_hi)
    x2, wx2 = 1.0 + 0.5 * (x_max - 1.0) * (p2 + 1.0), 0.5 * (x_max - 1.0) * w2
    return np.concatenate([x1, x2]), np.concatenate([wx1, wx2])

# =============================================================================
# Core bound helpers (Theorem 1A: planar stacks; Theorem 1B: arbitrary 3D)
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
    """Theorem 1A: Closed-form 1D maximization of the xy-invariant layered-stack bound."""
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

def C_mixed_3d_exact(aA, bA, aB, bB):
    """Theorem 1B: Exact upper bound on inf_{s>0} ||D Y D||_2 / (wA wB) using 0 <= L_tot <= I,
    evaluated analytically via all critical points of the piecewise rational function in r >= 0."""
    dA, dB = d_min_ab(aA, bA), d_min_ab(aB, bB)

    def eval_for_s(s):
        n2, n1, n0 = bA * s, bA / s + bB * s, bB / s
        cands = [0.0]
        if abs(aA) > 1e-18 and (-aB / aA) > 0.0:
            cands.append(-aB / aA)
        if abs(aA + 1.0) > 1e-18 and (-(aB + 1.0) / (aA + 1.0)) > 0.0:
            cands.append(-(aB + 1.0) / (aA + 1.0))
        pieces = [
            (aA**2 + bA**2, aA * aB + bA * bB, aB**2 + bB**2),
            ((aA + 1.0)**2 + bA**2, (aA + 1.0) * (aB + 1.0) + bA * bB, (aB + 1.0)**2 + bB**2),
            (bA**2, bA * bB, bB**2),
        ]
        for d2, d1, d0 in pieces:
            qa = 2.0 * n2 * d1 - n1 * d2
            qb = 2.0 * (n2 * d0 - n0 * d2)
            qc = n1 * d0 - 2.0 * n0 * d1
            if abs(qa) > 1e-30:
                disc = qb * qb - 4.0 * qa * qc
                if disc >= 0.0:
                    sq = np.sqrt(disc)
                    for rt in [(-qb + sq) / (2.0 * qa), (-qb - sq) / (2.0 * qa)]:
                        if rt > 0.0:
                            cands.append(rt)
            elif abs(qb) > 1e-30:
                rt = -qc / qb
                if rt > 0.0:
                    cands.append(rt)
        best = (bA * s) / dA  # limit r -> infinity
        for r in cands:
            ell = np.clip(-(aA * r + aB) / (1.0 + r), 0.0, 1.0)
            val = (bA * r + bB) * (s * r + 1.0 / s) / (((aA + ell) * r + (aB + ell))**2 + (bA * r + bB)**2)
            if val > best:
                best = val
        return best

    s0 = np.sqrt((bB / dB) / (bA / dA))
    best_val = eval_for_s(s0)
    for mult in [0.25, 0.5, 0.7, 1.4, 2.0, 4.0]:
        v = eval_for_s(s0 * mult)
        if v < best_val:
            best_val = v
    return best_val

# =============================================================================
# Section 1: Operator Identities, Theorem 1A (Planar Stacks), Theorem 1B (3D Any-Shape)
# =============================================================================
def verify_section_1():
    print("=" * 78)
    print("SECTION 1: Operator Identities, Theorem 1A (Planar Stacks), & Theorem 1B (3D)")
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

    # 1A'. Direct 2-oscillator Langevin perturbation check of Phi_drag = 2 Tr[K Y K Y]
    w0A, w0B, gA, gB = 1.2, 1.5, 0.3, 0.25
    L0 = np.array([[0.4, 0.15], [0.15, 0.5]])
    K0 = np.array([[0.0, 0.22], [0.22, 0.0]])
    def W_2osc(w):
        return np.linalg.inv(np.diag([w0A**2 - w**2 - 1j * gA * w, w0B**2 - w**2 - 1j * gB * w]) + L0)
    gamma_kubo, _ = integrate.quad(
        lambda w: (1.0 / (2.0 * np.pi * w**2)) * 2.0 * np.trace(K0 @ W_2osc(w).imag @ K0 @ W_2osc(w).imag),
        1e-6, 40.0, epsrel=1e-10, limit=200
    )
    Om = 1e-4
    gamma_resp_pos, _ = integrate.quad(
        lambda w: (0.5 / (2.0 * np.pi * Om)) * (
            np.trace(K0 @ W_2osc(w + Om) @ K0 @ (2.0 * W_2osc(w).imag / w))
            + np.trace(K0 @ W_2osc(w - Om).conj() @ K0 @ (2.0 * W_2osc(w).imag / w))
        ).imag,
        1e-5, 40.0, epsrel=1e-9, limit=200
    )
    rel_langevin = abs(2.0 * gamma_resp_pos - gamma_kubo) / gamma_kubo
    print(f"2-oscillator Langevin check of Phi_drag = 2 Tr[K Y K Y]: rel error = {rel_langevin:.2e}")
    assert rel_langevin < 1e-5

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
    ratio_1e3 = I3_opt_closed(1e3) / (0.75 * integrate.quad(lambda t: t**2 * 1e3 / (np.exp(t) + 1e3), 0.0, 80.0)[0])
    ratio_1e6 = I3_opt_closed(1e6) / (0.75 * integrate.quad(lambda t: t**2 * 1e6 / (np.exp(t) + 1e6), 0.0, 80.0)[0])
    print(f"Closed-form I3_opt(M) max relative error vs quad: {max_i3_err:.2e}")
    print(f"Opt-to-planar-resonance ratio I3_opt/I3_sc: M<=1 => 1.000, M=1e3 => {ratio_1e3:.4f}, M=1e6 => {ratio_1e6:.4f}")
    assert max_i3_err < 1e-11

    # 1C. Theorem 1A (xy-invariant layered planar stacks, rank-1 L_AB): 7,000 random PSD matrices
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
    print("\nTheorem 1A (layered planar stacks, rank-1 L_AB) — 7,000 random PSD tests:")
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

    # 1D. Theorem 1B (arbitrary 3D laterally structured bodies, full-rank L_AB & arbitrary K_AB):
    # Verify exact 3D real-space identity sum_{i,j} (d_x L_ij^vac)^2 = (18 R^2 + 36 x^2) / (16 pi^2 R^10)
    # and half-space Hilbert-Schmidt norm ||K_{Omega_A Omega_B}||_F^2 / A = 3 / (128 pi d^4)
    def sum_dLdx_sq_exact(x, y, z):
        r = np.array([x, y, z])
        R2 = float(np.dot(r, r))
        R = np.sqrt(R2)
        M = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                di = 1.0 if i == 0 else 0.0
                dj = 1.0 if j == 0 else 0.0
                dij = 1.0 if i == j else 0.0
                M[i, j] = -(3.0 * (di * r[j] + r[i] * dj) / R**5 - 15.0 * r[i] * r[j] * x / R**7 + 3.0 * dij * x / R**5) / (4.0 * np.pi)
        return np.sum(M**2)

    for pt in [(0.3, 0.7, 1.2), (1.1, 0.2, 0.9), (0.0, 0.5, 2.0)]:
        x, y, z = pt
        R2 = x**2 + y**2 + z**2
        val_ex = sum_dLdx_sq_exact(x, y, z)
        val_an = (18.0 * R2 + 36.0 * x**2) / (16.0 * np.pi**2 * R2**5)
        assert abs(val_ex - val_an) / val_an < 1e-14
    K2_real = (18.0 / 3.0 + 36.0 / 24.0) / (16.0 * np.pi * 20.0)
    K2_fourier = 3.0 / (128.0 * np.pi)
    assert abs(K2_real - K2_fourier) / K2_fourier < 1e-14

    # Verify exact bounding-sphere integral (1/V) int_{B(z_a, R)} z^-5 d^3r = z_a / (z_a^2 - R^2)^3
    for za, R in [(100.0, 10.0), (100.0, 30.0), (100.0, 50.0)]:
        V_s = (4.0 / 3.0) * np.pi * R**3
        avg_num, _ = integrate.quad(lambda u: np.pi * (R**2 - u**2) / (za + u)**5, -R, R, epsrel=1e-13)
        avg_an = za / ((za**2 - R**2)**3)
        assert abs(avg_num / V_s - avg_an) / avg_an < 1e-12
    print(f"\n3D real-space ||K||_F^2/A (d=1) = {K2_real:.12e} == 3/(128 pi) = {K2_fourier:.12e}")
    print(f"Exact bounding-sphere factor (R/z_a=0.1): z_a^6/(z_a^2-R^2)^3 = {1.0 / (1.0 - 0.01)**3:.6f}")

    # 7,000 random non-rank-1 PSD tests of Theorem 1B across all 7 regimes
    print("\nTheorem 1B (arbitrary 3D lateral structuring, full-rank L_AB & K_AB) — 7,000 random PSD tests:")
    for name, gen in regimes:
        max_ratio = 0.0
        for _ in range(1000):
            cA, cB = gen()
            identical = cB is None
            if identical:
                cB = cA
            NA, NB = 5, 5
            N = NA + NB
            Q, _ = np.linalg.qr(rng.standard_normal((N, N)))
            Ltot = (Q * rng.uniform(0.0, 1.0, N)) @ Q.T
            K_ab = rng.standard_normal((NA, NB))
            Ktot = np.block([[np.zeros((NA, NA)), K_ab], [K_ab.T, np.zeros((NB, NB))]])
            invV = np.diag([1.0 / cA] * NA + [1.0 / cB] * NB)
            Y = np.linalg.inv(invV + Ltot).imag
            phi = 2.0 * np.trace(Ktot @ Y @ Ktot @ Y)
            if identical:
                a, b = (1.0 / cA).real, -(1.0 / cA).imag
                bnd = 4.0 * ((b / d_min_ab(a, b))**2) * np.sum(K_ab**2)
            else:
                aA, bA = (1.0 / cA).real, -(1.0 / cA).imag
                aB, bB = (1.0 / cB).real, -(1.0 / cB).imag
                cm = C_mixed_3d_exact(aA, bA, aB, bB)
                bnd = 4.0 * (cm**2) * np.sum(K_ab**2)
            ratio = phi / bnd
            if ratio > max_ratio:
                max_ratio = ratio
        print(f"  {name:34s}: max(Phi_exact / 3D_bnd) = {max_ratio:.6f} <= 1.0")
        assert max_ratio <= 1.0 + 1e-10

    # Laterally sliding resonant-dimer counterexample: proves Phi_drag ~ zeta^2 (instantaneous)
    # and <Phi_drag>_x ~ zeta^1 (laterally averaged), violating any O(ln^4 zeta) planar Landauer cap
    R_s, d_gap = 0.25, 1.0
    V_s = (4.0 / 3.0) * np.pi * R_s**3
    z_sep = d_gap + 2.0 * R_s
    def L_vac_3(x, y, z):
        r = np.array([x, y, z])
        r2 = float(np.dot(r, r))
        return -(3.0 * np.outer(r, r) - r2 * np.eye(3)) / (4.0 * np.pi * (r2**2.5))
    def K_vac_3(x, y, z):
        eps = 1e-6
        return (L_vac_3(x + eps, y, z) - L_vac_3(x - eps, y, z)) / (2.0 * eps)

    x0 = 0.5
    LAB0 = V_s * L_vac_3(x0, 0.0, z_sep)
    KAB0 = V_s * K_vac_3(x0, 0.0, z_sep)
    Ltot0 = np.block([[(1.0 / 3.0) * np.eye(3), LAB0], [LAB0.T, (1.0 / 3.0) * np.eye(3)]])
    Ktot0 = np.block([[np.zeros((3, 3)), KAB0], [KAB0.T, np.zeros((3, 3))]])
    a_res = -np.linalg.eigvalsh(Ltot0)[0]
    xs_avg = np.linspace(-3.0, 3.0, 600)
    Lx_list = [V_s * L_vac_3(xv, 0.0, z_sep) for xv in xs_avg]
    Kx_list = [V_s * K_vac_3(xv, 0.0, z_sep) for xv in xs_avg]
    print("\nResonant-dimer lateral-sliding counterexample (polariton mode a = -lambda_min(x0=0.5)):")
    dimer_vals = []
    for b in [1e-1, 1e-2, 1e-3, 1e-4]:
        Y0 = np.linalg.inv((a_res - 1j * b) * np.eye(6) + Ltot0).imag
        phi0 = 2.0 * np.trace(Ktot0 @ Y0 @ Ktot0 @ Y0)
        bnd0 = 4.0 * ((1.0 / b)**2) * np.sum(KAB0**2)
        phis = []
        for Lx, Kx in zip(Lx_list, Kx_list):
            Lt = np.block([[(1.0 / 3.0) * np.eye(3), Lx], [Lx.T, (1.0 / 3.0) * np.eye(3)]])
            Kt = np.block([[np.zeros((3, 3)), Kx], [Kx.T, np.zeros((3, 3))]])
            Yx = np.linalg.inv((a_res - 1j * b) * np.eye(6) + Lt).imag
            phis.append(2.0 * np.trace(Kt @ Yx @ Kt @ Yx))
        phi_avg = float(np.mean(phis))
        dimer_vals.append((1.0 / b, phi0, phi_avg, bnd0))
        print(f"  zeta={1/b:7.0e}: Phi(x0)={phi0:.4e} (Phi*b^2={phi0*b**2:.3e}) | <Phi>_x={phi_avg:.4e} (<Phi>*b={phi_avg*b:.3e}) | 3D_bnd={bnd0:.4e}")
        assert phi0 <= bnd0
    # Assert super-logarithmic growth (zeta=1e4 / zeta=1e3 grows by ~72x instantaneously and ~9.3x x-averaged)
    assert dimer_vals[-1][1] / dimer_vals[-2][1] > 50.0
    assert dimer_vals[-1][2] / dimer_vals[-2][2] > 8.0

    # 1E. Blackbody propagating-wave limit at 300 K
    gamma_bb_300 = SIGMA_SB * (300.0**4) / (C0**2)
    print(f"\nPropagating-wave blackbody limit Gamma_BB(300K) = sigma_SB T^4 / c^2 = {gamma_bb_300:.4e} kg s^-1 m^-2")
    assert abs(gamma_bb_300 - 5.1104e-15) / 5.1104e-15 < 1e-3

# =============================================================================
# Section 2: Layered Planar-Stack (Thm 1A) & Arbitrary-3D (Thm 1B) Material Bounds
# =============================================================================
def verify_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: Layered Planar-Stack (1A) & Arbitrary-3D (1B) Bounds vs Retarded Flat")
    print("=" * 78)

    w_ir = np.unique(np.concatenate([
        np.geomspace(1e8, 5e13, 120),
        np.linspace(5e13, 2.8e14, 1500),
        np.geomspace(2.8e14, 2e15, 100),
    ]))
    w_bst = np.unique(np.concatenate([
        np.geomspace(1e5, 4e9, 100),
        np.linspace(4e9, 1.6e10, 1500),
        np.geomspace(1.6e10, 1e13, 100),
    ]))
    w_5k = np.unique(np.concatenate([
        np.geomspace(1e1, 2e4, 100),
        np.linspace(2e4, 1.0e5, 1600),
        np.geomspace(1.0e5, 1e8, 100),
    ]))

    xs, wxs = make_gl_x_grid(x_max=22.0, n_lo=40, n_hi=56)
    em2 = np.exp(-2.0 * xs)

    def eval_identical(name, eps_fn, d, T, w_grid):
        v_rp = np.zeros(len(w_grid))
        v_rs = np.zeros(len(w_grid))
        v_qp = np.zeros(len(w_grid))
        v_b1a = np.zeros(len(w_grid))
        v_b1b = np.zeros(len(w_grid))
        for i, w in enumerate(w_grid):
            xth = HBAR * w / (2.0 * KB * T)
            if xth > 300.0:
                continue
            tpref = (KB * T / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * T * np.sinh(xth)**2))
            eps = eps_fn(w)
            chi = eps - 1.0
            dm, cr, a, b = d_min_chi(chi)
            v_b1a[i] = w * tpref * cr * I3_opt_closed(0.25 / dm) / (4.0 * np.pi * d**4)
            v_b1b[i] = w * tpref * (3.0 / (32.0 * np.pi * d**4)) * ((b / dm)**2)
            Rp_qs = chi / (chi + 2.0)
            Tp_qs = 4.0 * (Rp_qs.imag**2) * em2 / np.abs(1.0 - (Rp_qs**2) * em2)**2
            v_qp[i] = w * tpref * np.sum(wxs * (xs**3) * Tp_qs) / (4.0 * np.pi * d**4)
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
            v_rp[i] = w * tpref * np.sum(wxs * (q2 * kap / d) * Tp) / (4.0 * np.pi)
            v_rs[i] = w * tpref * np.sum(wxs * (q2 * kap / d) * Ts) / (4.0 * np.pi)
        lnw = np.log(w_grid)
        rp = np.trapezoid(v_rp, lnw)
        rs = np.trapezoid(v_rs, lnw)
        qp = np.trapezoid(v_qp, lnw)
        b1a = np.trapezoid(v_b1a, lnw)
        b1b = np.trapezoid(v_b1b, lnw)
        assert qp <= b1a <= b1b
        print(
            f"{name:10s} d={d*1e9:3.0f}nm T={T:3.0f}K | Ret_p={rp:.4e} | QS_p={qp:.4e} "
            f"| Planar(1A)={b1a:.4e} ({b1a/qp:6.1f}x) | 3D(1B)={b1b:.4e} ({b1b/qp:8.1f}x)"
        )
        return rp, rs, qp, b1a, b1b

    res = {}
    for T in [77.0, 300.0, 600.0]:
        res[("SiO2", T)] = eval_identical("SiO2-SiO2", eps_SiO2, 100e-9, T, w_ir)
    for T in [77.0, 300.0, 600.0]:
        res[("SiC", T)] = eval_identical("SiC-SiC", eps_SiC, 100e-9, T, w_ir)
    res[("BST", 300.0)] = eval_identical("BST-BST", eps_BST, 100e-9, 300.0, w_bst)
    res[("Meta5k", 300.0)] = eval_identical("Meta5kHz", eps_meta5k, 100e-9, 300.0, w_5k)

    # Mixed dielectric pair SiO2-SiC: both Theorem 1A (layered stack) and Theorem 1B (arbitrary 3D)
    xs_m, wxs_m = make_gl_x_grid(x_max=18.0, n_lo=24, n_hi=40)
    em2_m = np.exp(-2.0 * xs_m)
    gs_m = 0.5 * np.exp(-xs_m)
    v_flat = np.zeros(len(w_ir))
    v_b1a = np.zeros(len(w_ir))
    v_b1b = np.zeros(len(w_ir))
    for i, w in enumerate(w_ir):
        xth = HBAR * w / (2.0 * KB * 300.0)
        if xth > 300.0:
            continue
        tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
        cA, cB = eps_SiO2(w) - 1.0, eps_SiC(w) - 1.0
        RA, RB = cA / (cA + 2.0), cB / (cB + 2.0)
        Tf = 4.0 * RA.imag * RB.imag * em2_m / np.abs(1.0 - RA * RB * em2_m)**2
        Tb = np.array([mixed_rank1_bound(cA, cB, g) for g in gs_m])
        aA, bA = (1.0 / cA).real, -(1.0 / cA).imag
        aB, bB = (1.0 / cB).real, -(1.0 / cB).imag
        cm = C_mixed_3d_exact(aA, bA, aB, bB)
        v_flat[i] = w * tpref * np.sum(wxs_m * (xs_m**3) * Tf) / (4.0 * np.pi * (100e-9)**4)
        v_b1a[i] = w * tpref * np.sum(wxs_m * (xs_m**3) * Tb) / (4.0 * np.pi * (100e-9)**4)
        v_b1b[i] = w * tpref * (3.0 / (32.0 * np.pi * (100e-9)**4)) * (cm**2)
    gf_mix = np.trapezoid(v_flat, np.log(w_ir))
    gb1a_mix = np.trapezoid(v_b1a, np.log(w_ir))
    gb1b_mix = np.trapezoid(v_b1b, np.log(w_ir))
    assert gf_mix < gb1a_mix < gb1b_mix
    print(
        f"SiO2-SiC   d=100nm T=300K | QS_p={gf_mix:.4e} "
        f"| Planar(1A)={gb1a_mix:.4e} ({gb1a_mix/gf_mix:6.1f}x) | 3D(1B)={gb1b_mix:.4e} ({gb1b_mix/gf_mix:8.1f}x)"
    )

    # Low-frequency spectral tightness at w = 1e12 rad/s vs naive VMJR zeta-bound
    print("\nLow-frequency spectral comparison at w = 1e12 rad/s (dimensionless Phi*4*pi*d^4):")
    for name, fn in [("SiO2", eps_SiO2), ("SiC", eps_SiC)]:
        w = 1e12
        chi = fn(w) - 1.0
        dm, cr, _, b = d_min_chi(chi)
        phi_1a = cr * I3_opt_closed(0.25 / dm)
        phi_1b = 0.375 * ((b / dm)**2)  # (3 / (32 pi d^4)) * 4 pi d^4 = 3/8
        zeta = abs(chi)**2 / chi.imag
        phi_vmjr = I3_opt_closed(0.25 * zeta**2)
        Rp = chi / (chi + 2.0)
        phi_flat = np.sum(wxs * (xs**3) * 4.0 * (Rp.imag**2) * em2 / np.abs(1.0 - (Rp**2) * em2)**2)
        print(
            f"  {name:4s}: flat={phi_flat:.3e} | Thm1A={phi_1a:.3e} ({phi_1a/phi_flat:.1f}x) "
            f"| Thm1B={phi_1b:.3e} ({phi_1b/phi_flat:.1f}x) | Naive VMJR={phi_vmjr:.3e} (VMJR/1A={phi_vmjr/phi_1a:.2e}x, VMJR/1B={phi_vmjr/phi_1b:.2e}x)"
        )
        assert phi_flat <= phi_1a <= phi_1b < 1e-9 * phi_vmjr

    return res

# =============================================================================
# Section 3: Exact Metallic s-Wave Constants (Local & Kliewer-Fuchs Anomalous)
#            and Direct Resolution of Dedkov (2021, 2026) vs Rekhviashvili (2025, 2026)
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
    print("SECTION 3: Metallic s-Wave Constants, Anomalous T/d Law & Dedkov/Rekhviashvili Audit")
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
    I_par_born_num, _ = integrate.quad(lambda u: (R_loc(u).imag**2) / (u**2), 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)
    assert abs(I_par_born_num / (8.0 * np.pi**2) - C_s_par_born) / C_s_par_born < 1e-10
    print(f"Local s-wave C_{{s,par}}       = {C_s_par:.10e}  (Born (3pi-8)/(96pi^2) = {C_s_par_born:.10e}, {100*C_s_par_born/C_s_par:.2f}%)")
    print(f"Local s-wave C_{{s,perp}}      = {C_s_perp:.10e}  (Born (3pi-8)/(48pi^2) = {C_s_perp_born:.10e}, {100*C_s_perp_born/C_s_perp:.2f}%)")
    print(f"VP 2003 [cond-mat/0605522] Eq. (58) factor 1/4 overestimates parallel by {0.25/C_s_par:.2f}x and normal by {0.25/C_s_perp:.2f}x")
    assert abs(0.25 / C_s_par - 164.6722) < 0.01
    assert abs(0.25 / C_s_perp - 68.5770) < 0.01

    # 3B. Exact specular Kliewer-Fuchs anomalous-skin-effect constants C_{s,par}^anom & C_{s,perp}^anom
    th128, wt128 = np.polynomial.legendre.leggauss(128)
    th128 = 0.25 * np.pi * (th128 + 1.0)
    wt128 = 0.25 * np.pi * wt128
    cos3 = np.cos(th128)**3

    def R_anom_over_v(v):
        Fm1_over_v = (2j / np.pi) * np.sum(wt128 * cos3 / (1.0 - 1j * v * cos3))
        F = 1.0 + v * Fm1_over_v
        return Fm1_over_v / (F + 1.0)

    def exact_t_integrals(R):
        z = R * R
        a, b = z.real, abs(z.imag)
        r2 = a * a + b * b
        if r2 < 1e-12:
            return 1.0 + a + (4.0 * a * a - r2) / 3.0, 0.5 + (4.0 / 3.0) * a
        if b < 1e-15:
            return 1.0 / (1.0 - a), 1.0 / (2.0 * (1.0 - a)**2)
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
    c_cross = C_s_anom_par / C_s_par
    print(f"Anomalous s-wave C_{{s,par}}^anom  = {C_s_anom_par:.10e}  (Born = {C_s_anom_par_born:.10e}, {100*C_s_anom_par_born/C_s_anom_par:.2f}%)")
    print(f"Anomalous s-wave C_{{s,perp}}^anom = {C_s_anom_perp:.10e}")
    print(f"Exact classical crossover ratio C_anom/C_loc = {c_cross:.6f}  =>  Gamma_anom/Gamma_loc = {c_cross:.4f} * d / ell(T)")
    assert abs(C_s_anom_par - 5.001512e-3) / 5.001512e-3 < 1e-4

    # 3C. Verify Boltzmann longitudinal (Rekhviashvili 2025 Eq. 2) vs transverse (Kliewer-Fuchs) conductivity
    # and collisionless Landau damping Im(eps_t) > 0 for |omega| < Q v_F as nu -> 0
    for kl in [0.5, 5.0, 50.0, 500.0]:
        sigL_num, _ = integrate.quad(lambda mu: 1.5 * (mu**2) / (1.0 + (kl * mu)**2), -1.0, 1.0, epsabs=1e-15, epsrel=1e-12, points=[0.0])
        sigL_an = (3.0 / (kl**2)) * (1.0 - np.arctan(kl) / kl)
        sigT_num, _ = integrate.quad(lambda mu: 0.75 * (1.0 - mu**2) / (1.0 + (kl * mu)**2), -1.0, 1.0, epsabs=1e-15, epsrel=1e-12, points=[0.0])
        sigT_an = (1.5 / (kl**3)) * (((kl**2) + 1.0) * np.arctan(kl) - kl)
        ft_val = f_t_vec(np.array([1j / kl]))[0]
        assert abs(sigL_num - sigL_an) / sigL_an < 1e-12
        assert abs(sigT_num - sigT_an) / sigT_an < 1e-12
        assert abs(ft_val.real - sigT_an) / sigT_an < 1e-12 and abs(ft_val.imag) < 1e-13
    # Verify collisionless Landau damping (nu -> 0, |w| < Q v_F): Im(eps_t) = +3 pi wp^2 / (4 w Q v_F) > 0
    u_landau = np.array([1e-3 + 1e-12j])
    eps_t_im_num = (-f_t_vec(u_landau)[0] / (u_landau[0].real * u_landau[0])).imag  # normalized by wp^2 / (Q v_F)^2
    # Wait: eps_t = 1 - wp^2/(w(w+i0)) f_t((w+i0)/(Q vF)). Since f_t(x+i0) = (3/4)x[2x + (1-x^2)(ln|(1+x)/(1-x)| - i pi)] for 0<x<1:
    # Im(-f_t(x+i0)) = +(3 pi / 4) x (1 - x^2), so Im(eps_t) = (wp^2 / w^2) * (3 pi / 4) * (w / (Q vF)) * (1 - (w/(Q vF))^2) -> +(3 pi wp^2)/(4 w Q vF)!
    im_ft_exact = -f_t_vec(u_landau)[0].imag
    im_ft_landau = 0.75 * np.pi * u_landau[0].real * (1.0 - u_landau[0].real**2)
    assert abs(im_ft_exact - im_ft_landau) / im_ft_landau < 1e-8
    print("Verified: Rekhviashvili (2025) Eq. (2) = longitudinal sigma_L ~ 3/(kl)^2; transverse sigma_T = f_t(i/(kl)) ~ 3pi/(4kl);")
    print(f"          collisionless Landau damping Im(eps_t) > 0 for |w| < Q v_F verified to {abs(im_ft_exact-im_ft_landau)/im_ft_landau:.2e}.")

    # 3D. Converged full local & specular Kliewer-Fuchs evaluator (Gauss-Legendre in x + adaptive q_anom)
    xs_m, wxs_m = make_gl_x_grid(x_max=18.0, n_lo=36, n_hi=44)
    em2_m = np.exp(-2.0 * xs_m)
    th80, wt80 = np.polynomial.legendre.leggauss(80)
    th80 = 0.25 * np.pi * (th80 + 1.0)
    wt80 = 0.25 * np.pi * wt80
    tan80 = np.tan(th80)
    sec2_wt80 = wt80 / (np.cos(th80)**2)

    def gamma_s_metal(d, T, wp, gam, vF, nonlocal_flag=True):
        sig = EPS0 * wp**2 / gam
        w_loc = 1.0 / (MU0 * sig * d**2)
        w_anom = 4.0 * C0**2 * vF / (3.0 * np.pi * wp**2 * d**3)
        w_th = KB * T / HBAR
        w_min = max(min(1e-4 * min(w_loc, w_anom, gam), 1e1), 1e-4)
        w_max = min(1.5e15, 30.0 * w_th)
        ws = np.geomspace(w_min, max(w_max, 1e6), 260)
        vals = np.zeros(len(ws))
        for i, w in enumerate(ws):
            xth = HBAR * w / (2.0 * KB * T)
            if xth > 300.0:
                continue
            tpref = (KB * T / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * T * np.sinh(xth)**2))
            k0 = w / C0
            kap = xs_m / d
            q2 = kap**2 + k0**2
            q = np.sqrt(q2)
            kz = 1j * kap
            if not nonlocal_flag:
                eps = 1.0 - wp**2 / (w * (w + 1j * gam))
                kzm = np.sqrt(eps * k0**2 - q2 + 0j)
                kzm = np.where(kzm.imag < 0, -kzm, kzm)
                Rs = (kz - kzm) / (kz + kzm)
            else:
                q_anom = ((0.75 * np.pi * wp**2 * w) / (C0**2 * vF))**(1.0 / 3.0)
                q_loc = np.sqrt(wp**2 / C0**2 * (w / max(gam, w)))
                scale = np.maximum(np.maximum(q, q_anom), q_loc)[:, None]
                qz = scale * tan80[None, :]
                dqz = scale * sec2_wt80[None, :]
                Q = np.sqrt(q2[:, None] + qz**2)
                u = (w + 1j * gam) / (Q * vF)
                ft = f_t_vec(u)
                eps_t = 1.0 - (wp**2 / (w * (w + 1j * gam))) * ft
                Zs = (2j / np.pi) * np.sum(dqz / ((k0**2) * eps_t - Q**2), axis=1)
                Rs = (kz * Zs - 1.0) / (kz * Zs + 1.0)
            Ts = 4.0 * (Rs.imag**2) * em2_m / np.abs(1.0 - (Rs**2) * em2_m)**2
            vals[i] = w * tpref * np.sum(wxs_m * (q2 * kap / d) * Ts) / (4.0 * np.pi)
        return np.trapezoid(vals, np.log(ws))

    print("\nCu (T=273K, wp=1.6e16, gam=2.5e13) benchmark vs Exact Asymptote & VP 2003 Eq. (58):")
    for d in [10e-9, 100e-9, 1e-6]:
        g_loc = gamma_s_metal(d, 273.0, WP_CU, GAM_CU_273, VF_CU, False)
        g_nl = gamma_s_metal(d, 273.0, WP_CU, GAM_CU_273, VF_CU, True)
        g_asym = C_s_par * MU0 * SIG_CU_273 * KB * 273.0 / (d**2)
        g_vp58 = 0.25 * MU0 * SIG_CU_273 * KB * 273.0 / (d**2)
        print(f"  d={d*1e9:6.1f}nm: Local={g_loc:.4e} | Nonlocal={g_nl:.4e} | Asym={g_asym:.4e} ({g_loc/g_asym:.4f}) | VP58/Loc={g_vp58/g_loc:.1f}x")
    g_cu_1um = gamma_s_metal(1e-6, 273.0, WP_CU, GAM_CU_273, VF_CU, False)
    assert abs(g_cu_1um / (C_s_par * MU0 * SIG_CU_273 * KB * 273.0 / 1e-12) - 1.0) < 0.01

    print("\nAu s-wave Thermal Casimir Friction: Local Drude vs Specular Kliewer-Fuchs Nonlocal:")
    au_table = {}
    for d in [10e-9, 50e-9, 100e-9, 154e-9, 500e-9]:
        g_anom_4K = C_s_anom_par * (WP_AU**2 * KB * 4.0) / (C0**2 * VF_AU * d)
        for label, T, rrr in [("300K (RRR=1)", 300.0, 1.0), ("77K (RRR=5)", 77.0, 5.0),
                              ("4K (RRR=100)", 4.0, 100.0), ("4K (RRR=1000)", 4.0, 1000.0)]:
            gam = GAM_AU_300 / rrr
            gl = gamma_s_metal(d, T, WP_AU, gam, VF_AU, False)
            gn = gamma_s_metal(d, T, WP_AU, gam, VF_AU, True)
            au_table[(d, label)] = (gl, gn)
            extra = f" | Anom4K_asym={g_anom_4K:.4e}" if label == "4K (RRR=1000)" else ""
            print(f"  d={d*1e9:5.1f}nm | {label:14s} | Local={gl:.4e} | Nonlocal={gn:.4e} | NL/Loc={gn/gl:.5f}{extra}")

    assert au_table[(100e-9, "4K (RRR=1000)")][1] / au_table[(100e-9, "4K (RRR=1000)")][0] < 0.011
    assert au_table[(10e-9, "4K (RRR=1000)")][1] / au_table[(10e-9, "4K (RRR=1000)")][0] < 0.0015
    assert au_table[(100e-9, "4K (RRR=100)")][0] > au_table[(100e-9, "300K (RRR=1)")][0]
    assert au_table[(100e-9, "4K (RRR=100)")][1] < 0.15 * au_table[(100e-9, "300K (RRR=1)")][1]

    # 3F. Direct quantitative comparison with Dedkov (2021) & Rekhviashvili (2025, 2026)
    print("\nDirect Comparison with Dedkov (2021) Bloch-Gruneisen Au Model (wp=9.03 eV, theta_D=170 K):")
    for d_nm in [10.0, 100.0]:
        d = d_nm * 1e-9
        for label, T, T0 in [("T=300K, T0=1K", 300.0, 1.0), ("T=10K, T0=1K", 10.0, 1.0),
                             ("T=3K, T0=3K", 3.0, 3.0), ("T=1K, T0=1K", 1.0, 1.0)]:
            gam = nu_BG_Au_dedkov(T0) + nu_BG_Au_dedkov(T)
            ell = VF_AU / gam
            gl = gamma_s_metal(d, T, WP_AU_DED, gam, VF_AU, False)
            gn = gamma_s_metal(d, T, WP_AU_DED, gam, VF_AU, True)
            g_asym = C_s_anom_par * (WP_AU_DED**2 * KB * T) / (C0**2 * VF_AU * d)
            print(f"  d={d_nm:4.0f}nm | {label:14s} | ell={ell*1e6:.2e}um | Local={gl:.4e} | KF_Nonlocal={gn:.4e} | Anom_T/d={g_asym:.4e} | Loc/KF={gl/gn:.2e}x")

    # Check Dedkov (2021) Eq. (9) / Universe Eq. (16) Jacobian y^2 vs exact y^3 at T=1K, nu_0=0:
    gam_1k = nu_BG_Au_dedkov(1.0)
    alpha_1k = HBAR * gam_1k / (KB * 1.0)
    beta_1k = gam_1k / WP_AU_DED
    ts_d = np.geomspace(1e-6, 1e3 / max(alpha_1k, 1e-3), 240)
    def dedkov_eq9(a_nm, y_pow):
        lam = WP_AU_DED * (a_nm * 1e-9) / C0
        pref = (HBAR / (8.0 * np.pi**2)) * ((WP_AU_DED / C0)**4) / alpha_1k
        ys = np.geomspace(1e-5 / lam, 20.0 / lam, 200)
        tv = np.zeros(len(ts_d))
        for i, t in enumerate(ts_d):
            at = 0.5 * alpha_1k * t
            if at > 300.0:
                continue
            sf = (4.0 / (t**2)) if at < 1e-4 else (alpha_1k**2 / (np.sinh(at)**2))
            z = t / (t + 1j)
            w1 = np.sqrt(ys**2 + z)
            em2 = np.exp(-2.0 * lam * ys)
            Qs = (2.0 * ys**2 + z) * (1.0 - em2) + 2.0 * ys * w1 * (1.0 + em2)
            iy = (ys**y_pow) * (ys**2 + (beta_1k * t)**2) * (w1.imag**2) * em2 / (np.abs(Qs)**2)
            tv[i] = t * sf * np.trapezoid(ys * iy, np.log(ys))
        return pref * np.trapezoid(tv, np.log(ts_d))
    d100_y2, d200_y2 = dedkov_eq9(100.0, 2), dedkov_eq9(200.0, 2)
    d100_y3, d200_y3 = dedkov_eq9(100.0, 3), dedkov_eq9(200.0, 3)
    d100_vp = gamma_s_metal(100e-9, 1.0, WP_AU_DED, gam_1k, VF_AU, False)
    print(f"  Dedkov Eq.(9) Jacobian check (T=1K, nu_0=0): y^2 gives eta(100)/eta(200)={d100_y2/d200_y2:.2f} (~a^-1), whereas exact y^3 gives {d100_y3/d200_y3:.2f} (~a^-2) and 4*eta_y3(100nm)={4*d100_y3:.4e} == VP_local={d100_vp:.4e}")
    assert abs(4.0 * d100_y3 - d100_vp) / d100_vp < 5e-3
    assert 1.8 < d100_y2 / d200_y2 < 2.2 and 3.4 < d100_y3 / d200_y3 < 4.0

    print("\nDirect Comparison with Rekhviashvili (2025) Parameter Point (T=1K, nu=1e10 s^-1, ell=140 um, wp=1.4e16 s^-1):")
    wp_rk, nu_rk, vF_rk = 1.4e16, 1.0e10, 1.4e6
    ell_rk = vF_rk / nu_rk
    q_rk = vF_rk * wp_rk / (C0 * nu_rk)
    for d_nm in [10.0, 100.0]:
        d = d_nm * 1e-9
        gl = gamma_s_metal(d, 1.0, wp_rk, nu_rk, vF_rk, False)
        gn = gamma_s_metal(d, 1.0, wp_rk, nu_rk, vF_rk, True)
        g_asym = C_s_anom_par * (wp_rk**2 * KB * 1.0) / (C0**2 * vF_rk * d)
        pred_ratio = c_cross * (d / ell_rk)
        print(
            f"  d={d_nm:4.0f}nm | Local={gl:.4e} | KF_Nonlocal={gn:.4e} | Anom_T/d={g_asym:.4e} "
            f"| True NL/Loc={gn/gl:.4e} | 3.2944*d/ell={pred_ratio:.4e} | Rekh(1/q^4)={1/q_rk**4:.3e}"
        )
        if d_nm == 100.0:
            # Verify crossover formula agrees with full KF within 5% at d=100 nm (finite-T Planck cutoff gives minor shift)
            assert abs((gn / gl) / pred_ratio - 1.0) < 0.05
            # Verify true KF nonlocal is > 1e12x larger than Rekhviashvili's 1/q^4 estimate
            assert (gn / gl) / (1.0 / q_rk**4) > 1e12

    return C_s_par, C_s_perp, C_s_anom_par, au_table

# =============================================================================
# Section 4: Patch-Potential Friction, 2403.06051 Audit, Trapped-Charge NCF, Particles
# =============================================================================
def verify_section_4(au_table, plate_res):
    print("\n" + "=" * 78)
    print("SECTION 4: Patch Friction, 2403.06051 Audit, Trapped-Charge NCF & Particles")
    print("=" * 78)

    # 4A. Behunin et al. (2012) [arXiv:1108.1761] Au patch spectra
    V_rms = 80.8e-3
    l_min, l_max = 25e-9, 300e-9
    k_min, k_max = 2.0 * np.pi / l_max, 2.0 * np.pi / l_min
    l_pts, l_wts = np.polynomial.legendre.leggauss(64)
    l_grid = 0.5 * (l_max - l_min) * l_pts + 0.5 * (l_max + l_min)
    l_w = 0.5 * l_wts
    l2_mean = np.sum(l_w * l_grid**2)

    def C_QL(k):
        if k < 1e-10:
            return 0.25 * np.pi * l2_mean * (V_rms**2)
        j1 = special.j1(0.5 * k * l_grid)
        return 4.0 * np.pi * (V_rms**2) * np.sum(l_w * (j1**2)) / (k**2)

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
        C0_sc = 4.0 * np.pi * V_rms**2 / (k_max**2 - k_min**2)
        val_sc, _ = integrate.quad(lambda k: (k**4) * inv_sinh2(k * d), k_min, k_max, epsabs=1e-30, epsrel=1e-11)
        gp_sc = (EPS0**2 / (2.0 * np.pi * SIG_AU_300)) * C0_sc * val_sc

        val_ql, _ = integrate.quad(lambda k: (k**4) * C_QL(k) * inv_sinh2(k * d), 0.0, min(2e9, 40.0 / d), epsabs=1e-30, epsrel=1e-9, limit=200)
        gp_ql = (EPS0**2 / (2.0 * np.pi * SIG_AU_300)) * val_ql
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

    # 4B. Quantitative Audit of arXiv:2403.06051 (R=35 um Au sphere at d=154 nm, T=300 K)
    R_sph = 35e-6
    d_exp = 154e-9
    A_eff_static = (2.0 / 3.0) * np.pi * R_sph * d_exp
    A_eff_swave = 2.0 * np.pi * R_sph * d_exp
    g_au_154_nl = au_table[(154e-9, "300K (RRR=1)")][1]
    ws_n = np.geomspace(1e3, 1.5e15, 280)
    xs_n, wxs_n = make_gl_x_grid(x_max=18.0, n_lo=36, n_hi=44)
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
        vs_perp[i] = w * tpref * np.sum(wxs_n * (kap**3 / d_exp) * Ms_perp) / (2.0 * np.pi)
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

    # Finite-velocity Doppler saturation check for Meta5kHz
    wT_5k = 2.0 * np.pi * 5000.0
    ws_5k = np.sqrt(wT_5k**2 + (10.0 / 11.0) * 5.0e9)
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
    sio2_1a, sio2_1b = plate_res[("SiO2", 300.0)][3], plate_res[("SiO2", 300.0)][4]
    sic_1a, sic_1b = plate_res[("SiC", 300.0)][3], plate_res[("SiC", 300.0)][4]
    print("\nArabmoheghi et al. (2025) [2509.10237] Trapped-Charge NCF & Ultracoherent Floor (T=300K):")
    print(f"  Thermal damping floor (S_F=3 aN^2/Hz): Gamma_th = {Gamma_th:.3e} kg/s")
    print(f"  Uncorrelated trapped charges (1.2-8.3e9 e/cm^2, d=100nm, f=500kHz, tan_d=1e-4): {Gamma_q_lo:.3e} to {Gamma_q_hi:.3e} kg s^-1 m^-2")
    print(f"  Trapped-Charge / SiO2-Planar(1A) = {Gamma_q_lo / sio2_1a:.0f}x to {Gamma_q_hi / sio2_1a:.0f}x")
    print(f"  Trapped-Charge / SiO2-3D(1B)     = {Gamma_q_lo / sio2_1b:.0f}x to {Gamma_q_hi / sio2_1b:.0f}x (rules out arbitrary 3D SiO2 structuring!)")
    print(f"  Trapped-Charge / SiC-Planar(1A)  = {Gamma_q_lo / sic_1a:.1f}x to {Gamma_q_hi / sic_1a:.0f}x")
    print(f"  Trapped-Charge / SiC-3D(1B)      = {Gamma_q_lo / sic_1b:.2f}x to {Gamma_q_hi / sic_1b:.2f}x (3D SiC lateral structuring NOT ruled out by Thm 1B)")
    print(f"  Min clean-Au plate area for SNR=1 at Gamma_th: A_min(100nm)={A_min_Au_100:.2e} m^2 (L={np.sqrt(A_min_Au_100)*1e6:.1f} um), A_min(50nm)={A_min_Au_50:.2e} m^2 (L={np.sqrt(A_min_Au_50)*1e6:.1f} um)")
    assert Gamma_q_lo > 180.0 * sio2_1b

    # 4D. Particle-surface numbers (87Rb atom; SiO2/SiC/BST/Au NPs: layered-sub dipolar & 3D-sub all-multipole bounds)
    alpha0_Rb = 4.73e-29 * (4.0 * np.pi * EPS0)
    def rb_muT(z_a, T, sigma):
        return (3.0 / (256.0 * np.pi)) * (alpha0_Rb**2) * ((KB * T)**2) / (HBAR * (sigma**2) * (z_a**8))

    print("\nParticle-Surface Thermal Friction (z_a = 100 nm, R = 10 nm, T = 300 K):")
    rb_au_100 = rb_muT(100e-9, 300.0, SIG_AU_300)
    rb_si_100 = rb_muT(100e-9, 300.0, 1.0)
    print(f"  87Rb atom (spin-momentum locked -mu_T^r/mu_T^t = 1/2): above Au = {rb_au_100:.3e} kg/s | above Si(1 S/m) = {rb_si_100:.3e} kg/s")

    R_np, z_a = 10e-9, 100e-9
    V_np = (4.0 / 3.0) * np.pi * (R_np**3)
    sph_3d_fac = (z_a**6) / ((z_a**2 - R_np**2)**3)  # exact all-multipole bounding-sphere factor = 1.030610
    w_ir = np.unique(np.concatenate([np.geomspace(1e9, 5e13, 100), np.linspace(5e13, 2.8e14, 1500), np.geomspace(2.8e14, 2e15, 80)]))
    w_bst = np.unique(np.concatenate([np.geomspace(1e5, 4e9, 100), np.linspace(4e9, 1.6e10, 1500), np.geomspace(1.6e10, 1e13, 80)]))
    for name, fn, wg in [("SiO2/SiO2", eps_SiO2, w_ir), ("SiC/SiC", eps_SiC, w_ir), ("BST/BST", eps_BST, w_bst)]:
        vs, vb_dip = np.zeros(len(wg)), np.zeros(len(wg))
        for i, w in enumerate(wg):
            xth = HBAR * w / (2.0 * KB * 300.0)
            if xth > 300.0:
                continue
            tpref = (KB * 300.0 / (2.0 * np.pi * w**2)) if xth < 1e-5 else (HBAR**2 / (8.0 * np.pi * KB * 300.0 * np.sinh(xth)**2))
            eps = fn(w); chi = eps - 1.0
            a_sph = 3.0 * EPS0 * V_np * chi / (chi + 3.0)
            Rp = chi / (chi + 2.0)
            dm, _, _, b = d_min_chi(chi)
            vs[i] = w * tpref * (3.0 / (4.0 * np.pi * EPS0 * (z_a**5))) * a_sph.imag * Rp.imag
            vb_dip[i] = w * tpref * (3.0 * V_np / (8.0 * np.pi * (z_a**5))) * ((b / dm)**2)
        gs = np.trapezoid(vs, np.log(wg))
        gb_dip = np.trapezoid(vb_dip, np.log(wg))
        gb_3d = gb_dip * sph_3d_fac
        assert gs < gb_dip < gb_3d
        print(f"  {name:10s} NP(R=10nm): Sphere={gs:.3e} kg/s | Dipolar(layered-sub)={gb_dip:.3e} ({gb_dip/gs:.1f}x) | 3D-AllMultipole(any-sub)={gb_3d:.3e} kg/s")

    # Au NP electric vs magnetic eddy-current drag
    w_au = np.geomspace(1e5, 1.5e15, 240)
    xs_np, wxs_np = make_gl_x_grid(x_max=18.0, n_lo=36, n_hi=44)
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
        kap = xs_np / z_a; q2 = kap**2 + k0**2; kz = 1j * kap
        kzm = np.sqrt(eps * k0**2 - q2 + 0j); kzm = np.where(kzm.imag < 0, -kzm, kzm)
        Rp = (eps * kz - kzm) / (eps * kz + kzm)
        Rs = (kz - kzm) / (kz + kzm)
        ve[i] = w * tpref * (1.0 / np.pi) * np.sum(wxs_np * (q2 * kap**2 / z_a) * (a_e.imag / EPS0) * Rp.imag * np.exp(-2.0 * xs_np))
        vm[i] = w * tpref * (1.0 / np.pi) * np.sum(wxs_np * (q2 * kap**2 / z_a) * a_m.imag * Rs.imag * np.exp(-2.0 * xs_np))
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
