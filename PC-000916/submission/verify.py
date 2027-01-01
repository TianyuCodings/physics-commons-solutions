#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-000916 (revised):
"Nature and universality class of the yielding transition in amorphous solids"

Verifies all analytical results and 2D spatial elastoplastic simulations:
  Part 1 (Theorem 1): Exact zero-mode obstruction to off-diagonal nonnegativity
                      and Middleton no-passing, 2D & 3D Eshelby real-space
                      Calderon-Zygmund kernels (Omega_2D, Omega_3D), exact ln(L)
                      negative-weight divergence constants (C_2D = 2/pi,
                      C_3D = 0.683051974596), square-BZ |G_2D(0)| = pi/2 - 1,
                      and explicit L=8 Middleton no-passing & non-Abelianity
                      counterexample.
  Part 2 (Theorem 2): Conditional (d_eff, alpha_k)-independent STS elastic
                      depinning consistency invariants I_STS = (2-tau)d_f - 1/nu
                      and I_dyn = beta/(nu*z), with propagated uncertainties
                      across published depinning classes (including direct
                      simulation nu checks) and published 2D/3D yielding EPM
                      datasets.
  Part 3 (Lemma 1 & Theorems 3-4):
                      Exact fractional eigenvalue identity J_mu(a) verified to
                      < 1e-10; conservative graded-mesh PDE solutions of the
                      generalized nonlocal Levy-Hebraud-Lequeux (LHL) master
                      equation across all 4 mu regimes (0.6, 1.0, 1.3, 1.5, 2.0)
                      and progressive yielding exponents eta in [0, 2.0]
                      (explicitly extending beyond Jagla arXiv:1709.09604 Eq. 32
                      which covers 1<mu<2, eta<1):
                        - exact critical drift overshoot v_c > xbar_0 (eta-invariance),
                        - beta(mu, eta) = max(1, min(mu, 2)) + eta for eta up to 2.0,
                        - lifting of the mu=1 logarithmic correction for all eta > 0,
                        - anomalous D_-(gdot) crossover at eta_c(mu) = 1 + theta - mu
                          including the exact log crossover at eta = eta_c(mu),
                        - refutation of Lin & Wyart (PRE 2018, Sec. VII),
                        - universal boundary-layer collapse (mu=1.5, eta=0.5) and
                          stretched-exponential boundary layer (mu=0.6),
                        - finite-gdot LHL local-slope diagnostics matching the 2D
                          strain-rate window,
                        - Theorem 4 threshold-disorder universality boundary k_c(mu).
  Part 4 (2D Spatial Eshelby Lin-EPM):
                      Multi-seed exact continuous-time event-driven 2D periodic
                      Eshelby Lin-EPM simulations (zero time-step discretization
                      error, zero-mode balanced):
                        - 4A: AQS scaling across L in {16, 32, 64, 128} measuring
                          BOTH extremal vartheta (from <x_min>) AND direct bulk
                          pseudogap theta_{P(x)} (from P(x) above the finite-size
                          plateau), plus d_f and direct I_STS = d_f - alpha_trig < 0.
                        - 4B: Multi-seed exact continuous-time finite-gdot flow
                          curves at L=64 (6 gdots x 4 seeds) and L=128 check
                          (3 gdots x 2 seeds) across eta in {0.0, 0.5, 1.0},
                          reporting weighted 3-parameter fits beta_3p(eta) with
                          chi^2/dof, fixed-Sigma_c fits beta_AQS(eta) with bootstrap
                          errors, local log-slopes of D_-(gdot), and consistent
                          comparison with Theorem 3 using BOTH the measured bulk
                          theta_{P(x)} and measured extremal vartheta.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import multiprocessing as mp
import numpy as np
from scipy import linalg, integrate, special
from scipy.linalg.blas import daxpy
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
from scipy.optimize import brentq, curve_fit


# ==============================================================================
# PART 1: THEOREM 1 — ZERO-MODE & CALDERON-ZYGMUND OBSTRUCTION
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("PART 1: THEOREM 1 — ESHELBY NON-MONOTONICITY & MIDDLETON OBSTRUCTION")
    print("=" * 78)

    # 1A. 2D Periodic Eshelby: exact |G(0)| = pi/2 - 1 and C_2D = 2/pi
    g0_2d_exact = np.pi / 2.0 - 1.0
    c_2d_exact = 2.0 / np.pi
    Ls_2d = [16, 32, 64, 128, 256, 512]
    gm_2d = []
    print(f"\n[1A] 2D Periodic Eshelby (exact |G(0)|={g0_2d_exact:.8f}, C_2D=2/pi={c_2d_exact:.8f}):")
    for L in Ls_2d:
        k = 2.0 * np.pi * np.fft.fftfreq(L)
        qx, qy = np.meshgrid(k, k, indexing="ij")
        q2 = qx**2 + qy**2
        with np.errstate(divide="ignore", invalid="ignore"):
            Gq = -4.0 * (qx**2) * (qy**2) / (q2**2)
        Gq[0, 0] = 0.0
        G = np.fft.ifft2(Gq).real
        g0 = -G[0, 0]
        G_off = G.copy()
        G_off[0, 0] = 0.0
        gp = float(np.sum(G_off[G_off > 0.0]))
        gm = float(-np.sum(G_off[G_off < 0.0]))
        max_row = float(np.max(np.abs(np.sum(G, axis=0))))
        max_col = float(np.max(np.abs(np.sum(G, axis=1))))
        assert max_row < 1e-13 and max_col < 1e-13, "2D zero modes violated"
        assert abs((gp - gm) - g0) < 1e-12, "2D stress conservation violated"
        gm_2d.append(gm)
        print(f"  L={L:4d}: |G(0)|={g0:.6f}, G_+={gp:.6f}, G_-={gm:.6f}, G_-/|G(0)|={gm/g0:.4f}, max|rowsum|={max_row:.1e}")

    slope_2d = float(np.polyfit(np.log(Ls_2d[2:]), gm_2d[2:], 1)[0])
    rel_err_2d = abs(slope_2d - c_2d_exact) / c_2d_exact
    print(f"  Fitted dG_-/d(ln L) [L>=64] = {slope_2d:.6f} vs 2/pi = {c_2d_exact:.6f} (rel err = {rel_err_2d:.2e})")
    assert abs(g0 - g0_2d_exact) < 1e-4, "2D |G(0)| mismatch"
    assert rel_err_2d < 1e-3, f"2D C_2D slope error too large: {rel_err_2d}"

    # 1B. 3D Periodic Eshelby: exact Omega_3D(n) = (3/4pi)(1 - nz^2 - 10 nx^2 ny^2)
    def I_phi_3d(s):
        """Exact azimuthal integral int_0^{2pi} |1 - (5/2) s sin^2(2phi)| dphi."""
        if s <= 0.4:
            return 2.0 * np.pi * (1.0 - 1.25 * s)
        u_star = np.arcsin(np.sqrt(0.4 / s))
        return 2.0 * (4.0 - 5.0 * s) * (u_star - np.pi / 4.0) + 2.0 * np.sqrt(10.0 * s - 4.0)

    c_3d_exact, c_3d_err = integrate.quad(
        lambda mu: (3.0 / (4.0 * np.pi)) * (1.0 - mu**2) * I_phi_3d(1.0 - mu**2),
        0.0, 1.0, points=[np.sqrt(0.6)], epsabs=1e-14, epsrel=1e-14
    )
    int_om3, _ = integrate.quad(
        lambda mu: (3.0 / (2.0 * np.pi)) * (1.0 - mu**2) * 2.0 * np.pi * (1.0 - 1.25 * (1.0 - mu**2)),
        0.0, 1.0, epsabs=1e-14
    )
    assert abs(int_om3) < 1e-14, f"3D angular integral not zero: {int_om3}"
    print(f"\n[1B] 3D Periodic Eshelby (exact C_3D = {c_3d_exact:.12f}, quad err = {c_3d_err:.1e}, int Omega_3D = {int_om3:.1e}):")

    Ls_3d = [8, 16, 32, 64]
    gm_3d = []
    for L in Ls_3d:
        k = 2.0 * np.pi * np.fft.fftfreq(L)
        qx, qy, qz = np.meshgrid(k, k, k, indexing="ij")
        q2 = qx**2 + qy**2 + qz**2
        with np.errstate(divide="ignore", invalid="ignore"):
            Gq = -(4.0 * (qx**2) * (qy**2) + (qz**2) * q2) / (q2**2)
        Gq[0, 0, 0] = 0.0
        G = np.fft.ifftn(Gq).real
        g0 = -G[0, 0, 0]
        G_off = G.copy()
        G_off[0, 0, 0] = 0.0
        gp = float(np.sum(G_off[G_off > 0.0]))
        gm = float(-np.sum(G_off[G_off < 0.0]))
        max_px = float(np.max(np.abs(np.sum(G, axis=(1, 2)))))
        max_py = float(np.max(np.abs(np.sum(G, axis=(0, 2)))))
        assert max_px < 1e-12 and max_py < 1e-12, "3D plane zero modes violated"
        assert abs((gp - gm) - g0) < 1e-11, "3D stress conservation violated"
        gm_3d.append(gm)
        print(f"  L={L:3d}: |G(0)|={g0:.6f}, G_+={gp:.6f}, G_-={gm:.6f}, G_-/|G(0)|={gm/g0:.4f}, max|planesum|={max(max_px, max_py):.1e}")

    slope_3d = float(np.polyfit(np.log(Ls_3d[1:]), gm_3d[1:], 1)[0])
    rel_err_3d = abs(slope_3d - c_3d_exact) / c_3d_exact
    print(f"  Fitted dG_-/d(ln L) [L=16..64] = {slope_3d:.6f} vs exact C_3D = {c_3d_exact:.6f} (rel err = {rel_err_3d:.2e})")
    assert rel_err_3d < 0.02, f"3D C_3D slope mismatch: {rel_err_3d}"

    # Point-by-point check of Omega_3D on L=96 UV-regularized 3D FFT (exp(-0.5*q^2))
    L_uv = 96
    k = 2.0 * np.pi * np.fft.fftfreq(L_uv)
    qx, qy, qz = np.meshgrid(k, k, k, indexing="ij")
    q2 = qx**2 + qy**2 + qz**2
    with np.errstate(divide="ignore", invalid="ignore"):
        Gq_uv = (-(4.0 * qx**2 * qy**2 + qz**2 * q2) / (q2**2)) * np.exp(-0.5 * q2)
    Gq_uv[0, 0, 0] = 0.0
    G_uv = np.fft.ifftn(Gq_uv).real
    print("  Point-by-point UV-regularized 3D FFT vs exact Omega_3D(n) [L=96]:")
    for rx, ry, rz in [(10, 0, 0), (0, 0, 12), (8, 8, 0), (8, 0, 8), (6, 6, 6), (10, 5, 0)]:
        r = np.sqrt(rx**2 + ry**2 + rz**2)
        nx, ny, nz = rx / r, ry / r, rz / r
        num = (r**3) * G_uv[rx, ry, rz]
        ana = (3.0 / (4.0 * np.pi)) * (1.0 - nz**2 - 10.0 * nx**2 * ny**2)
        assert abs(num - ana) < 0.025, f"3D Omega mismatch at {(rx,ry,rz)}: {num} vs {ana}"
        print(f"    r=({rx:2d},{ry:2d},{rz:2d}): r^3*G_UV={num:+.5f}, Omega_3D={ana:+.5f}, diff={num-ana:+.5f}")

    # 1C. Structural comparison with SR-Picard (G_-/|G(0)| = 1) & explicit L=8 Middleton counterexample
    k8 = 2.0 * np.pi * np.fft.fftfreq(8)
    qx8, qy8 = np.meshgrid(k8, k8, indexing="ij")
    q28 = qx8**2 + qy8**2
    with np.errstate(divide="ignore", invalid="ignore"):
        Gq8 = -4.0 * qx8**2 * qy8**2 / (q28**2)
    Gq8[0, 0] = 0.0
    G8 = np.fft.ifft2(Gq8).real
    g8_11 = float(G8[1, 1])
    sA_init, sB_init = 1.05, 1.05
    sB_after_A = sB_init + g8_11 * sA_init
    sA_after_B = sA_init + g8_11 * sB_init
    assert g8_11 < -0.08, "L=8 negative diagonal entry failed"
    assert sB_after_A < 1.0 and sA_after_B < 1.0, "Non-Abelian arrest failed"
    print(f"\n[1C] Explicit L=8 2D Eshelby Counterexample to Middleton No-Passing & Abelianity:")
    print(f"  G8(0,0)={G8[0,0]:+.6f}, G8(1,0)={G8[1,0]:+.6f} (>0), G8(1,1)={g8_11:+.6f} (<0)")
    print(f"  Order-crossing rate d(e^(2)-e^(1))/dt|_(1,1) = {g8_11:+.6f} < 0")
    print(f"  Non-Abelian arrest (sA=sB=1.05): A first => sB={sB_after_A:.4f} < 1; B first => sA={sA_after_B:.4f} < 1")
    print(f"  SR-Picard (G00=-1, NN=+0.5, NNN=-0.25): G_-/|G(0)| = 1.0000 = O(1) vs 2D Eshelby L=512: {gm_2d[-1]/g0_2d_exact:.3f}")


# ==============================================================================
# PART 2: THEOREM 2 — CONDITIONAL (d_eff, alpha_k)-INDEPENDENT DEPINNING TEST
# ==============================================================================
def verify_theorem_2():
    print("\n" + "=" * 78)
    print("PART 2: THEOREM 2 — CONDITIONAL STS DEPINNING CONSISTENCY INVARIANTS")
    print("=" * 78)
    print("  Conditional on standard STS monotonic elastic depinning relations")
    print("  (nu^-1 = alpha_k - zeta, d_f = d_eff + zeta with zeta >= 0,")
    print("   tau = 2 - alpha_k/d_f, beta = nu(z - zeta) with z > 0):")
    print("    I_STS = (2 - tau)*d_f - 1/nu = zeta >= 0  (static; holds even for smooth MF)")
    print("    I_dyn = beta / (nu * z) = 1 - zeta/z <= 1")

    # All numbers verified directly from opened arXiv .tex sources:
    # - Wiese Rep. Prog. Phys. 85, 086502 (2022), arXiv:2102.01215, Tables dyn-data & tab:LR-d=1, line 5462
    # - Lin et al. PNAS 111, 14382 (2014), arXiv:1403.6735 (Table 1 & text)
    # - Ferrero & Jagla Soft Matter 15, 9041 (2019), arXiv:1905.05610 (Table 2)
    # - Korchinski et al. PRX 11, 021016 (2021), arXiv:2101.10688 (Table I, nu = 1/phi = 1/0.88)
    # Format: (name, cls, tau, stau, df, sdf, nu, snu, beta, sbeta, z, sz)
    datasets = [
        # Monotonic elastic depinning classes (Wiese 2022, arXiv:2102.01215)
        ("1D SR Depinning conj. (Wiese 2022)",    "Dep", 2.0 - 2.0/2.25,  0.0,   2.250, 0.0,   4.0/3.0,   0.0,   5.0/21.0, 0.0,   10.0/7.0, 0.0),
        ("1D SR Depinning sim (Wiese 2022)",     "Dep", 2.0 - 2.0/2.25,  0.002, 2.250, 0.005, 1.333,     0.007, 0.245,    0.006, 1.433,    0.007),
        ("2D SR Depinning STS (Wiese 2022)",     "Dep", 2.0 - 2.0/2.753, 0.001, 2.753, 0.002, 1.0/1.247, 0.002/1.247**2, 0.640, 0.020, 1.560, 0.060),
        ("2D SR Depinning sim nu (Wiese 2022)",  "Dep", 2.0 - 2.0/2.753, 0.001, 2.753, 0.002, 0.770,     0.040, 0.640,    0.020, 1.560,    0.060),
        ("3D SR Depinning STS (Wiese 2022)",     "Dep", 2.0 - 2.0/3.355, 0.002, 3.355, 0.010, 1.0/1.645, 0.010/1.645**2, 0.840, 0.020, 1.750, 0.150),
        ("4D+ SR Depinning MF (Wiese 2022)",     "Dep", 1.500,           0.0,   4.000, 0.0,   0.500,     0.0,   1.000,    0.0,   2.000,    0.0),
        ("1D LR Depinning a_k=1 (Wiese 2022)",   "Dep", 2.0 - 1.0/1.388, 0.001, 1.388, 0.002, 1.634,     0.005, 0.625,    0.005, 0.770,    0.005),
        ("2D+ LR Depinning MF (Wiese 2022)",     "Dep", 1.500,           0.0,   2.000, 0.0,   1.000,     0.0,   1.000,    0.0,   1.000,    0.0),
        # Single-study 2D & 3D Yielding EPMs
        ("2D Yielding (Lin et al. 2014)",        "Yld", 1.360, 0.030, 1.100, 0.040, 1.160, 0.040, 1.520, 0.050, 0.570, 0.030),
        ("2D Yielding (Korchinski 2021)",        "Yld", 1.370, 0.050, 0.950, 0.100, 1.0/0.88, 0.03/0.88**2, np.nan, np.nan, np.nan, np.nan),
        ("3D Yielding (Lin et al. 2014)",        "Yld", 1.450, 0.050, 1.500, 0.050, 0.720, 0.040, 1.380, 0.030, 0.650, 0.050),
        # Cross-dataset 2D Yielding (FJ19 exponents + K21 nu = 1/0.88)
        ("2D Yielding unif (FJ19 + K21 nu)",     "Yld", 1.330, 0.030, 1.080, 0.050, 1.0/0.88, 0.03/0.88**2, 1.500, 0.100, 1.08*0.54, 1.08*0.54*np.sqrt((0.05/1.08)**2+(0.02/0.54)**2)),
        ("2D Yielding prog (FJ19 + K21 nu)",     "Yld", 1.330, 0.030, 1.080, 0.050, 1.0/0.88, 0.03/0.88**2, 2.000, 0.100, 1.08*0.43, 1.08*0.43*np.sqrt((0.05/1.08)**2+(0.04/0.43)**2)),
    ]

    print(f"\n  {'System':36s} | {'I_STS (+-err)':>16s} | {'z(STS<0)':>8s} | {'I_dyn (+-err)':>15s} | {'z(dyn>1)':>8s}")
    print("  " + "-" * 94)
    for name, cls, tau, stau, df, sdf, nu, snu, beta, sbeta, z, sz in datasets:
        I_sts = (2.0 - tau) * df - 1.0 / nu
        s_sts = np.sqrt((df * stau)**2 + ((2.0 - tau) * sdf)**2 + (snu / nu**2)**2)
        if not np.isnan(beta):
            I_dyn = beta / (nu * z)
            s_dyn = I_dyn * np.sqrt((sbeta / beta)**2 + (snu / nu)**2 + (sz / z)**2)
        else:
            I_dyn, s_dyn = np.nan, np.nan

        if cls == "Dep":
            assert I_sts >= -1e-3, f"Depinning violated I_STS >= 0: {name}"
            assert I_dyn <= 1.005, f"Depinning violated I_dyn <= 1: {name}"
            z_sts_str = "  [ok]"
            z_dyn_str = "  [ok]"
        else:
            assert I_sts < -0.10, f"Yielding did not give I_STS < 0: {name}"
            z_sts = I_sts / s_sts if s_sts > 0 else np.nan
            z_sts_str = f"{z_sts:+7.1f}s"
            assert z_sts < -2.5, f"Weak static separation for {name}: {z_sts}"
            if not np.isnan(I_dyn):
                assert I_dyn > 2.0, f"Yielding did not give I_dyn > 1: {name}"
                z_dyn = (I_dyn - 1.0) / s_dyn
                z_dyn_str = f"{z_dyn:+7.1f}s"
                assert z_dyn > 5.0, f"Weak dynamic separation for {name}: {z_dyn}"
            else:
                z_dyn_str = "     ---"

        dyn_s = f"{I_dyn:6.3f}+-{s_dyn:5.3f}" if not np.isnan(I_dyn) else "      ---      "
        print(f"  {name:36s} | {I_sts:+7.4f}+-{s_sts:6.4f} | {z_sts_str:>8s} | {dyn_s:>15s} | {z_dyn_str:>8s}")


# ==============================================================================
# PART 3: LEMMA 1 & THEOREMS 3–4 — NONLOCAL LEVY-HEBRAUD-LEQUEUX THEORY
# ==============================================================================
def J_mu_closed(mu, a):
    if abs(mu - 1.0) < 1e-12:
        return -np.pi * a / np.tan(np.pi * a)
    return -(special.gamma(a + 1.0) * special.gamma(mu - a)) / (
        special.gamma(mu + 1.0) * np.sin(0.5 * np.pi * mu)
    ) * np.sin(np.pi * (0.5 * mu - a))


def J_mu_quad(mu, a):
    """Direct numerical evaluation of P.V. int_0^inf (s^a - 1)/|s-1|^{mu+1} ds - 1/mu."""
    eps = 1e-3
    val0 = 0.0
    for m in range(1, 7):
        c2m = 1.0
        for k in range(2 * m):
            c2m *= (a - k) / (k + 1.0)
        val0 += 2.0 * c2m * (eps ** (2 * m - mu)) / (2 * m - mu)

    def sym_mid(t):
        return ((1.0 + t)**a + (1.0 - t)**a - 2.0) / (t**(mu + 1.0))

    def sym_end(u):
        t = 1.0 - u**4
        return 4.0 * (u**3) * ((1.0 + t)**a + (u**(4.0 * a)) - 2.0) / (t**(mu + 1.0))

    def tail_integrand(s):
        return (s**a - 1.0) / ((s - 1.0)**(mu + 1.0))

    val1a, _ = integrate.quad(sym_mid, eps, 0.5, epsabs=1e-13, epsrel=1e-13, limit=200)
    val1b, _ = integrate.quad(sym_end, 0.0, 0.5**0.25, epsabs=1e-13, epsrel=1e-13, limit=200)
    val2, _ = integrate.quad(tail_integrand, 2.0, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
    return val0 + val1a + val1b + val2 - 1.0 / mu


def build_graded_grid(x_min=-2.5, x_max=3.0, n_neg=130, n_pos=170, eps_min=1e-11):
    s_neg = np.geomspace(eps_min, abs(x_min), n_neg)
    x_neg = -s_neg[::-1]
    n_pos1 = int(n_pos * 0.78)
    n_pos2 = n_pos - n_pos1
    s_pos1 = np.geomspace(eps_min, 1.0, n_pos1)
    s_pos2 = np.linspace(1.0, x_max, n_pos2 + 1)[1:]
    return np.concatenate([x_neg, [0.0], s_pos1, s_pos2])


def build_nonlocal_stiffness(x, mu, A=0.10, xi_m=1.5):
    """Exact symmetric conservative Galerkin P1 discretization of the Levy jump operator."""
    N = len(x)
    h = np.diff(x)
    m = np.zeros(N)
    m[:-1] += 0.5 * h
    m[1:] += 0.5 * h

    gp = np.array([0.5 - np.sqrt(3.0 / 5.0) / 2.0, 0.5, 0.5 + np.sqrt(3.0 / 5.0) / 2.0])
    gw = np.array([5.0 / 18.0, 8.0 / 18.0, 5.0 / 18.0])
    n_el = N - 1
    xq = x[:-1, None] + h[:, None] * gp[None, :]
    wq = h[:, None] * gw[None, :]
    phi_L = 1.0 - gp
    phi_R = gp

    L = np.zeros((N, N))
    for e in range(n_el):
        he = h[e]
        if he <= xi_m:
            I_ee = 2.0 * (he ** (1.0 - mu)) / ((2.0 - mu) * (3.0 - mu))
        else:
            I_ee = (2.0 / he**2) * (he * xi_m**(2.0 - mu) / (2.0 - mu) - xi_m**(3.0 - mu) / (3.0 - mu))
        val = 0.5 * A * I_ee
        L[e, e + 1] += val
        L[e + 1, e] += val

    q_pts, q_wts = np.polynomial.legendre.leggauss(14)
    s_1d = 0.5 * (q_pts + 1.0)
    w_1d = 0.5 * q_wts
    u_1d = s_1d**4
    du_1d = 4.0 * (s_1d**3) * w_1d
    U, V = np.meshgrid(u_1d, u_1d, indexing="ij")
    WUV = np.outer(du_1d, du_1d)

    for e1 in range(n_el - 1):
        e2 = e1 + 1
        h1, h2 = h[e1], h[e2]
        dist = h1 * U + h2 * V
        mask = dist <= xi_m
        kern = np.where(mask, A * (np.where(mask, dist, 1.0) ** (-mu - 1.0)), 0.0) * h1 * h2 * WUV
        d_L1, d_M, d_R2 = -U, U - V, V
        v_L1_M = -np.sum(d_L1 * d_M * kern)
        v_M_R2 = -np.sum(d_M * d_R2 * kern)
        v_L1_R2 = -np.sum(d_L1 * d_R2 * kern)
        L[e1, e2] += v_L1_M; L[e2, e1] += v_L1_M
        L[e2, e2 + 1] += v_M_R2; L[e2 + 1, e2] += v_M_R2
        L[e1, e2 + 1] += v_L1_R2; L[e2 + 1, e1] += v_L1_R2

    X_flat = xq.reshape(-1)
    W_flat = wq.reshape(-1)
    el_idx = np.repeat(np.arange(n_el), 3)
    dist_mat = np.abs(X_flat[:, None] - X_flat[None, :])
    valid = (np.abs(el_idx[:, None] - el_idx[None, :]) >= 2) & (dist_mat <= xi_m)
    K_q = np.where(valid, A * (np.where(valid, dist_mat, 1.0) ** (-mu - 1.0)), 0.0)
    K_q *= W_flat[:, None] * W_flat[None, :]

    P_basis = np.zeros((N, 3 * n_el))
    for e in range(n_el):
        P_basis[e, 3 * e : 3 * e + 3] = phi_L
        P_basis[e + 1, 3 * e : 3 * e + 3] = phi_R
    L_far = P_basis @ K_q @ P_basis.T
    np.fill_diagonal(L_far, 0.0)
    L += L_far
    np.fill_diagonal(L, 0.0)
    np.fill_diagonal(L, -np.sum(L, axis=1))
    return L, m


def build_drift_matrix(x):
    N = len(x)
    D = np.zeros((N, N))
    for i in range(N - 1):
        D[i, i + 1] = 1.0
        D[i, i] = -1.0
    D[N - 1, N - 1] = -1.0
    return D


def build_sink_vector(x, eta):
    N = len(x)
    s = np.zeros(N)
    q_pts, q_wts = np.polynomial.legendre.leggauss(8)
    gp = 0.5 * (q_pts + 1.0)
    gw = 0.5 * q_wts
    for e in range(N - 1):
        if x[e + 1] <= 0.0:
            he = x[e + 1] - x[e]
            xq = x[e] + he * gp
            val = (np.abs(xq) ** eta) * (he * gw)
            s[e] += np.sum(val * (1.0 - gp))
            s[e + 1] += np.sum(val * gp)
    return s


def solve_lhl_critical(x, L, D, m, idx0, rho_vec, tol=1e-13):
    pos = np.arange(idx0 + 1, len(x))
    L_pp = L[np.ix_(pos, pos)]
    D_pp = D[np.ix_(pos, pos)]
    m_p = m[pos]
    r_p = rho_vec[pos]

    def norm_err(v):
        P_p = linalg.solve(v * D_pp + L_pp, -r_p)
        return float(np.dot(m_p, P_p) - 1.0), P_p

    v_lo, v_hi = 0.05, 5.0
    while norm_err(v_lo)[0] < 0.0:
        v_lo *= 0.5
    while norm_err(v_hi)[0] > 0.0:
        v_hi *= 2.0
    for _ in range(90):
        v_mid = 0.5 * (v_lo + v_hi)
        e_mid, P_p = norm_err(v_mid)
        if abs(e_mid) < tol:
            break
        if e_mid > 0.0:
            v_lo = v_mid
        else:
            v_hi = v_mid
    P_c = np.zeros(len(x))
    P_c[pos] = P_p
    sigma_c = float(1.0 - np.dot(m, x * P_c))
    return v_mid, sigma_c, P_c


def solve_lhl_gdot(x, L, D, m, s_sink, rho_vec, gdot, v_init, tol=1e-13):
    S_mat = np.diag(s_sink)

    def eval_v(v):
        P = linalg.solve(gdot * (v * D + L) - S_mat, -gdot * rho_vec)
        return float(np.dot(m, P) - 1.0), P

    v_lo, v_hi = max(0.005, v_init * 0.8), v_init * 1.5
    while eval_v(v_lo)[0] < 0.0:
        v_lo *= 0.5
    while eval_v(v_hi)[0] > 0.0:
        v_hi *= 1.5
    for _ in range(90):
        v_mid = 0.5 * (v_lo + v_hi)
        e_mid, P = eval_v(v_mid)
        if abs(e_mid) < tol:
            break
        if e_mid > 0.0:
            v_lo = v_mid
        else:
            v_hi = v_mid
    sigma = float(1.0 - np.dot(m, x * P))
    return v_mid, sigma, P


def make_rho_mixed(x, idx0, idx1, k, w_tail=0.25):
    r = np.zeros(len(x))
    q_pts, q_wts = np.polynomial.legendre.leggauss(14)
    s = 0.5 * (q_pts + 1.0)
    w = 0.5 * q_wts
    for e in range(idx0 + 1, idx1):
        h = x[e + 1] - x[e]
        xq = x[e] + h * s
        wq = h * w
        pdf = k * (xq ** (k - 1.0))
        r[e] += np.sum(pdf * (1.0 - s) * wq)
        r[e + 1] += np.sum(pdf * s * wq)
    r[: idx0 + 1] = 0.0
    r /= np.sum(r)
    r *= w_tail
    r[idx1] += 1.0 - w_tail
    return r


def verify_gaussian_hl():
    """Verify mu=2 (Gaussian HL) for eta in {0.0, 0.25, 0.5, 1.0, 1.5, 2.0}."""
    u_neg = np.linspace(0.0, 1.0, 401)[1:]
    x_neg = -1.5 * (u_neg**4)[::-1]
    u_pos = np.linspace(0.0, 1.0, 501)
    x_pos = 3.5 * (u_pos**3)
    x = np.unique(np.concatenate([x_neg, x_pos, [1.0]]))
    n = len(x)
    idx0 = int(np.argmin(np.abs(x)))
    idx1 = int(np.argmin(np.abs(x - 1.0)))
    edges = np.empty(n + 1)
    edges[1:-1] = 0.5 * (x[:-1] + x[1:])
    edges[0] = x[0] - 0.5 * (x[1] - x[0])
    edges[-1] = x[-1] + 0.5 * (x[-1] - x[-2])
    dx = np.diff(edges)
    dx_r = np.diff(x)
    neg_mask = x < 0.0
    D_coeff = 0.20

    pos = np.arange(idx0 + 1, n)
    m = len(pos)

    def solve_crit(v):
        c_d = D_coeff / dx_r[idx0:]
        a_u = v + c_d[1:]
        a_l = c_d[1:].copy()
        a_d = np.zeros(m)
        a_d[:-1] -= c_d[1:]
        a_d[1:] -= v + c_d[1:]
        a_d[0] -= v + c_d[0]
        rhs_c = np.zeros(m)
        rhs_c[idx1 - (idx0 + 1)] = -1.0
        Pc = np.zeros(n)
        Pc[pos] = spsolve(diags([a_l, a_d, a_u], [-1, 0, 1], format="csc"), rhs_c)
        return Pc

    vc = brentq(lambda vv: float(np.sum(dx * solve_crit(vv))) - 1.0, 0.5, 2.0, xtol=1e-13)
    Pc = solve_crit(vc)
    sig_c = float(1.0 - np.sum(dx * x * Pc))
    assert abs(vc - 1.0) < 0.01, f"Gaussian HL v_c should be ~1.0: {vc}"

    gdots = np.array([1e-9, 1e-8, 1e-7, 1e-6])
    print(f"\n[3B-iv] Gaussian HL (mu=2, D=0.20, v_c={vc:.6f} -> 1 as h->0):")
    for eta in [0.0, 0.25, 0.50, 1.00, 1.50, 2.00]:
        sink = np.zeros(n)
        sink[neg_mask] = 1.0 if eta == 0.0 else (np.abs(x[neg_mask]) ** eta)
        dsigs, dms = [], []
        for gd in gdots:
            rhs = np.zeros(n)
            rhs[idx1] = -gd

            def solve_v(v):
                c_diff = gd * D_coeff / dx_r
                a_u = gd * v + c_diff
                a_l = c_diff.copy()
                a_d = np.zeros(n)
                a_d[:-1] -= c_diff
                a_d[1:] -= gd * v + c_diff
                a_d -= dx * sink
                return spsolve(diags([a_l, a_d, a_u], [-1, 0, 1], format="csc"), rhs)

            v_s = brentq(lambda vv: float(np.sum(dx * solve_v(vv))) - 1.0, 0.9, 2.5, xtol=1e-13)
            P = solve_v(v_s)
            dsigs.append(float(1.0 - np.sum(dx * x * P)) - sig_c)
            dms.append(float(np.sum(dx[neg_mask] * P[neg_mask])))
        beta_num = float(np.polyfit(np.log(dsigs[:3]), np.log(gdots[:3]), 1)[0])
        dm_num = float(np.polyfit(np.log(gdots[:3]), np.log(dms[:3]), 1)[0])
        beta_th = 2.0 + eta
        dm_th = 2.0 / (2.0 + eta)
        assert abs(beta_num - beta_th) < 0.015, f"mu=2 beta mismatch at eta={eta}: {beta_num} vs {beta_th}"
        assert abs(dm_num - dm_th) < 0.008, f"mu=2 D_- mismatch at eta={eta}: {dm_num} vs {dm_th}"
        print(f"  mu=2.0, eta={eta:4.2f}: beta={beta_num:.4f} (th={beta_th:.4f}) | D_- exp={dm_num:.4f} (th={dm_th:.4f})")


def verify_theorems_3_and_4():
    print("\n" + "=" * 78)
    print("PART 3: LEMMA 1 & THEOREMS 3–4 — NONLOCAL LEVY-HEBRAUD-LEQUEUX THEORY")
    print("=" * 78)

    # 3A. Verify exact closed-form eigenvalue J_mu(a) to < 1e-10
    print("\n[3A] Exact Fractional Eigenvalue Identity J_mu(a) vs Direct Adaptive Quadrature:")
    max_err = 0.0
    test_pairs = [
        (0.5, -0.2), (0.5, 0.25), (0.5, 0.4),
        (1.0, -0.4), (1.0, 0.25), (1.0, 0.7),
        (1.3, -0.35), (1.3, 0.2), (1.3, 0.65), (1.3, 1.0),
        (1.5, -0.25), (1.5, 0.3), (1.5, 0.75), (1.5, 1.1),
        (1.8, 0.9),
    ]
    for mu, a in test_pairs:
        v_closed = J_mu_closed(mu, a)
        v_quad = J_mu_quad(mu, a)
        err = abs(v_closed - v_quad)
        max_err = max(max_err, err)
        if abs(a - 0.5 * mu) < 1e-12 or abs(a - (0.5 * mu - 1.0)) < 1e-12:
            assert abs(v_closed) < 1e-13, "Root failed"
        elif 0.5 * mu - 1.0 < a < 0.5 * mu:
            assert v_closed < 0.0, "Sign theorem (<0) failed"
        else:
            assert v_closed > 0.0, "Sign theorem (>0) failed"
    assert max_err < 1e-10, f"J_mu(a) quadrature error too large: {max_err}"
    print(f"  Verified across {len(test_pairs)} (mu, a) pairs including roots a=mu/2, mu/2-1 and mu=1 limit: max |err| = {max_err:.2e}")

    # Build graded grid & common operators
    x = build_graded_grid(x_min=-2.5, x_max=3.0, n_neg=130, n_pos=170, eps_min=1e-11)
    idx0 = int(np.argmin(np.abs(x)))
    idx1 = int(np.argmin(np.abs(x - 1.0)))
    D = build_drift_matrix(x)
    rho_delta = np.zeros(len(x))
    rho_delta[idx1] = 1.0
    gdots = np.geomspace(1e-9, 1e-6, 6)

    # 3B-i. Killer test at mu=1.0, A=0.30 (beyond Jagla H<1; refuting Lin & Wyart PRE 2018 Sec. VII)
    print("\n[3B-i] Marginal Cauchy Case mu=1.0, A=0.30 (Singular in Jagla Eq. 32; Refutes Lin & Wyart 2018 Sec. VII):")
    L1, m = build_nonlocal_stiffness(x, mu=1.0, A=0.30, xi_m=1.5)
    vc1, sc1, Pc1 = solve_lhl_critical(x, L1, D, m, idx0, rho_delta)
    # Check exact critical drift overshoot: v_c = xbar_0 + int_{x<0} |x| S_2(x) dx > xbar_0 = 1
    overshoot1 = float(np.dot(-x[:idx0], (L1 @ Pc1)[:idx0]))
    assert vc1 > 1.05 and abs(vc1 - (1.0 + overshoot1)) < 0.025, "Critical drift overshoot mismatch"
    th1 = float(np.arctan(np.pi * 0.30 / vc1) / np.pi)
    mask_th = (x > 1e-8) & (x < 1e-5)
    th1_num = float(np.polyfit(np.log(x[mask_th]), np.log(Pc1[mask_th]), 1)[0])
    assert abs(th1_num - th1) < 0.005, f"mu=1 theta mismatch: {th1_num} vs {th1}"
    print(f"  Critical: v_c={vc1:.6f} (1+int|x|S2={1.0+overshoot1:.6f}), sigma_c={sc1:.6f}, theta_hom={th1:.5f} (num={th1_num:.5f}), eta_c(1)={th1:.5f}")
    for eta in [0.0, 0.10, th1, 0.50, 1.00, 1.50, 2.00]:
        s_sink = build_sink_vector(x, eta)
        dsigs, dms = [], []
        for gd in gdots:
            v, sig, P = solve_lhl_gdot(x, L1, D, m, s_sink, rho_delta, gd, vc1)
            dsigs.append(sig - sc1)
            dms.append(float(np.dot(m[: idx0 + 1], P[: idx0 + 1])))
        dsigs, dms = np.array(dsigs), np.array(dms)
        beta_num = float(np.polyfit(np.log(dsigs[:4]), np.log(gdots[:4]), 1)[0])
        dm_num = float(np.polyfit(np.log(gdots[:4]), np.log(dms[:4]), 1)[0])
        beta_th = 1.0 + eta
        dm_th = 1.0 if eta <= th1 + 1e-12 else (1.0 + th1) / (1.0 + eta)
        if eta == 0.0:
            log_ratio = dsigs[:5] / (gdots[:5] * np.abs(np.log(gdots[:5])))
            assert np.ptp(log_ratio) / np.mean(log_ratio) < 0.03, "mu=1, eta=0 log scaling failed"
            assert abs(dm_num - 1.0) < 0.01
            extra = f"dsig/(gdot|ln gdot|)={log_ratio[0]:.4f}..{log_ratio[-1]:.4f}"
        elif abs(eta - th1) < 1e-12:
            dm_log = dms[:5] / (gdots[:5] * np.abs(np.log(gdots[:5])))
            assert np.ptp(dm_log) / np.mean(dm_log) < 0.07, "mu=1, eta=eta_c log D_- failed"
            assert abs(beta_num - beta_th) < 0.04
            extra = f"D_-/(gdot|ln gdot|)={dm_log[0]:.4f}..{dm_log[-1]:.4f} [eta=eta_c]"
        else:
            pow_ratio = dsigs[:4] / (gdots[:4] ** (1.0 / beta_th))
            assert abs(beta_num - beta_th) < 0.06, f"mu=1, eta={eta} beta mismatch: {beta_num} vs {beta_th}"
            assert abs(dm_num - dm_th) < 0.02, f"mu=1, eta={eta} D_- mismatch: {dm_num} vs {dm_th}"
            extra = f"dsig/gdot^(1/{beta_th:.2f})={pow_ratio[0]:.4f}..{pow_ratio[-1]:.4f}"
        print(f"  mu=1.0, eta={eta:6.4f}: beta={beta_num:.4f} (th={beta_th:.4f}) | D_- exp={dm_num:.4f} (th={dm_th:.4f}) | {extra}")

    # 3B-ii. Sub-Cauchy (mu=0.6) and Super-Cauchy (mu=1.3, 1.5) regimes, including eta = eta_c & eta = 1.5, 2.0 (> 1!)
    print("\n[3B-ii] Nonlocal Regimes mu=0.6 (theta=0), mu=1.3 (theta=0.65), mu=1.5 (theta=0.75) up to eta=2.0:")
    stiffness_cache = {}
    for mu, A_val in [(0.6, 0.10), (1.3, 0.20), (1.5, 0.15)]:
        L_mu, m = build_nonlocal_stiffness(x, mu=mu, A=A_val, xi_m=1.5)
        vc, sc, Pc = solve_lhl_critical(x, L_mu, D, m, idx0, rho_delta)
        stiffness_cache[mu] = (L_mu, vc, sc, Pc)
        th_th = 0.0 if mu < 1.0 else 0.5 * mu
        mu_eff = max(1.0, mu)
        eta_c = 0.0 if mu < 1.0 else (1.0 - 0.5 * mu)
        gds_sub = np.geomspace(1e-10, 1e-7, 4)
        etas_run = [0.0, 0.15, 0.50, 1.00, 1.50, 2.00] if mu < 1.0 else [0.0, 0.15, eta_c, 0.50, 1.00, 1.50, 2.00]
        for eta in etas_run:
            s_sink = build_sink_vector(x, eta)
            dsigs, dms = [], []
            for gd in gds_sub:
                _, sig, P = solve_lhl_gdot(x, L_mu, D, m, s_sink, rho_delta, gd, vc)
                dsigs.append(sig - sc)
                dms.append(float(np.dot(m[: idx0 + 1], P[: idx0 + 1])))
            dsigs, dms = np.array(dsigs), np.array(dms)
            beta_num = float(np.polyfit(np.log(dsigs[:3]), np.log(gds_sub[:3]), 1)[0])
            dm_num = float(np.polyfit(np.log(gds_sub[:3]), np.log(dms[:3]), 1)[0])
            beta_th = mu_eff + eta
            dm_th = (1.0 / (1.0 + eta)) if mu < 1.0 else (1.0 if eta <= eta_c + 1e-12 else (1.0 + th_th) / (mu + eta))
            assert abs(beta_num - beta_th) < 0.05, f"mu={mu}, eta={eta} beta mismatch: {beta_num} vs {beta_th}"
            extra = ""
            if mu >= 1.0 and abs(eta - eta_c) < 1e-12:
                dm_log = dms / (gds_sub * np.abs(np.log(gds_sub)))
                assert np.ptp(dm_log) / np.mean(dm_log) < 0.12, f"mu={mu}, eta=eta_c log D_- failed"
                extra = f" | D_-/(gd|ln gd|)={dm_log[0]:.4f}..{dm_log[-1]:.4f} [eta=eta_c]"
            else:
                assert abs(dm_num - dm_th) < 0.045, f"mu={mu}, eta={eta} D_- mismatch: {dm_num} vs {dm_th}"
            print(f"  mu={mu:3.1f}, eta={eta:4.2f}: beta={beta_num:.4f} (th={beta_th:.4f}) | D_- exp={dm_num:.4f} (th={dm_th:.4f}){extra}")

    # 3B-iii. Universal boundary-layer collapse (mu=1.5, eta=0.5), stretched-exp check (mu=0.6), and finite-gdot LHL drift
    L15, vc15, sc15, _ = stiffness_cache[1.5]
    s_sink05 = build_sink_vector(x, 0.5)
    tx_eval = np.array([-3.0, -1.0, -0.3, -0.1])
    neg_i = np.arange(idx0)
    log_abs_x = np.log(np.abs(x[neg_i][::-1]))
    profiles = []
    print("\n[3B-iii] Universal Boundary-Layer Collapse ell^{-theta} P(ell * tx) at mu=1.5, eta=0.5:")
    for gd in [1e-8, 1e-9, 1e-10]:
        _, _, P = solve_lhl_gdot(x, L15, D, m, s_sink05, rho_delta, gd, vc15)
        ell = gd ** (1.0 / 2.0)
        log_P_neg = np.log(np.maximum(P[neg_i][::-1], 1e-300))
        P_eval = np.exp(np.interp(np.log(ell * np.abs(tx_eval)), log_abs_x, log_P_neg))
        Phi = (ell ** (-0.75)) * P_eval
        profiles.append(Phi)
        print(f"  gdot={gd:.0e}, ell={ell:.2e}: Phi({tx_eval}) = {np.round(Phi, 5)}")
    rel_collapse = float(np.max(np.abs(profiles[2] - profiles[1]) / profiles[2]))
    assert rel_collapse < 0.02, f"Boundary-layer collapse error too large: {rel_collapse}"
    print(f"  Max relative difference (gdot=1e-9 vs 1e-10): {rel_collapse:.4e} (< 2%)")

    # Stretched-exponential boundary layer & D_+ ~ D_- ~ gdot^{1/(1+eta)} check at mu=0.6
    L06, vc06, sc06, Pc06 = stiffness_cache[0.6]
    Pc0 = float(Pc06[idx0 + 1])
    _, _, P06 = solve_lhl_gdot(x, L06, D, m, s_sink05, rho_delta, 1e-9, vc06)
    ell06 = (1.5 * vc06 * 1e-9) ** (1.0 / 1.5)
    u_se = np.array([0.2, 0.5, 1.0])
    P06_num = np.interp(u_se * ell06, np.abs(x[neg_i][::-1]), P06[neg_i][::-1]) / Pc0
    P06_th = np.exp(-(u_se ** 1.5))
    se_err = float(np.max(np.abs(P06_num - P06_th)))
    assert se_err < 0.05, f"Stretched-exponential mismatch: {se_err}"
    print(f"  Sub-Cauchy stretched-exp check (mu=0.6, eta=0.5, gdot=1e-9): "
          f"P/Pc(0+)={np.round(P06_num, 4)} vs exp(-u^1.5)={np.round(P06_th, 4)} (max |diff|={se_err:.4f})")
    pos_idx = np.arange(idx0 + 1, len(x))
    eps_v = 1e-6
    dPc06 = np.zeros(len(x))
    dPc06[pos_idx] = (
        linalg.solve((vc06 + eps_v) * D[np.ix_(pos_idx, pos_idx)] + L06[np.ix_(pos_idx, pos_idx)], -rho_delta[pos_idx])
        - linalg.solve((vc06 - eps_v) * D[np.ix_(pos_idx, pos_idx)] + L06[np.ix_(pos_idx, pos_idx)], -rho_delta[pos_idx])
    ) / (2.0 * eps_v)
    gds_06 = np.geomspace(1e-10, 1e-7, 4)
    dp06_vals, dm06_vals = [], []
    for gd in gds_06:
        v06, _, P_gd = solve_lhl_gdot(x, L06, D, m, s_sink05, rho_delta, gd, vc06)
        d2_06 = P_gd - Pc06 - (v06 - vc06) * dPc06
        dp06_vals.append(float(np.dot(m[pos_idx], d2_06[pos_idx])))
        dm06_vals.append(float(np.dot(m[: idx0 + 1], P_gd[: idx0 + 1])))
    dp06_exp = float(np.polyfit(np.log(gds_06[:3]), np.log(dp06_vals[:3]), 1)[0])
    dp06_ratio = dp06_vals[0] / dm06_vals[0]
    assert abs(dp06_exp - 2.0 / 3.0) < 0.015 and 0.1 < dp06_ratio < 1.0, f"mu=0.6 D_+ scaling failed: {dp06_exp}, {dp06_ratio}"
    print(f"  Sub-Cauchy D_+ vs D_- check (mu=0.6, eta=0.5): D_+ exp={dp06_exp:.4f} (th=0.6667), D_+/D_-={dp06_ratio:.4f} = O(1)")

    # Finite-gdot LHL pre-asymptotic local slopes in the 2D EPM strain-rate window [4e-4 .. 1.28e-2]
    print("\n[3B-iii-b] Pre-asymptotic LHL Local Slopes at mu=1.5 in the 2D EPM Window [4e-4 .. 1.28e-2]:")
    gds_win = np.array([4e-4, 8e-4, 1.6e-3, 3.2e-3, 6.4e-3, 1.28e-2])
    for eta in [0.0, 0.5, 1.0]:
        sk = build_sink_vector(x, eta)
        dms_w, dss_w = [], []
        for gd in gds_win:
            _, sig, P = solve_lhl_gdot(x, L15, D, m, sk, rho_delta, gd, vc15)
            dms_w.append(float(np.dot(m[: idx0 + 1], P[: idx0 + 1])))
            dss_w.append(sig - sc15)
        dms_w, dss_w = np.array(dms_w), np.array(dss_w)
        dm_sl = np.diff(np.log(dms_w)) / np.diff(np.log(gds_win))
        b_sl = np.diff(np.log(gds_win)) / np.diff(np.log(dss_w))
        dm_fit = float(np.polyfit(np.log(gds_win), np.log(dms_w), 1)[0])
        b_fit = float(np.polyfit(np.log(dss_w), np.log(gds_win), 1)[0])
        print(f"  LHL mu=1.5, eta={eta:.1f}: window beta={b_fit:.3f} (asymp {1.5+eta:.2f}), "
              f"window D_-={dm_fit:.4f} (asymp {1.0 if eta==0 else 1.75/(1.5+eta):.4f}) | "
              f"local D_-={np.round(dm_sl, 4)}")

    # 3B-iv. Gaussian HL (mu=2) up to eta=2.0
    verify_gaussian_hl()

    # 3C. Theorem 4: Threshold-disorder universality boundary k_c(mu)
    print("\n[3C] Theorem 4 — Threshold-Disorder Universality Boundary k_c(mu):")
    L13, _, _, _ = stiffness_cache[1.3]
    gds_t4 = np.geomspace(1e-10, 1e-7, 4)
    print("  Case mu=1.3 (exact k_c = 1 - mu/2 = 0.3500):")
    for k in [0.15, 0.25, 0.50, 1.00]:
        rho_k = make_rho_mixed(x, idx0, idx1, k, w_tail=0.80)
        vc_k, sc_k, Pc_k = solve_lhl_critical(x, L13, D, m, idx0, rho_k)
        th_num = float(np.polyfit(np.log(x[mask_th]), np.log(Pc_k[mask_th]), 1)[0])
        th_th = (k + 0.3) if k < 0.35 else 0.65
        res_s = []
        for eta in [0.0, 0.5]:
            s_sk = build_sink_vector(x, eta)
            ds = np.array([solve_lhl_gdot(x, L13, D, m, s_sk, rho_k, gd, vc_k)[1] - sc_k for gd in gds_t4])
            bf = float(np.polyfit(np.log(ds[:3]), np.log(gds_t4[:3]), 1)[0])
            bt = ((1.3 + eta) / (k + 0.65)) if k < 0.35 else (1.3 + eta)
            assert abs(bf - bt) / bt < 0.055, f"Thm 4 mu=1.3 k={k} eta={eta}: {bf} vs {bt}"
            res_s.append(f"eta={eta:.1f}: beta={bf:.4f}(th={bt:.4f})")
        assert abs(th_num - th_th) < 0.035, f"Thm 4 theta mismatch at mu=1.3 k={k}: {th_num} vs {th_th}"
        print(f"    k={k:4.2f}: theta={th_num:.4f}(th={th_th:.4f}) | " + " | ".join(res_s))

    print("  Case mu=1.0, A=0.30 (exact k_c = theta_hom):")
    for k in [0.12, 0.18, 0.35, 1.00]:
        rho_k = make_rho_mixed(x, idx0, idx1, k, w_tail=0.40)
        vc_k, sc_k, Pc_k = solve_lhl_critical(x, L1, D, m, idx0, rho_k)
        th_h = float(np.arctan(np.pi * 0.30 / vc_k) / np.pi)
        th_num = float(np.polyfit(np.log(x[mask_th]), np.log(Pc_k[mask_th]), 1)[0])
        th_th = min(k, th_h)
        res_s = []
        for eta in [0.0, 0.5]:
            s_sk = build_sink_vector(x, eta)
            ds = np.array([solve_lhl_gdot(x, L1, D, m, s_sk, rho_k, gd, vc_k)[1] - sc_k for gd in gds_t4])
            bf = float(np.polyfit(np.log(ds[:3]), np.log(gds_t4[:3]), 1)[0])
            bt = ((1.0 + eta) / (1.0 + k - th_h)) if k < th_h else (1.0 + eta)
            tol_rel = 0.07 if (eta == 0.0 and k >= th_h) else 0.055
            assert abs(bf - bt) / bt < tol_rel, f"Thm 4 mu=1.0 k={k} eta={eta}: {bf} vs {bt}"
            res_s.append(f"eta={eta:.1f}: beta={bf:.4f}(th={bt:.4f})")
        assert abs(th_num - th_th) < 0.03, f"Thm 4 theta mismatch at mu=1.0 k={k}: {th_num} vs {th_th}"
        print(f"    k={k:4.2f} (k_c={th_h:.4f}): theta={th_num:.4f}(th={th_th:.4f}) | " + " | ".join(res_s))


# ==============================================================================
# PART 4: 2D SPATIAL ESHELBY LIN-EPM — EXACT CONTINUOUS-TIME MULTI-SEED STUDY
# ==============================================================================
_G_YROLL_CACHE = {}


def get_eshelby_2d_yroll(L, kappa=1.0):
    key = (L, kappa)
    if key in _G_YROLL_CACHE:
        return _G_YROLL_CACHE[key]
    k = 2.0 * np.pi * np.fft.fftfreq(L)
    qx, qy = np.meshgrid(k, k, indexing="ij")
    q2 = qx**2 + qy**2
    with np.errstate(divide="ignore", invalid="ignore"):
        Gq = -4.0 * (qx**2) * (qy**2) / (q2**2)
    Gq[0, 0] = 0.0
    G = np.fft.ifft2(Gq).real
    G /= -G[0, 0]
    G -= kappa / (L * L)
    G_pad = np.ascontiguousarray(np.tile(G, (2, 2)))
    G_yroll = np.empty((L, 2 * L, L), dtype=np.float64)
    for iy in range(L):
        G_yroll[iy] = G_pad[:, L - iy : 2 * L - iy]
    _G_YROLL_CACHE[key] = G_yroll
    return G_yroll


def _worker_aqs(args):
    L, eta, gamma_trans, gamma_meas, seed = args
    rng = np.random.default_rng(seed)
    G_yroll = get_eshelby_2d_yroll(L, kappa=1.0)
    N = L * L
    s2 = rng.uniform(-0.2, 0.2, size=(L, L))
    s2 -= np.mean(s2, axis=0, keepdims=True)
    s2 -= np.mean(s2, axis=1, keepdims=True)
    s = np.ascontiguousarray(s2.ravel())

    n_trans = int(gamma_trans * N)
    n_meas = int(gamma_meas * N)
    n_tot = n_trans + n_meas

    sig_sum, strain_sum = 0.0, 0.0
    xmin_sum, xmin_cnt = 0.0, 0
    av_sum, av_sq_sum, av_cnt = 0.0, 0.0, 0

    log_edges = np.linspace(-5.5, 0.1, 57)
    px_hist = np.zeros(len(log_edges) - 1, dtype=np.int64)
    px_samples = 0

    tot_ev = 0
    in_meas = False

    while tot_ev < n_tot:
        idx_max = int(np.argmax(s))
        xmin = 1.0 - float(s[idx_max])
        if xmin > 0.0:
            s += xmin
        if in_meas:
            sig_peak = float(np.mean(s))
            sig_sum += (sig_peak - 0.5 * xmin) * xmin
            strain_sum += xmin
            if xmin > 0.0:
                xmin_sum += xmin
                xmin_cnt += 1

        s_av = 0
        pick = idx_max
        while True:
            ix, iy = divmod(pick, L)
            drop = float(s[pick]) + rng.uniform(-0.1, 0.1)
            daxpy(G_yroll[iy, L - ix : 2 * L - ix].ravel(), s, a=drop)
            tot_ev += 1
            s_av += 1
            if tot_ev >= n_tot:
                break
            u_idx = np.flatnonzero(s > 1.0)
            n_u = u_idx.size
            if n_u == 0:
                break
            if eta == 0.0 or n_u == 1:
                pick = int(u_idx[rng.integers(n_u)])
            else:
                ov = s[u_idx] - 1.0
                rates = np.sqrt(ov) if eta == 0.5 else (ov if eta == 1.0 else ov ** eta)
                rsum = float(rates.sum())
                pick = int(u_idx[np.searchsorted(np.cumsum(rates), rng.random() * rsum)])

        if in_meas:
            av_sum += s_av
            av_sq_sum += s_av * s_av
            av_cnt += 1
            if (L >= 64) and (av_cnt % 6 == 0) and (tot_ev < n_tot):
                xvals = 1.0 - s
                pos_x = xvals[xvals > 1e-6]
                px_hist += np.histogram(np.log10(pos_x), bins=log_edges)[0]
                px_samples += 1
        elif tot_ev >= n_trans:
            in_meas = True

    S_c = (av_sq_sum / max(1, av_cnt)) / (2.0 * (av_sum / max(1, av_cnt)))
    return (L, eta, seed, sig_sum / strain_sum, xmin_sum / max(1, xmin_cnt), S_c, px_hist, px_samples)


def _worker_gdot(args):
    """Exact continuous-time event-driven 2D Eshelby Lin-EPM (zero dt_cap error)."""
    L, eta, gdot, gamma_trans, gamma_meas, seed = args
    rng = np.random.default_rng(seed)
    G_yroll = get_eshelby_2d_yroll(L, kappa=1.0)
    N = L * L
    s2 = rng.uniform(-0.2, 0.2, size=(L, L))
    s2 -= np.mean(s2, axis=0, keepdims=True)
    s2 -= np.mean(s2, axis=1, keepdims=True)
    s = np.ascontiguousarray(s2.ravel())

    sh = 0.5
    s_mean = 0.0
    t = 0.0
    t_trans = gamma_trans / gdot
    t_end = (gamma_trans + gamma_meas) / gdot

    sig_int, dm_int, ov_int, meas_t = 0.0, 0.0, 0.0, 0.0
    u_idx = np.flatnonzero(s > (1.0 - sh))

    while t < t_end:
        thresh = 1.0 - sh
        n_ov = u_idx.size

        if n_ov == 0:
            s_max = float(s.max())
            dt = min((thresh - s_max) / gdot, t_end - t)
            if t >= t_trans:
                sig_int += (s_mean + sh + 0.5 * gdot * dt) * dt
                meas_t += dt
            elif t + dt > t_trans:
                dt1 = t_trans - t
                dt2 = dt - dt1
                sig_int += (s_mean + sh + gdot * dt1 + 0.5 * gdot * dt2) * dt2
                meas_t += dt2
            sh += gdot * dt
            t += dt
            if t < t_end:
                sh += 1e-13
                u_idx = np.flatnonzero(s > (1.0 - sh))
            continue

        u_ov = s[u_idx] - thresh
        sum_ov0 = float(u_ov.sum())

        if eta == 0.0:
            dt_cand = float(rng.exponential(1.0 / n_ov))
            accept_thin = True
            ov_at_fire = None
        elif eta == 1.0:
            E = float(rng.exponential(1.0))
            dt_cand = (-sum_ov0 + np.sqrt(sum_ov0 * sum_ov0 + 2.0 * n_ov * gdot * E)) / (n_ov * gdot)
            accept_thin = True
            ov_at_fire = None
        else:
            r0 = np.sqrt(u_ov) if eta == 0.5 else (u_ov ** eta)
            lam0 = float(r0.sum())
            if lam0 > 1e-10:
                dt_h = 2.0 / lam0
            else:
                dt_h = ((1.0 + eta) / (n_ov * (gdot ** eta))) ** (1.0 / (1.0 + eta))
            uh = u_ov + gdot * dt_h
            lam_hi = float(np.sqrt(uh).sum()) if eta == 0.5 else float((uh ** eta).sum())
            dt_try = float(rng.exponential(1.0 / lam_hi))
            if dt_try <= dt_h:
                dt_cand = dt_try
                ov_at_fire = u_ov + gdot * dt_cand
                rf = np.sqrt(ov_at_fire) if eta == 0.5 else (ov_at_fire ** eta)
                accept_thin = (rng.random() * lam_hi <= float(rf.sum()))
            else:
                dt_cand = dt_h
                accept_thin = False
                ov_at_fire = None

        new_thresh = thresh - gdot * dt_cand
        u_new = np.flatnonzero(s > new_thresh)
        if u_new.size > n_ov:
            vals = s[u_new]
            st_vals = vals[vals <= thresh]
            if st_vals.size > 0:
                dt = max(0.0, (thresh - float(st_vals.max())) / gdot)
                fire = False
                crossed = True
            else:
                dt = dt_cand
                fire = accept_thin
                crossed = False
        else:
            dt = dt_cand
            fire = accept_thin
            crossed = False

        if t + dt > t_end:
            dt = t_end - t
            fire = False
            crossed = False

        if t >= t_trans:
            sig_int += (s_mean + sh + 0.5 * gdot * dt) * dt
            dm_int += (n_ov / N) * dt
            ov_int += ((sum_ov0 + 0.5 * n_ov * gdot * dt) / N) * dt
            meas_t += dt
        elif t + dt > t_trans:
            dt1 = t_trans - t
            dt2 = dt - dt1
            sig_int += (s_mean + sh + gdot * dt1 + 0.5 * gdot * dt2) * dt2
            dm_int += (n_ov / N) * dt2
            ov_int += ((sum_ov0 + n_ov * gdot * dt1 + 0.5 * n_ov * gdot * dt2) / N) * dt2
            meas_t += dt2

        sh += gdot * dt
        t += dt

        if not fire:
            if crossed and t < t_end:
                sh += 1e-13
                u_idx = np.flatnonzero(s > (1.0 - sh))
            continue

        if eta == 0.0 or n_ov == 1:
            pick = int(u_idx[rng.integers(n_ov)])
        else:
            if ov_at_fire is None:
                ov_at_fire = u_ov + gdot * dt
            rates = np.sqrt(ov_at_fire) if eta == 0.5 else (ov_at_fire if eta == 1.0 else ov_at_fire ** eta)
            rsum = float(rates.sum())
            pick = int(u_idx[np.searchsorted(np.cumsum(rates), rng.random() * rsum)])

        ix, iy = divmod(pick, L)
        drop = float(s[pick]) + sh + rng.uniform(-0.1, 0.1)
        daxpy(G_yroll[iy, L - ix : 2 * L - ix].ravel(), s, a=drop)
        s_mean -= drop / N
        u_idx = np.flatnonzero(s > (1.0 - sh))

    return (L, eta, gdot, seed, sig_int / meas_t, dm_int / meas_t, (ov_int / dm_int) if dm_int > 0 else 0.0)


def _dispatch_task(item):
    kind, payload = item
    if kind == "aqs":
        return ("aqs", _worker_aqs(payload))
    return ("gdot", _worker_gdot(payload))


def verify_2d_spatial_epm():
    print("\n" + "=" * 78)
    print("PART 4: 2D SPATIAL ESHELBY LIN-EPM — EXACT CONTINUOUS-TIME MULTI-SEED STUDY")
    print("=" * 78)

    n_workers = min(16, os.cpu_count() or 1)
    Ls = [16, 32, 64, 128]
    etas = [0.0, 0.5, 1.0]

    # 4A. Multi-seed AQS across L = 16, 32, 64, 128: measures BOTH vartheta AND bulk theta_{P(x)}
    # 4B. Multi-seed exact continuous-time finite-gdot at L=64 (6 gdots x 4 seeds) + L=128 check (3 gdots x 2 seeds)
    # Schedule all tasks in one pool ordered longest-first (L=128 first) for optimal load balance.
    gdots_64 = np.array([4e-4, 8e-4, 1.6e-3, 3.2e-3, 6.4e-3, 1.28e-2])
    gdots_128 = np.array([4e-4, 1.6e-3, 6.4e-3])
    all_tasks = []
    # Longest tasks first: L=128 gdot, then L=128 AQS, then L=64 gdot, then L<=64 AQS
    for eta in etas:
        for gi, gd in enumerate(gdots_128):
            for si in range(2):
                all_tasks.append(("gdot", (128, eta, float(gd), 4.0, 8.0, 40000 + int(eta * 10) * 1000 + gi * 20 + si)))
    for eta in etas:
        for si in range(2):
            all_tasks.append(("aqs", (128, eta, 6.0, 12.0, 1000 + int(eta * 10) * 100 + 1280 + si)))
    for eta in etas:
        for gi, gd in enumerate(gdots_64):
            for si in range(4):
                all_tasks.append(("gdot", (64, eta, float(gd), 6.0, 14.0, 20000 + int(eta * 10) * 1000 + gi * 20 + si)))
    for eta in etas:
        for L, n_s, gt, gm in [(64, 5, 10.0, 18.0), (32, 6, 10.0, 25.0), (16, 6, 10.0, 30.0)]:
            for si in range(n_s):
                all_tasks.append(("aqs", (L, eta, gt, gm, 1000 + int(eta * 10) * 100 + L * 10 + si)))

    with mp.Pool(processes=n_workers) as pool:
        raw_out = pool.map(_dispatch_task, all_tasks, chunksize=1)

    aqs_res = [r for k, r in raw_out if k == "aqs"]
    gdot_res = [r for k, r in raw_out if k == "gdot"]

    # Analyze 4A
    print(f"\n[4A] 2D Eshelby AQS Static Exponents & Bulk P(x) vs Extremal <x_min> (L=16..128, {n_workers} workers):")
    log_edges = np.linspace(-5.5, 0.1, 57)
    bin_c = 10.0 ** (0.5 * (log_edges[:-1] + log_edges[1:]))
    bin_w = 10.0 ** log_edges[1:] - 10.0 ** log_edges[:-1]

    aqs_summary = {}
    for eta in etas:
        scs_m, scs_e, xms_m, xms_e, su_m, su_e = [], [], [], [], [], []
        th_px_by_L = {}
        for L in Ls:
            rows = [r for r in aqs_res if r[0] == L and r[1] == eta]
            sc_arr = np.array([r[3] for r in rows])
            xm_arr = np.array([r[4] for r in rows])
            su_arr = np.array([r[5] for r in rows])
            scs_m.append(float(np.mean(sc_arr))); scs_e.append(float(np.std(sc_arr, ddof=1) / np.sqrt(len(rows))))
            xms_m.append(float(np.mean(xm_arr))); xms_e.append(float(np.std(xm_arr, ddof=1) / np.sqrt(len(rows))))
            su_m.append(float(np.mean(su_arr))); su_e.append(float(np.std(su_arr, ddof=1) / np.sqrt(len(rows))))
            if L >= 64:
                # Measure bulk P(x) power-law exponent per seed in window well above <x_min> and below 0.20
                xm_mean = float(np.mean(xm_arr))
                th_seeds = []
                for r in rows:
                    Px = r[6] / (r[7] * L * L * bin_w)
                    msk = (bin_c > max(5.0 * xm_mean, 1e-3)) & (bin_c < 0.20) & (Px > 0)
                    th_seeds.append(float(np.polyfit(np.log(bin_c[msk]), np.log(Px[msk]), 1)[0]))
                th_px_by_L[L] = (float(np.mean(th_seeds)), float(np.std(th_seeds, ddof=1) / np.sqrt(len(th_seeds))))

        # Weighted log-linear fits across L = 16, 32, 64, 128
        lx = np.log(np.array(Ls, dtype=float))
        c_xm, cov_xm = np.polyfit(lx, np.log(xms_m), 1, w=np.array(xms_m) / np.array(xms_e), cov=True)
        alpha_t = float(-c_xm[0]); s_alpha = float(np.sqrt(cov_xm[0, 0]))
        vart = 2.0 / alpha_t - 1.0; s_vart = 2.0 * s_alpha / (alpha_t ** 2)

        c_su, cov_su = np.polyfit(lx, np.log(su_m), 1, w=np.array(su_m) / np.array(su_e), cov=True)
        df = float(c_su[0]); s_df = float(np.sqrt(cov_su[0, 0]))
        I_sts = df - alpha_t; s_ists = float(np.sqrt(s_df**2 + s_alpha**2))

        aqs_summary[eta] = {
            "sc64": (scs_m[2], scs_e[2]),
            "sc128": (scs_m[3], scs_e[3]),
            "alpha_t": (alpha_t, s_alpha),
            "vartheta": (vart, s_vart),
            "theta_px64": th_px_by_L[64],
            "theta_px128": th_px_by_L[128],
            "df": (df, s_df),
            "I_sts": (I_sts, s_ists),
        }
        assert 0.518 < scs_m[3] < 0.528, f"Sigma_c(128) out of range: {scs_m[3]}"
        assert 0.45 < vart < 0.56, f"vartheta out of range: {vart}"
        assert 0.62 < th_px_by_L[128][0] < 0.78, f"bulk theta_Px(128) out of range: {th_px_by_L[128]}"
        assert th_px_by_L[128][0] > vart + 0.12, "Expected bulk theta_Px > extremal vartheta"
        assert 0.98 < df < 1.15, f"d_f out of range: {df}"
        assert I_sts < -0.20, f"Direct 2D I_STS < 0 failed: {I_sts}"

        print(f"  eta={eta:3.1f}: Sigma_c(64)={scs_m[2]:.5f}+-{scs_e[2]:.5f}, Sigma_c(128)={scs_m[3]:.5f}+-{scs_e[3]:.5f}, <x_min>(64)={xms_m[2]:.5f}")
        print(f"           alpha_trig={alpha_t:.4f}+-{s_alpha:.4f} => extremal vartheta={vart:.4f}+-{s_vart:.4f} | "
              f"bulk theta_P(x): L=64 {th_px_by_L[64][0]:.3f}+-{th_px_by_L[64][1]:.3f}, "
              f"L=128 {th_px_by_L[128][0]:.3f}+-{th_px_by_L[128][1]:.3f}")
        print(f"           d_f={df:.4f}+-{s_df:.4f}, direct I_STS = d_f - alpha_trig = {I_sts:+.4f}+-{s_ists:.4f} < 0")

    # Analyze 4B
    print("\n[4B] 2D Eshelby Exact Continuous-Time Finite-gdot Flow Curves & D_-(gdot):")
    rng_boot = np.random.default_rng(2026)
    betas_3p, betas_3p_5pt, betas_aqs, dm_64, dm_128, ov_64 = {}, {}, {}, {}, {}, {}

    for eta in etas:
        sc64, sc64_e = aqs_summary[eta]["sc64"]
        sc128, sc128_e = aqs_summary[eta]["sc128"]
        th_px128 = aqs_summary[eta]["theta_px128"][0]
        vart = aqs_summary[eta]["vartheta"][0]

        raw_s, raw_d, raw_o = [], [], []
        sig_m, sig_e, dm_m, dm_e, ov_m, ov_e = [], [], [], [], [], []
        for gd in gdots_64:
            rows = [r for r in gdot_res if r[0] == 64 and r[1] == eta and abs(r[2] - gd) < 1e-12]
            ss = np.array([r[4] for r in rows])
            dd = np.array([r[5] for r in rows])
            oo = np.array([r[6] for r in rows])
            raw_s.append(ss); raw_d.append(dd); raw_o.append(oo)
            sig_m.append(float(np.mean(ss))); sig_e.append(float(np.std(ss, ddof=1) / np.sqrt(len(ss))))
            dm_m.append(float(np.mean(dd))); dm_e.append(float(np.std(dd, ddof=1) / np.sqrt(len(dd))))
            ov_m.append(float(np.mean(oo))); ov_e.append(float(np.std(oo, ddof=1) / np.sqrt(len(oo))))
        sig_m, sig_e = np.array(sig_m), np.array(sig_e)
        dm_m, dm_e = np.array(dm_m), np.array(dm_e)
        ov_m, ov_e = np.array(ov_m), np.array(ov_e)

        # Weighted 3-parameter fit on all 6 points at L=64 (formal & Birge-scaled error)
        popt, pcov = curve_fit(
            lambda g, sc, c, b: sc + c * (g ** (1.0 / b)),
            gdots_64, sig_m, sigma=sig_e, absolute_sigma=True,
            p0=[sc64, 0.5, 1.5 + eta], maxfev=20000
        )
        perr = np.sqrt(np.diag(pcov))
        resid = (sig_m - (popt[0] + popt[1] * (gdots_64 ** (1.0 / popt[2])))) / sig_e
        chi2 = float(np.sum(resid**2))
        perr_birge = perr * max(1.0, np.sqrt(chi2 / 3.0))

        # Well-conditioned 5-point weighted 3-parameter fit (gdot >= 8e-4, dropping finite-size-rounded 4e-4)
        popt5, pcov5 = curve_fit(
            lambda g, sc, c, b: sc + c * (g ** (1.0 / b)),
            gdots_64[1:], sig_m[1:], sigma=sig_e[1:], absolute_sigma=True,
            p0=[sc64, 0.5, 1.5 + eta], maxfev=20000
        )
        perr5 = np.sqrt(np.diag(pcov5))
        resid5 = (sig_m[1:] - (popt5[0] + popt5[1] * (gdots_64[1:] ** (1.0 / popt5[2])))) / sig_e[1:]
        chi2_5 = float(np.sum(resid5**2))
        perr5_birge = perr5 * max(1.0, np.sqrt(chi2_5 / 2.0))

        # Bootstrap over seeds (500 resamples) for beta_AQS, D_- exp, <ov> exp
        # For eta=0, exclude lowest point only in separate bulk diagnostic if dsig ~ <x_min>; report full 6-pt uniformly!
        b_aqs_b, dm_b, ov_b = [], [], []
        n_s = len(raw_s[0])
        for _ in range(500):
            sc_b = sc64 + rng_boot.normal(0.0, sc64_e)
            sb = np.array([np.mean(rng_boot.choice(raw_s[k], n_s, replace=True)) for k in range(len(gdots_64))])
            db = np.array([np.mean(rng_boot.choice(raw_d[k], n_s, replace=True)) for k in range(len(gdots_64))])
            ob = np.array([np.mean(rng_boot.choice(raw_o[k], n_s, replace=True)) for k in range(len(gdots_64))])
            if np.all(sb > sc_b):
                b_aqs_b.append(np.polyfit(np.log(sb - sc_b), np.log(gdots_64), 1)[0])
            dm_b.append(np.polyfit(np.log(gdots_64), np.log(db), 1)[0])
            ov_b.append(np.polyfit(np.log(gdots_64), np.log(ob), 1)[0])

        b_aqs_m, b_aqs_se = float(np.mean(b_aqs_b)), float(np.std(b_aqs_b))
        dm_exp_m, dm_exp_se = float(np.mean(dm_b)), float(np.std(dm_b))
        ov_exp_m, ov_exp_se = float(np.mean(ov_b)), float(np.std(ov_b))
        dm_loc = np.diff(np.log(dm_m)) / np.diff(np.log(gdots_64))

        # L=128 finite-size check at gdots_128 = [4e-4, 1.6e-3, 6.4e-3]
        sig128, dm128, ov128 = [], [], []
        for gd in gdots_128:
            rows = [r for r in gdot_res if r[0] == 128 and r[1] == eta and abs(r[2] - gd) < 1e-12]
            sig128.append(float(np.mean([r[4] for r in rows])))
            dm128.append(float(np.mean([r[5] for r in rows])))
            ov128.append(float(np.mean([r[6] for r in rows])))
        sig128, dm128, ov128 = np.array(sig128), np.array(dm128), np.array(ov128)
        dm128_exp = float(np.polyfit(np.log(gdots_128), np.log(dm128), 1)[0])
        dm128_loc = np.diff(np.log(dm128)) / np.diff(np.log(gdots_128))
        b128_aqs = float(np.polyfit(np.log(sig128 - sc128), np.log(gdots_128), 1)[0])

        # Consistent Theorem 3 LHL estimates using THIS RUN's measured bulk theta_P(x) AND measured extremal vartheta
        # (with mu_eff = 1.5 from Ferrero & Jagla 2019 / Lin-EPM beta(0) ~ 1.5)
        dm_lhl_bulk = 1.0 if eta == 0.0 else (1.0 + th_px128) / (1.5 + eta)
        dm_lhl_ext = 1.0 if eta == 0.0 else (1.0 + vart) / (1.5 + eta)

        betas_3p[eta] = (float(popt[2]), float(perr[2]), float(perr_birge[2]))
        betas_3p_5pt[eta] = (float(popt5[2]), float(perr5[2]), float(perr5_birge[2]))
        betas_aqs[eta] = (b_aqs_m, b_aqs_se)
        dm_64[eta] = (dm_exp_m, dm_exp_se)
        dm_128[eta] = dm128_exp
        ov_64[eta] = (ov_exp_m, ov_exp_se)

        print(f"\n  eta={eta:3.1f} [L=64, 6 gdots x 4 seeds]:")
        print(f"    beta(3p,6pt) = {popt[2]:.3f}+-{perr[2]:.3f} [Birge +- {perr_birge[2]:.3f}] "
              f"(Sigma_c,3p={popt[0]:.5f}+-{perr[0]:.5f}, chi2/dof={chi2:.2f}/3)")
        print(f"    beta(3p,5pt) = {popt5[2]:.3f}+-{perr5[2]:.3f} [Birge +- {perr5_birge[2]:.3f}] "
              f"(gdot>=8e-4, chi2/dof={chi2_5:.2f}/2)")
        print(f"    beta(AQS)    = {b_aqs_m:.3f}+-{b_aqs_se:.3f} (using AQS Sigma_c(64)={sc64:.5f}+-{sc64_e:.5f}) | L=128 check: beta(AQS)={b128_aqs:.3f}")
        print(f"    D_- exp      = {dm_exp_m:.4f}+-{dm_exp_se:.4f} (L=128 check: {dm128_exp:.4f}, local={np.round(dm128_loc, 4)})")
        print(f"      LHL (mu_eff=1.5) with measured bulk theta_P(x)={th_px128:.3f}: {dm_lhl_bulk:.4f} | "
              f"with measured extremal vartheta={vart:.3f}: {dm_lhl_ext:.4f}")
        print(f"      L=64 local D_- slopes [4e-4..1.28e-2]: {np.round(dm_loc, 4)}")
        print(f"    <ov> exp     = {ov_exp_m:.4f}+-{ov_exp_se:.4f} | dsig(AQS)={np.round(sig_m - sc64, 4)}, D_-={np.round(dm_m, 6)}")

    # Rigorous assertions:
    # 1. Strictly monotonic beta(eta) in 6-pt 3p, 5-pt well-conditioned 3p, AND fixed-AQS-Sigma_c fits!
    assert betas_3p[0.0][0] < betas_3p[0.5][0] < betas_3p[1.0][0], f"Non-monotonic beta(3p,6pt): {betas_3p}"
    assert betas_3p_5pt[0.0][0] < betas_3p_5pt[0.5][0] < betas_3p_5pt[1.0][0], f"Non-monotonic beta(3p,5pt): {betas_3p_5pt}"
    assert betas_aqs[0.0][0] < betas_aqs[0.5][0] < betas_aqs[1.0][0], f"Non-monotonic beta(AQS): {betas_aqs}"
    z05 = (betas_3p[0.5][0] - betas_3p[0.0][0]) / np.sqrt(betas_3p[0.5][1]**2 + betas_3p[0.0][1]**2)
    z10 = (betas_3p[1.0][0] - betas_3p[0.5][0]) / np.sqrt(betas_3p[1.0][1]**2 + betas_3p[0.5][1]**2)
    z05_b = (betas_3p[0.5][0] - betas_3p[0.0][0]) / np.sqrt(betas_3p[0.5][2]**2 + betas_3p[0.0][2]**2)
    z10_b = (betas_3p[1.0][0] - betas_3p[0.5][0]) / np.sqrt(betas_3p[1.0][2]**2 + betas_3p[0.5][2]**2)
    z05_5 = (betas_3p_5pt[0.5][0] - betas_3p_5pt[0.0][0]) / np.sqrt(betas_3p_5pt[0.5][2]**2 + betas_3p_5pt[0.0][2]**2)
    z10_5 = (betas_3p_5pt[1.0][0] - betas_3p_5pt[0.5][0]) / np.sqrt(betas_3p_5pt[1.0][2]**2 + betas_3p_5pt[0.5][2]**2)
    print(f"\n  Monotonicity check for beta(3p, 6pt formal): (0.5 vs 0.0) = +{z05:.1f} sigma, (1.0 vs 0.5) = +{z10:.1f} sigma")
    print(f"  Monotonicity check for beta(3p, 6pt Birge):  (0.5 vs 0.0) = +{z05_b:.1f} sigma, (1.0 vs 0.5) = +{z10_b:.1f} sigma")
    print(f"  Monotonicity check for beta(3p, 5pt Birge):  (0.5 vs 0.0) = +{z05_5:.1f} sigma, (1.0 vs 0.5) = +{z10_5:.1f} sigma")
    assert z05 > 3.0 and z10 > 5.0, f"Weak monotonicity separation in beta(3p, 6pt): {z05}, {z10}"
    assert z05_5 > 5.0 and z10_5 > 8.0, f"Weak Birge-scaled monotonicity separation in beta(3p, 5pt): {z05_5}, {z10_5}"

    # 2. D_- drops cleanly below 1 as eta increases (both L=64 and L=128 agree within 0.02)
    assert abs(dm_64[0.0][0] - 1.0) < 0.015, f"eta=0 D_- exp should be ~1: {dm_64[0.0]}"
    assert 0.78 < dm_64[0.5][0] < 0.87 and 0.60 < dm_64[1.0][0] < 0.70, f"Anomalous D_- out of range: {dm_64}"
    assert abs(dm_64[0.5][0] - dm_128[0.5]) < 0.02 and abs(dm_64[1.0][0] - dm_128[1.0]) < 0.02, "L=64 vs L=128 D_- drift too large"
    assert ov_64[0.0][0] < ov_64[0.5][0] < ov_64[1.0][0], f"Overshoot exponent ordering failed: {ov_64}"


if __name__ == "__main__":
    t_start = time.time()
    verify_theorem_1()
    verify_theorem_2()
    verify_theorems_3_and_4()
    verify_2d_spatial_epm()
    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.2f} s.")
    print("=" * 78)
