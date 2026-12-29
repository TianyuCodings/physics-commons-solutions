#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000746 (PC-746):
"When active turbulence shares the scaling of inertial turbulence"

Uses Python 3 standard library, numpy, and scipy ONLY (zero network access).
Runs deterministically on a single CPU core in well under 5 minutes.
Reproduces and asserts every analytical bound, exact identity, and numerical
result reported in SOLUTION.md and CHANGES.md across five self-contained modules:
  Module 1: Analytical flux-constancy bounds (Theorem 1: C1 viscous & hyperviscous,
            C2 linear/hypofriction & cubic damping, C3 finite-R & asymptotic kernel
            decay for p>1, p=1, p<1), Fourier-space Gaussian cubic-damping Wick
            identity in 2D and 3D, exact Gouiller (2021) single-swimmer pitchfork
            threshold M_c(alpha_bar), and Bourgoin et al. (PRX 2020) Fig. 4(d)
            exact vector-extracted p-KHM cumulative-flux audit.
  Module 2: 2D Continuum Active Fluid PDE suite (N=128^2) with smooth OU forcing
            and simultaneous Lagrangian tracking (St=0 fluid tracers + St>0 inertial
            particles): hypofriction 2D-K41 (leakage <= 0.20, clean KHM <Sav>),
            all-scale linear friction 2D-LinearAlpha (testing C2 linear-drag bound),
            2D-CubicBeta and 2D-TTSH (with corrected 8*beta*E_tot*E(k) Gaussian
            denominator), 2D-BroadKernel, 2D-Stokes, and 2D-Galilean2 (lam=2).
  Module 3: 3D Active Navier-Stokes Direct Cascade suite with simultaneous 3D
            Lagrangian tracking (St=0, 0.3, 1.0): hyperviscous 3D-K41 (N=64^3,
            m=3, leakage <= 0.20, dPi <= 0.20, 3D KHM & 3D particle tracking),
            Newtonian finite-Re illustration 3D-Newt-FinRe (N=48^3),
            3D-BroadKernel, 3D-CubicBeta (with 3D Gaussian denominator (20/3)*beta*E_tot),
            and 3D-LowRe.
  Module 4: Discrete 2D Marangoni camphor-surfer simulations (Gouiller 2021 model
            + inertia, steric repulsion, Langmuir saturation, and coupled 2D
            rotational NS subphase + fluid tracers), verifying exact pair-space KHM.
  Module 5: Active 2D hard-disk simulations (elastic e=1.0 vs inelastic e=0.5)
            verifying the exact collisional boundary-flux theorem F(d0^+), the
            exact 2/N vs (N-2)/N 2-body/3-body sink partition, and S_av^(coll,3)(r).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
import scipy.fft as sfft
from scipy.special import exp1
from scipy.integrate import quad


def _if_ab3_coeffs(L_lin, dt, dealias):
    """Exact integrating-factor coefficients for 3rd-order Adams-Bashforth (IF-AB3)
    plus ETD1/RK2 startup: exp(L*dt), exp(2*L*dt), exp(3*L*dt), and dt*phi1(L*dt)."""
    z = np.clip(L_lin * dt, -30.0, 30.0)
    e1 = np.where(dealias, np.exp(z), 0.0)
    e2 = e1 * e1
    e3 = e2 * e1
    small = np.abs(z) < 1e-4
    zs = np.where(small, 1.0, z)
    p1 = np.where(small, 1.0 + 0.5 * z + (z**2) / 6.0 + (z**3) / 24.0, (np.exp(z) - 1.0) / zs)
    return e1, e2, e3, np.where(dealias, dt * p1, 0.0)


# =============================================================================
# MODULE 1: ANALYTICAL THEOREMS, FOURIER WICK CHECK, EXACT M_c, & BOURGOIN AUDIT
# =============================================================================
def verify_module1():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 1: Analytical Bounds, Fourier Wick Identity, Exact M_c, & Fig. 4(d) Audit")
    print("=" * 78)

    # 1A. Exact closed-form pitchfork swimming threshold of Gouiller et al. (PRE 2021, Eq. 19):
    Mc_vals = {}
    for abar in [0.05, 0.13, 0.30, 0.60]:
        I_quad, _ = quad(lambda u: u * np.exp(-u) / (u + abar)**2, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12)
        I_exact = (1.0 + abar) * np.exp(abar) * exp1(abar) - 1.0
        assert abs(I_quad - I_exact) < 1e-10, f"Integral mismatch at alpha_bar={abar}"
        Mc = 8.0 * np.pi / I_exact
        Mc_vals[abar] = Mc
        print(f"  Gouiller exact M_c(alpha_bar={abar:.2f}) = {Mc:7.4f}  (quad err={abs(I_quad-I_exact):.2e})")

    Mc_013 = Mc_vals[0.13]
    assert abs(Mc_013 - 24.0570) < 0.001
    rel_diff_gouiller = abs(Mc_013 - 23.9) / 23.9
    print(f"  Comparison with Gouiller et al. (PRE 2021) Fig. 1(a) M_c=23.9: exact={Mc_013:.4f} (rel diff={100*rel_diff_gouiller:.2f}%)")
    assert rel_diff_gouiller < 0.01

    # 1B. Theorem 1 exact spectral flux-leakage integrals on K41 E(k) = C_K * (|Pi_0|/lam)^(2/3) * k^(-5/3)
    C_K_3d, C_K_2d = 1.5, 6.0
    eps_flux = 0.20
    lam, Pi0 = 1.0, 0.5
    k1, k2 = 2.0, 20.0
    R_test = k2 / k1
    E_k_3d = lambda k: C_K_3d * (Pi0 / lam)**(2.0 / 3.0) * k**(-5.0 / 3.0)

    # C1: viscous (m=1) and hyperviscous (m=3) leakage
    for m, nu_m in [(1, 1e-3), (3, 1e-9)]:
        k_eta_m = (lam**2 * Pi0 / (nu_m**3))**(1.0 / (6.0 * m - 2.0))
        D_quad, _ = quad(lambda k: 2.0 * nu_m * (k**(2 * m)) * E_k_3d(k) / Pi0, k1, k2, epsrel=1e-12)
        exp_m = 2.0 * m - 2.0 / 3.0
        D_exact = (2.0 * C_K_3d / exp_m) * (k2 / k_eta_m)**exp_m * (1.0 - R_test**(-exp_m))
        assert abs(D_quad - D_exact) < 1e-12
        print(f"  C1 leakage integral (m={m}): exact={D_exact:.6e}, quad_err={abs(D_quad-D_exact):.2e}")

    # C2: linear friction (p=0) and biharmonic hypofriction (p=2) leakage
    for p, ap in [(0, 0.05), (2, 1.5)]:
        k_al_p = (ap**3 / (lam**2 * Pi0))**(1.0 / (6.0 * p + 2.0))
        D_quad, _ = quad(lambda k: 2.0 * ap * (k**(-2 * p)) * E_k_3d(k) / Pi0, k1, k2, epsrel=1e-12)
        exp_p = 2.0 * p + 2.0 / 3.0
        D_exact = (2.0 * C_K_3d / exp_p) * (k_al_p / k1)**exp_p * (1.0 - R_test**(-exp_p))
        assert abs(D_quad - D_exact) < 1e-12
        print(f"  C2 leakage integral (p={p}): exact={D_exact:.6e}, quad_err={abs(D_quad-D_exact):.2e}")

    Re_a_min_1dec = (1.5 * C_K_3d / eps_flux) * (10.0**(4.0 / 3.0)) * (1.0 - 10.0**(-4.0 / 3.0))
    Re_a_min_half = (1.5 * C_K_3d / eps_flux) * (3.5**(4.0 / 3.0)) * (1.0 - 3.5**(-4.0 / 3.0))
    k_eta_over_k2_3d_R3 = ((1.5 * C_K_3d / eps_flux) * (1.0 - 3.0**(-4.0 / 3.0)))**0.75
    k1_over_ka_2d_p0 = ((3.0 * C_K_2d / eps_flux) * (1.0 - 5.0**(-2.0 / 3.0)))**1.5
    k1_over_ka_2d_p2 = ((3.0 * C_K_2d / (7.0 * eps_flux)) * (1.0 - 5.0**(-14.0 / 3.0)))**(3.0 / 14.0)
    print(f"  3D Newtonian min Re_a (eps=0.20, C_K=1.5): R=10 -> {Re_a_min_1dec:.1f}; R=3.5 -> {Re_a_min_half:.1f}; k_eta/k2 (R=3) -> {k_eta_over_k2_3d_R3:.2f}")
    print(f"  2D friction sep k1/k_alpha (eps=0.20, C_K=6.0, R=5): linear (p=0) -> {k1_over_ka_2d_p0:.1f}; hypo (p=2) -> {k1_over_ka_2d_p2:.2f}")
    assert abs(Re_a_min_1dec - 231.1) < 0.5
    assert abs(Re_a_min_half - 48.5) < 0.5
    assert abs(k_eta_over_k2_3d_R3 - 5.04) < 0.05
    assert abs(k1_over_ka_2d_p0 - 455.7) < 0.5
    assert abs(k1_over_ka_2d_p2 - 1.73) < 0.02

    # 1C. Theorem 1 Criterion C3: exact finite-R leakage for p > 1, p = 1, and p < 1 (Pi_0 = Pi(k1))
    k_a_c3 = 1.0
    for p_val, k1_c3, R_c3 in [(2.0, 10.0, 10.0), (1.0, 1e5, 10.0), (0.5, 100.0, 10.0)]:
        Pi_k1_q, _ = quad(lambda k: (k / k_a_c3)**(-p_val), k_a_c3, k1_c3, epsrel=1e-12)
        dI_q, _ = quad(lambda k: (k / k_a_c3)**(-p_val), k1_c3, R_c3 * k1_c3, epsrel=1e-12)
        leak_q = dI_q / Pi_k1_q
        if abs(p_val - 1.0) < 1e-12:
            leak_th = np.log(R_c3) / np.log(k1_c3 / k_a_c3)
        elif p_val > 1.0:
            leak_th = ((k_a_c3 / k1_c3)**(p_val - 1.0) * (1.0 - R_c3**(-(p_val - 1.0)))) / (1.0 - (k_a_c3 / k1_c3)**(p_val - 1.0))
        else:
            leak_th = (R_c3**(1.0 - p_val) - 1.0) / (1.0 - (k_a_c3 / k1_c3)**(1.0 - p_val))
        assert abs(leak_q - leak_th) < 1e-10
        print(f"  C3 finite-R check (p={p_val:.1f}, k1/k_a={k1_c3:g}, R={R_c3:g}): I_leak={leak_th:.6f} (quad err={abs(leak_q-leak_th):.2e})")

    k1_ka_p1_R10 = 10.0**(1.0 / eps_flux)
    p_min_R10 = 1.0 - np.log(1.0 + eps_flux) / np.log(10.0)
    print(f"  C3 thresholds (R=10, eps=0.20): p=1 needs k1/k_a >= {k1_ka_p1_R10:.1e}; p <= {p_min_R10:.4f} is impossible at any k1/k_a")
    assert abs(k1_ka_p1_R10 - 1e5) < 1e-6
    assert abs(p_min_R10 - 0.9208) < 0.001

    # 1D. Direct Fourier-space verification of Gaussian cubic-damping identity in 2D and 3D:
    #     D_beta^Gauss(k) = 2 * alpha_{beta,eff} * E(k) = (4*(d+2)/d) * beta * E_tot * E(k)
    rng = np.random.default_rng(2026)
    N2 = 64; L = 2.0 * np.pi; dx2 = L / N2
    kx2 = 2.0 * np.pi * np.fft.rfftfreq(N2, d=dx2); ky2 = 2.0 * np.pi * np.fft.fftfreq(N2, d=dx2)
    KX2, KY2 = np.meshgrid(kx2, ky2); K2_2 = np.sqrt(KX2**2 + KY2**2)
    w2 = np.full(len(kx2), 2.0); w2[0] = 1.0; w2[-1] = 1.0; rw2 = w2[None, :] / (N2**4)
    sh2 = np.floor(K2_2 + 0.5).astype(int); ns2 = 22
    Ek2 = np.zeros(ns2); Dbk2 = np.zeros(ns2); E2_tot = 0.0
    amp2 = np.where((K2_2 >= 2.0) & (K2_2 <= 18.0), np.maximum(K2_2, 1.0)**(-11.0 / 6.0), 0.0)
    for _ in range(300):
        psih = sfft.rfft2(rng.normal(0.0, 1.0, (N2, N2)), workers=1) * amp2
        uxh = 1j * KY2 * psih; uyh = -1j * KX2 * psih
        ux = sfft.irfft2(uxh, (N2, N2), workers=1); uy = sfft.irfft2(uyh, (N2, N2), workers=1)
        u2 = ux * ux + uy * uy
        bx = sfft.rfft2(u2 * ux, workers=1); by = sfft.rfft2(u2 * uy, workers=1)
        Em = 0.5 * (np.abs(uxh)**2 + np.abs(uyh)**2) * rw2
        Dbm = np.real(np.conj(uxh) * bx + np.conj(uyh) * by) * rw2
        v2 = sh2 < ns2
        Ek2 += np.bincount(sh2[v2], weights=Em[v2], minlength=ns2)
        Dbk2 += np.bincount(sh2[v2], weights=Dbm[v2], minlength=ns2)
        E2_tot += float(np.sum(Em))
    Ek2 /= 300.0; Dbk2 /= 300.0; E2_tot /= 300.0
    wick_2d_spec = float(np.sum(Dbk2[3:16]) / (8.0 * E2_tot * np.sum(Ek2[3:16])))

    N3 = 32; dx3 = L / N3; ax3 = (0, 1, 2); s3 = (N3, N3, N3)
    kf3 = 2.0 * np.pi * np.fft.fftfreq(N3, d=dx3); kr3 = 2.0 * np.pi * np.fft.rfftfreq(N3, d=dx3)
    KX3, KY3, KZ3 = np.meshgrid(kf3, kf3, kr3, indexing="ij")
    K3_sq = KX3**2 + KY3**2 + KZ3**2; K3 = np.sqrt(K3_sq); K3_sq_s = np.where(K3_sq > 0, K3_sq, 1.0)
    w3 = np.full(len(kr3), 2.0); w3[0] = 1.0; w3[-1] = 1.0; rw3 = w3[None, None, :] / (N3**6)
    sh3 = np.floor(K3 + 0.5).astype(int); ns3 = 12
    Ek3 = np.zeros(ns3); Dbk3 = np.zeros(ns3); E3_tot = 0.0
    amp3 = np.where((K3 >= 2.0) & (K3 <= 9.0), np.maximum(K3, 1.0)**(-11.0 / 6.0), 0.0)
    for _ in range(80):
        fx = sfft.rfftn(rng.normal(0.0, 1.0, s3), axes=ax3, workers=1) * amp3
        fy = sfft.rfftn(rng.normal(0.0, 1.0, s3), axes=ax3, workers=1) * amp3
        fz = sfft.rfftn(rng.normal(0.0, 1.0, s3), axes=ax3, workers=1) * amp3
        kd = (KX3 * fx + KY3 * fy + KZ3 * fz) / K3_sq_s
        uxh, uyh, uzh = fx - KX3 * kd, fy - KY3 * kd, fz - KZ3 * kd
        ux = sfft.irfftn(uxh, s=s3, axes=ax3, workers=1)
        uy = sfft.irfftn(uyh, s=s3, axes=ax3, workers=1)
        uz = sfft.irfftn(uzh, s=s3, axes=ax3, workers=1)
        u2 = ux * ux + uy * uy + uz * uz
        bx = sfft.rfftn(u2 * ux, axes=ax3, workers=1)
        by = sfft.rfftn(u2 * uy, axes=ax3, workers=1)
        bz = sfft.rfftn(u2 * uz, axes=ax3, workers=1)
        Em = 0.5 * (np.abs(uxh)**2 + np.abs(uyh)**2 + np.abs(uzh)**2) * rw3
        Dbm = np.real(np.conj(uxh) * bx + np.conj(uyh) * by + np.conj(uzh) * bz) * rw3
        v3 = sh3 < ns3
        Ek3 += np.bincount(sh3[v3], weights=Em[v3], minlength=ns3)
        Dbk3 += np.bincount(sh3[v3], weights=Dbm[v3], minlength=ns3)
        E3_tot += float(np.sum(Em))
    Ek3 /= 80.0; Dbk3 /= 80.0; E3_tot /= 80.0
    wick_3d_spec = float(np.sum(Dbk3[2:9]) / ((20.0 / 3.0) * E3_tot * np.sum(Ek3[2:9])))
    print(f"  Fourier-space Gaussian cubic dissipation ratio: 2D Db/(8*beta*E_tot*E) = {wick_2d_spec:.4f}, 3D Db/((20/3)*beta*E_tot*E) = {wick_3d_spec:.4f} (exact 1.0000)")
    assert abs(wick_2d_spec - 1.0) < 0.02 and abs(wick_3d_spec - 1.0) < 0.02

    # 1E. Bourgoin et al. (PRX 2020, arXiv:1911.05780) scale ratio & exact vector-extracted Fig. 4(d) audit
    bourgoin_scale_ratio = (25.0 / 5.0)**(4.0 / 3.0)
    bourgoin_Re_L = (0.6 / 0.2)**2
    print(f"  Bourgoin (PRX 2020) non-intermittent check: (L_E/2a)^(4/3)={bourgoin_scale_ratio:.2f} vs Re^L={bourgoin_Re_L:.2f}")
    assert abs(bourgoin_scale_ratio - 8.55) < 0.05

    r_b = np.array([5.140, 5.624, 6.217, 6.873, 7.598, 8.400, 9.286, 10.266,
                    11.349, 12.547, 13.870, 15.334, 16.952, 18.740, 20.718, 22.904, 25.320])
    sav_b = np.array([0.15002, 0.07325, 0.00322, -0.01812, -0.02255, -0.01401, -0.01757, -0.00926,
                      -0.00672, -0.00510, -0.00211, 0.00021, -0.00073, 0.00515, 0.00476, 0.00313, -0.00185])
    D_dish = 140.0
    x = r_b / D_dish
    p_dish = (2.0 / np.pi) * (np.arccos(x) - x * np.sqrt(1.0 - x**2))
    cum_flux = np.zeros_like(r_b)
    for i in range(1, len(r_b)):
        cum_flux[i] = cum_flux[i - 1] + 0.5 * (r_b[i] - r_b[i - 1]) * (
            r_b[i - 1] * p_dish[i - 1] * sav_b[i - 1] + r_b[i] * p_dish[i] * sav_b[i]
        )
    print(f"  Bourgoin Fig. 4(d) exact-vector p-KHM integral F(r)/(2*pi*p0): "
          f"6.22mm={cum_flux[2]:+.3f}, 8.40mm={cum_flux[5]:+.3f}, 9.29mm={cum_flux[6]:+.3f}, "
          f"10.27mm={cum_flux[7]:+.3f}, 16.95mm={cum_flux[12]:+.3f}")
    assert cum_flux[2] > 0.35 and cum_flux[6] > 0.02 and cum_flux[7] < 0.0
    print(f"  [Module 1 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 2: 2D CONTINUUM ACTIVE FLUID PDE SUITE + LAGRANGIAN TRACKING (N=128^2)
# =============================================================================
def _bilinear_vec2(fx_field, fy_field, pos, L):
    Ny, Nx = fx_field.shape
    fx = (pos[:, 0] / L) * Nx
    fy = (pos[:, 1] / L) * Ny
    ix0 = np.floor(fx).astype(int) % Nx
    iy0 = np.floor(fy).astype(int) % Ny
    ix1 = (ix0 + 1) % Nx
    iy1 = (iy0 + 1) % Ny
    dx = fx - np.floor(fx)
    dy = fy - np.floor(fy)
    w00 = (1.0 - dx) * (1.0 - dy)
    w01 = dx * (1.0 - dy)
    w10 = (1.0 - dx) * dy
    w11 = dx * dy
    out = np.empty_like(pos)
    out[:, 0] = w00 * fx_field[iy0, ix0] + w01 * fx_field[iy0, ix1] + w10 * fx_field[iy1, ix0] + w11 * fx_field[iy1, ix1]
    out[:, 1] = w00 * fy_field[iy0, ix0] + w01 * fy_field[iy0, ix1] + w10 * fy_field[iy1, ix0] + w11 * fy_field[iy1, ix1]
    return out


def _run_2d_pde_case(label, kw):
    t0 = time.time()
    mode = kw.get("mode", "ou_narrow")
    lam = kw.get("lam", 1.0)
    alpha = kw.get("alpha", 0.0)
    alpha_hypo = kw.get("alpha_hypo", 0.0)
    p_hypo = kw.get("p_hypo", 2)
    beta = kw.get("beta", 0.0)
    k_a = kw.get("k_a", 28.0)
    dk_a = kw.get("dk_a", 2.0)
    nu_lin = kw.get("nu_lin", 0.0)
    nu8_rate = kw.get("nu8_rate", 10.0)
    eps0 = kw.get("eps0", 1.2)
    tau_f = kw.get("tau_f", 0.015)
    dt = kw.get("dt", 0.0025)
    n_steps = kw.get("n_steps", 8000)
    transient = kw.get("transient", 3500)
    N = kw.get("N", 128)
    k_fit = kw.get("k_fit", (4, 18))
    st_list = kw.get("st_list", (0.0,))
    n_tracers = kw.get("n_tracers", 240)
    seed = kw.get("seed", 7)

    L = 2.0 * np.pi
    dx = L / N
    kx = 2.0 * np.pi * np.fft.rfftfreq(N, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    KX, KY = np.meshgrid(kx, ky)
    K2 = KX**2 + KY**2
    K = np.sqrt(K2)
    K2s = np.where(K2 > 0, K2, 1.0)
    kmax = (2.0 / 3.0) * (np.pi / dx)
    dealias = K <= kmax
    w_mult = np.full(len(kx), 2.0)
    w_mult[0] = 1.0
    if N % 2 == 0:
        w_mult[-1] = 1.0
    rw = w_mult[None, :] / (N**4)
    sh = np.floor(K + 0.5).astype(int)
    ns = int(kmax) + 1
    val_sh = sh < ns
    shv = sh[val_sh]

    nu8 = nu8_rate / (kmax**8)
    L_diss = np.where(dealias, -nu_lin * K2 - nu8 * (K2**4), 0.0)
    L_hypo = np.where(dealias & (K2 > 0), -alpha_hypo * (K2s**(-p_hypo)), 0.0)
    if mode == "ttsh":
        G0 = 0.02
        G2 = G0 / (2.0 * 18.0**2)
        sig_sh = np.where(dealias, G0 * K2 - G2 * (K2**2), 0.0)
        sig_sh[0, 0] = 0.0
        L_lin = np.where(dealias, sig_sh - alpha, 0.0)
        L_diss = np.where(dealias, -G2 * (K2**2), 0.0)
        L_hypo = np.zeros_like(K)
    else:
        sig_sh = np.zeros_like(K)
        L_lin = np.where(dealias, -alpha + L_hypo + L_diss, 0.0)
    L_lin[0, 0] = 0.0
    e1, e2, e3, phi1 = _if_ab3_coeffs(L_lin, dt, dealias)

    if mode == "ou_narrow":
        w_spec = np.where(dealias & (K >= k_a - dk_a) & (K <= k_a + dk_a) & (KX > 0) & (KX < np.max(kx)), 1.0, 0.0)
        sigma_f = np.sqrt((eps0 / (tau_f * np.sum(w_spec * rw))) * K2 * w_spec)
    elif mode == "ou_broad":
        K_safe = np.maximum(K, 1.0)
        w_spec = np.where(dealias & (K >= 3.0) & (K <= 24.0) & (KX > 0) & (KX < np.max(kx)), K_safe**(-1.5), 0.0)
        sigma_f = np.sqrt((eps0 / (tau_f * np.sum(w_spec * rw))) * K2 * w_spec)
    else:
        w_spec = None
        sigma_f = None

    if sigma_f is not None:
        fi_r, fi_c = np.where(w_spec > 0)
        sig_int = sigma_f[fi_r, fi_c] / np.sqrt(2.0)
        n_fi = len(fi_r)
    else:
        fi_r = fi_c = sig_int = None
        n_fi = 0

    rng = np.random.default_rng(seed)
    w_h = sfft.rfft2(rng.normal(0, 1.0, (N, N)), workers=1) * np.exp(-0.5 * ((K - 10.0) / 6.0)**2) * dealias
    w_h[0, 0] = 0.0
    fw_h = np.zeros_like(w_h)
    ou_decay = np.exp(-dt / tau_f)
    ou_noise = np.sqrt(1.0 - ou_decay**2)

    n_st = len(st_list)
    p_pos = [rng.uniform(0, L, size=(n_tracers, 2)) for _ in range(n_st)]
    p_vel = [np.zeros((n_tracers, 2)) for _ in range(n_st)]

    def rhs_and_u(wh, fwh):
        psi = wh / K2s
        psi[0, 0] = 0.0
        ux = sfft.irfft2(1j * KY * psi, (N, N), workers=1)
        uy = sfft.irfft2(-1j * KX * psi, (N, N), workers=1)
        r = fwh.copy()
        if lam != 0.0:
            ww = sfft.irfft2(wh, (N, N), workers=1)
            r -= lam * (1j * KX * sfft.rfft2(ux * ww, workers=1) + 1j * KY * sfft.rfft2(uy * ww, workers=1))
        if beta != 0.0:
            u2 = ux * ux + uy * uy
            r -= beta * (1j * KX * sfft.rfft2(u2 * uy, workers=1) - 1j * KY * sfft.rfft2(u2 * ux, workers=1))
        r *= dealias
        r[0, 0] = 0.0
        return r, ux, uy

    Ek_a = np.zeros(ns); Ik_a = np.zeros(ns); Dak_a = np.zeros(ns)
    Dhk_a = np.zeros(ns); Dbk_a = np.zeros(ns); Dnk_a = np.zeros(ns); Pik_a = np.zeros(ns)
    k1, k2 = k_fit
    r_lo, r_hi = np.pi / k2, np.pi / k1
    ri_lo = max(1, int(np.floor(r_lo / dx)))
    ri_hi = min(N // 2 - 1, int(np.ceil(r_hi / dx)))
    ri_list = np.arange(ri_lo, ri_hi + 1)
    r_lags = ri_list * dx
    n_rl = len(ri_list)
    s2p_a = np.zeros(n_rl); s3p_a = np.zeros(n_rl)
    s4p_a = np.zeros(n_rl); s5p_a = np.zeros(n_rl)
    s3t_a = np.zeros(n_rl); sav_a = np.zeros(n_rl)
    cnt = 0

    rec_every = 4
    n_rec = (n_steps - transient) // rec_every
    tr_pos = [np.zeros((n_rec, n_tracers, 2)) for _ in range(n_st)]
    tr_vel = [np.zeros((n_rec, n_tracers, 2)) for _ in range(n_st)]
    rec_i = 0

    r_curr, ux_curr, uy_curr = rhs_and_u(w_h, fw_h)
    r_prev1 = r_curr.copy()
    r_prev2 = r_curr.copy()
    for step in range(n_steps):
        if sigma_f is not None:
            fw_next = ou_decay * fw_h
            z = rng.normal(0.0, 1.0, size=(2, n_fi))
            fw_next[fi_r, fi_c] += ou_noise * sig_int * (z[0] + 1j * z[1])
        else:
            fw_next = fw_h

        if step < 2:
            # Integrating-factor Heun startup (2 steps)
            w_p = e1 * w_h + phi1 * r_curr
            r_p, _, _ = rhs_and_u(w_p, fw_next)
            w_new = e1 * (w_h + 0.5 * dt * r_curr) + 0.5 * dt * r_p
        else:
            # Integrating-factor 3rd-order Adams-Bashforth (IF-AB3; 1 eval/step, stable on imag axis)
            w_new = e1 * w_h + (dt / 12.0) * (23.0 * e1 * r_curr - 16.0 * e2 * r_prev1 + 5.0 * e3 * r_prev2)
        r_next, ux_next, uy_next = rhs_and_u(w_new, fw_next)

        if step >= transient - 500:
            for si, St in enumerate(st_list):
                u1 = _bilinear_vec2(ux_curr, uy_curr, p_pos[si], L)
                if St <= 0.0:
                    pp = (p_pos[si] + dt * u1) % L
                    u2 = _bilinear_vec2(ux_next, uy_next, pp, L)
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (u1 + u2)) % L
                    p_vel[si] = u1
                else:
                    a1 = (u1 - p_vel[si]) / St
                    pp = (p_pos[si] + dt * p_vel[si]) % L
                    vp = p_vel[si] + dt * a1
                    u2 = _bilinear_vec2(ux_next, uy_next, pp, L)
                    a2 = (u2 - vp) / St
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (p_vel[si] + vp)) % L
                    p_vel[si] = p_vel[si] + 0.5 * dt * (a1 + a2)

            if step >= transient and (step - transient) % rec_every == 0 and rec_i < n_rec:
                for si in range(n_st):
                    tr_pos[si][rec_i] = p_pos[si]
                    tr_vel[si][rec_i] = p_vel[si]
                rec_i += 1

        if step >= transient and (step - transient) % 35 == 0:
            psi = w_h / K2s; psi[0, 0] = 0.0
            uxh = 1j * KY * psi; uyh = -1j * KX * psi
            u2h = (np.abs(uxh)**2 + np.abs(uyh)**2) * rw
            E_m = 0.5 * u2h
            Da_m = alpha * u2h
            Dh_m = (-L_hypo) * u2h
            Dn_m = (-L_diss) * u2h
            I_m = (np.real(np.conj(psi) * fw_h) * rw) if sigma_f is not None else (sig_sh * u2h)

            if beta != 0.0:
                u2 = ux_curr * ux_curr + uy_curr * uy_curr
                bx = sfft.rfft2(beta * u2 * ux_curr, workers=1) * dealias
                by = sfft.rfft2(beta * u2 * uy_curr, workers=1) * dealias
                Db_m = np.real(np.conj(uxh) * bx + np.conj(uyh) * by) * rw
            else:
                Db_m = np.zeros_like(E_m)

            if lam != 0.0:
                if beta == 0.0:
                    adv_w = r_curr - fw_h
                else:
                    ww = sfft.irfft2(w_h, (N, N), workers=1)
                    adv_w = -lam * (1j * KX * sfft.rfft2(ux_curr * ww, workers=1) + 1j * KY * sfft.rfft2(uy_curr * ww, workers=1)) * dealias
                T_m = np.real(np.conj(psi) * adv_w) * rw
            else:
                T_m = np.zeros_like(E_m)

            Ek_a += np.bincount(shv, weights=E_m[val_sh], minlength=ns)
            Ik_a += np.bincount(shv, weights=I_m[val_sh], minlength=ns)
            Dak_a += np.bincount(shv, weights=Da_m[val_sh], minlength=ns)
            Dhk_a += np.bincount(shv, weights=Dh_m[val_sh], minlength=ns)
            Dbk_a += np.bincount(shv, weights=Db_m[val_sh], minlength=ns)
            Dnk_a += np.bincount(shv, weights=Dn_m[val_sh], minlength=ns)
            Pik_a += -np.cumsum(np.bincount(shv, weights=T_m[val_sh], minlength=ns))

            dt_w = L_lin * w_h + r_curr
            dt_psi = dt_w / K2s; dt_psi[0, 0] = 0.0
            dt_ux = sfft.irfft2(1j * KY * dt_psi, (N, N), workers=1)
            dt_uy = sfft.irfft2(-1j * KX * dt_psi, (N, N), workers=1)
            axL = dt_ux + ux_curr * sfft.irfft2(1j * KX * uxh, (N, N), workers=1) + uy_curr * sfft.irfft2(1j * KY * uxh, (N, N), workers=1)
            ayL = dt_uy + ux_curr * sfft.irfft2(1j * KX * uyh, (N, N), workers=1) + uy_curr * sfft.irfft2(1j * KY * uyh, (N, N), workers=1)

            for idx, ri in enumerate(ri_list):
                dux = np.roll(ux_curr, -ri, axis=1) - ux_curr
                duy = np.roll(uy_curr, -ri, axis=1) - uy_curr
                dax = np.roll(axL, -ri, axis=1) - axL
                day = np.roll(ayL, -ri, axis=1) - ayL
                dux2 = np.roll(ux_curr, -ri, axis=0) - ux_curr
                duy2 = np.roll(uy_curr, -ri, axis=0) - uy_curr
                dax2 = np.roll(axL, -ri, axis=0) - axL
                day2 = np.roll(ayL, -ri, axis=0) - ayL
                adux = np.abs(dux); aduy2 = np.abs(duy2)
                dux2_sq = dux * dux; duy2_sq = duy2 * duy2
                s2p_a[idx] += 0.5 * (np.mean(dux2_sq) + np.mean(duy2_sq))
                s3p_a[idx] += 0.5 * (np.mean(dux2_sq * adux) + np.mean(duy2_sq * aduy2))
                s4p_a[idx] += 0.5 * (np.mean(dux2_sq * dux2_sq) + np.mean(duy2_sq * duy2_sq))
                s5p_a[idx] += 0.5 * (np.mean(dux2_sq * dux2_sq * adux) + np.mean(duy2_sq * duy2_sq * aduy2))
                s3t_a[idx] += 0.5 * (np.mean(dux * (dux2_sq + duy * duy)) + np.mean(duy2 * (dux2 * dux2 + duy2_sq)))
                sav_a[idx] += 0.5 * (np.mean(dax * dux + day * duy) + np.mean(dax2 * dux2 + day2 * duy2))
            cnt += 1

        r_prev2 = r_prev1
        r_prev1 = r_curr
        w_h, fw_h = w_new, fw_next
        r_curr, ux_curr, uy_curr = r_next, ux_next, uy_next

    Ek = Ek_a / cnt; Ik = Ik_a / cnt; Dak = Dak_a / cnt
    Dhk = Dhk_a / cnt; Dbk = Dbk_a / cnt; Dnk = Dnk_a / cnt; Pik = Pik_a / cnt
    s2p, s3p, s4p, s5p, s3t, sav = s2p_a/cnt, s3p_a/cnt, s4p_a/cnt, s5p_a/cnt, s3t_a/cnt, sav_a/cnt

    kk = np.arange(ns)
    E_tot = float(np.sum(Ek)); u_rms = float(np.sqrt(2.0 * E_tot))
    L_E = float(np.pi * np.sum(Ek[1:] / kk[1:]) / (E_tot + 1e-30))
    sl_E = float(np.polyfit(np.log(kk[k1:k2+1]), np.log(Ek[k1:k2+1] + 1e-30), 1)[0])
    Pi_m = float(np.mean(Pik[k1:k2+1]))
    d_Pi = float(np.max(np.abs(Pik[k1:k2+1] - Pi_m)) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    I_leak = float(np.sum(np.abs(Ik[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Da_leak = float(np.sum(np.abs(Dak[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else np.inf
    Dh_leak = float(np.sum(np.abs(Dhk[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Db_leak = float(np.sum(np.abs(Dbk[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Dn_leak = float(np.sum(np.abs(Dnk[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Fr_b = float((2.0 * beta * u_rms**2) / (max(lam, 1e-9)**(2.0/3.0) * max(abs(Pi_m), 1e-12)**(1.0/3.0) * k1**(2.0/3.0))) if beta > 0 else 0.0
    # CORRECTED 2D Gaussian denominator: 2 * alpha_{beta,eff} * E(k) = 8 * beta * E_tot * E(k)
    Db_ratio = float(np.sum(Dbk[k1:k2+1]) / (8.0 * beta * E_tot * np.sum(Ek[k1:k2+1]) + 1e-30)) if beta > 0 else 0.0

    mr = (r_lags >= r_lo) & (r_lags <= r_hi) & (s2p > 0)
    z = [float(np.polyfit(np.log(r_lags[mr]), np.log(sn[mr]), 1)[0]) for sn in [s2p, s3p, s4p, s5p]]
    s3r = float(np.mean(s3t[mr] / r_lags[mr]))
    sav_m = float(np.mean(sav[mr]))
    pred_khm = (-2.0 * Pi_m / lam) if lam > 0 else 0.0

    dt_rec = dt * rec_every
    lagr_out = []
    for si, St in enumerate(st_list):
        pm = tr_pos[si][:rec_i]; vm = tr_vel[si][:rec_i]
        am = (vm[2:] - vm[:-2]) / (2.0 * dt_rec)
        vm = vm[1:-1]; pm = pm[1:-1]
        vx = vm[:, :, 0].ravel(); ax = am[:, :, 0].ravel()
        kv = float(np.mean(vx**4) / (np.mean(vx**2)**2 + 1e-30))
        ka = float(np.mean(ax**4) / (np.mean(ax**2)**2 + 1e-30))
        dp = np.diff(pm, axis=0); dp -= L * np.round(dp / L)
        pu = np.concatenate([np.zeros((1, pm.shape[1], 2)), np.cumsum(dp, axis=0)], axis=0)
        lags = [l for l in [1, 2, 5, 10, 20, 40, 80, 160, 320, 500] if l < len(pm) // 2]
        msd = [np.mean(np.sum((pu[l:] - pu[:-l])**2, axis=2)) for l in lags]
        msd_sl = float(np.polyfit(np.log(np.array(lags[-3:]) * dt_rec), np.log(msd[-3:]), 1)[0])

        def acf(arr):
            nfft = 1 << int(np.ceil(np.log2(2 * arr.shape[0])))
            F = sfft.rfft(arr, n=nfft, axis=0, workers=1)
            ac = sfft.irfft(F * np.conj(F), n=nfft, axis=0, workers=1)[:arr.shape[0]]
            ac = np.mean(ac / np.arange(arr.shape[0], 0, -1)[:, None, None], axis=(1, 2))
            return ac / (ac[0] + 1e-30)

        Rvv = acf(vm); Raa = acf(am)
        ml = min(len(Rvv) // 3, int(15.0 / dt_rec))
        tl = np.arange(ml) * dt_rec
        zv = np.where(Rvv[:ml] <= 0)[0]
        T_L = float(np.trapezoid(Rvv[:zv[0]+1], tl[:zv[0]+1])) if len(zv) > 0 else float(np.trapezoid(Rvv[:ml], tl))
        za = np.where(Raa[:ml] <= 0)[0]
        tau_eta = float(np.trapezoid(Raa[:za[0]+1], tl[:za[0]+1])) if len(za) > 0 else float(np.trapezoid(Raa[:ml], tl))
        Re_L = float((T_L / max(tau_eta, 1e-9))**2)
        Re_E_inv = float((L_E / (np.pi / k_a))**(4.0 / 3.0))

        pz2 = np.nan
        if St > 0.0:
            nb = 24; re = np.linspace(0, L/2, nb+1); rc = 0.5*(re[:-1]+re[1:]); drb = re[1]-re[0]
            cc = np.zeros(nb); ss = np.zeros(nb)
            ii, jj = np.triu_indices(pm.shape[1], k=1)
            for t in range(0, len(pm), max(1, len(pm)//60)):
                dr = pm[t, ii] - pm[t, jj]; dr -= L * np.round(dr / L)
                rr = np.sqrt(dr[:, 0]**2 + dr[:, 1]**2)
                val = (rr > 1e-9) & (rr < L/2)
                rr = rr[val]; rh = dr[val] / rr[:, None]
                dv = vm[t, ii[val]] - vm[t, jj[val]]
                dvp = dv[:, 0]*rh[:, 0] + dv[:, 1]*rh[:, 1]
                bb = np.clip(np.floor(rr / drb).astype(int), 0, nb-1)
                np.add.at(cc, bb, 1); np.add.at(ss, bb, dvp**2)
            s2p_p = np.where(cc > 30, ss / np.maximum(cc, 1), np.nan)
            mfp = (rc >= r_lo) & (rc <= r_hi) & np.isfinite(s2p_p) & (s2p_p > 0)
            if np.sum(mfp) >= 3:
                pz2 = float(np.polyfit(np.log(rc[mfp]), np.log(s2p_p[mfp]), 1)[0])
        lagr_out.append(dict(St=St, kv=kv, ka=ka, msd_sl=msd_sl, T_L=T_L, tau_eta=tau_eta,
                             Re_L=Re_L, Re_E_inv=Re_E_inv, pz2=pz2))

    return dict(label=label, elapsed=time.time()-t0, u_rms=u_rms, L_E=L_E,
                I_tot=float(np.sum(Ik)), Da_tot=float(np.sum(Dak)), Db_tot=float(np.sum(Dbk)), Dn_tot=float(np.sum(Dnk)),
                sl_E=sl_E, Pi_m=Pi_m, d_Pi=d_Pi, I_leak=I_leak, Da_leak=Da_leak, Dh_leak=Dh_leak,
                Db_leak=Db_leak, Dn_leak=Dn_leak, Fr_b=Fr_b, Db_ratio=Db_ratio,
                z=z, s3r=s3r, sav_m=sav_m, pred_khm=pred_khm, lagr=lagr_out)


def verify_module2():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 2: 2D Continuum Active Fluid PDE Suite + Lagrangian Tracking (N=128^2)")
    print("=" * 78)
    jobs = [
        ("2D-K41", dict(mode="ou_narrow", lam=1.0, alpha=0.0, alpha_hypo=1.2, p_hypo=2, beta=0.0,
                        k_a=28.0, dk_a=2.0, nu_lin=0.0, nu8_rate=10.0, eps0=1.2,
                        dt=0.0025, n_steps=8000, transient=3500, k_fit=(4, 18), st_list=(0.0, 0.15, 0.8))),
        ("2D-LinearAlpha", dict(mode="ou_narrow", lam=1.0, alpha=0.06, alpha_hypo=0.0, beta=0.0,
                                k_a=24.0, dk_a=1.5, nu_lin=1e-4, nu8_rate=25.0, eps0=1.2,
                                dt=0.0025, n_steps=7500, transient=3500, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-CubicBeta", dict(mode="ou_narrow", lam=1.0, alpha=0.01, alpha_hypo=0.0, beta=0.15,
                              k_a=24.0, dk_a=1.5, nu_lin=1e-4, nu8_rate=25.0, eps0=1.2,
                              dt=0.0025, n_steps=6500, transient=3000, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-TTSH", dict(mode="ttsh", lam=3.5, alpha=-1.0, alpha_hypo=0.0, beta=0.5,
                         k_a=18.0, dt=0.0008, n_steps=7000, transient=3500, k_fit=(3, 14), st_list=(0.0,))),
        ("2D-BroadKernel", dict(mode="ou_broad", lam=1.0, alpha=0.06, alpha_hypo=0.0, beta=0.0,
                                k_a=24.0, nu_lin=1e-4, nu8_rate=25.0, eps0=1.2,
                                dt=0.0015, n_steps=6500, transient=3000, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-Stokes", dict(mode="ou_narrow", lam=0.0, alpha=0.06, alpha_hypo=0.0, beta=0.0,
                           k_a=24.0, dk_a=1.5, nu_lin=1e-4, nu8_rate=25.0, eps0=1.2,
                           dt=0.0025, n_steps=4000, transient=2000, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-Galilean2", dict(mode="ou_narrow", lam=2.0, alpha=0.0, alpha_hypo=1.2, p_hypo=2, beta=0.0,
                              k_a=28.0, dk_a=2.0, nu_lin=0.0, nu8_rate=10.0, eps0=1.2,
                              dt=0.0012, n_steps=8000, transient=3500, k_fit=(4, 18), st_list=(0.0,))),
    ]
    results = {}
    for name, kw in jobs:
        r = _run_2d_pde_case(name, kw)
        results[name] = r
        zr = [round(x / r["z"][0], 3) for x in r["z"]] if abs(r["z"][0]) > 0.05 else [np.nan]*4
        da_str = f"{r['Da_leak']:.2f}" if np.isfinite(r["Da_leak"]) else "inf"
        dbr_s = f", Db_ratio={r['Db_ratio']:.3f}" if r["Db_ratio"] > 0 else ""
        print(f"  {name:14s} ({r['elapsed']:.1f}s): u={r['u_rms']:.3f}, E_sl={r['sl_E']:+.3f}, Pi={r['Pi_m']:+.3f}, dPi={r['d_Pi']:.3f}, "
              f"leaks(I/Da/Dh/Db/Dn)={r['I_leak']:.2f}/{da_str}/{r['Dh_leak']:.3f}/{r['Db_leak']:.2f}/{r['Dn_leak']:.3f}, Fr_b={r['Fr_b']:.2f}{dbr_s}")
        print(f"    Eul zeta_2..5={[round(x,3) for x in r['z']]} (ratios={zr}), <S3/r>={r['s3r']:+.3f}, <Sav>={r['sav_m']:+.3f} (pred={r['pred_khm']:+.3f})")
        for lg in r["lagr"]:
            ex = f", p_zeta2={lg['pz2']:.3f}" if lg["St"] > 0 else f", ReE_inv={lg['Re_E_inv']:.1f}"
            print(f"    Lagr(St={lg['St']:.2f}): kv={lg['kv']:.2f}, ka={lg['ka']:.2f}, MSD_sl={lg['msd_sl']:.2f}, T_L={lg['T_L']:.3f}, tau_eta={lg['tau_eta']:.3f}, Re_L={lg['Re_L']:.1f}{ex}")

    r_k41 = results["2D-K41"]
    assert -1.95 <= r_k41["sl_E"] <= -1.50
    assert r_k41["Pi_m"] < -0.25 and r_k41["d_Pi"] <= 0.20
    assert r_k41["I_leak"] <= 0.01 and r_k41["Da_leak"] <= 0.01 and r_k41["Dh_leak"] <= 0.20 and r_k41["Dn_leak"] <= 0.20
    assert abs(r_k41["z"][1] / r_k41["z"][0] - 1.5) < 0.05
    assert abs(r_k41["z"][2] / r_k41["z"][0] - 2.0) < 0.05
    assert abs(r_k41["z"][3] / r_k41["z"][0] - 2.5) < 0.06
    assert abs(r_k41["s3r"] - r_k41["pred_khm"]) / abs(r_k41["pred_khm"]) < 0.25
    assert abs(r_k41["sav_m"] - r_k41["pred_khm"]) / abs(r_k41["pred_khm"]) < 0.25
    assert r_k41["lagr"][2]["pz2"] < 0.45 * r_k41["z"][0]

    r_la = results["2D-LinearAlpha"]
    assert r_la["Da_leak"] > 0.25

    r_cb = results["2D-CubicBeta"]
    assert r_cb["d_Pi"] > 0.65 and r_cb["sl_E"] > -0.5 and r_cb["Db_leak"] > 1.0
    assert 0.75 < r_cb["Db_ratio"] < 1.15

    r_ttsh = results["2D-TTSH"]
    assert r_ttsh["d_Pi"] > 0.50 and r_ttsh["Db_tot"] > 2.0
    assert 0.85 < r_ttsh["Db_ratio"] < 1.15
    assert r_ttsh["lagr"][0]["Re_L"] > 3.0 * r_ttsh["lagr"][0]["Re_E_inv"]

    r_br = results["2D-BroadKernel"]
    assert r_br["I_leak"] > 1.5 and r_br["d_Pi"] > 0.7 and r_br["sl_E"] < -2.0

    r_st = results["2D-Stokes"]
    assert abs(r_st["Pi_m"]) < 1e-12 and abs(r_st["z"][0]) < 0.1

    r_g2 = results["2D-Galilean2"]
    assert r_g2["d_Pi"] <= 0.20 and r_g2["Dh_leak"] <= 0.20 and r_g2["Dn_leak"] <= 0.20
    assert -1.90 < r_g2["sl_E"] < -1.45
    assert abs(r_g2["s3r"] - r_g2["pred_khm"]) / abs(r_g2["pred_khm"]) < 0.25
    assert abs(r_g2["sav_m"] - r_g2["pred_khm"]) / abs(r_g2["pred_khm"]) < 0.25
    assert r_g2["lagr"][0]["tau_eta"] < 0.70 * r_k41["lagr"][0]["tau_eta"]
    assert r_g2["lagr"][0]["Re_L"] > 1.8 * r_k41["lagr"][0]["Re_L"]

    print(f"  [Module 2 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 3: 3D ACTIVE NAVIER-STOKES DIRECT CASCADE + 3D LAGRANGIAN TRACKING
# =============================================================================
def _trilinear_vec3(ux, uy, uz, pos, L):
    N = ux.shape[0]
    fx = (pos[:, 0] / L) * N
    fy = (pos[:, 1] / L) * N
    fz = (pos[:, 2] / L) * N
    ix0 = np.floor(fx).astype(int) % N
    iy0 = np.floor(fy).astype(int) % N
    iz0 = np.floor(fz).astype(int) % N
    ix1 = (ix0 + 1) % N
    iy1 = (iy0 + 1) % N
    iz1 = (iz0 + 1) % N
    wx = fx - np.floor(fx); wy = fy - np.floor(fy); wz = fz - np.floor(fz)
    omx = 1.0 - wx; omy = 1.0 - wy; omz = 1.0 - wz
    w000 = omx * omy * omz; w001 = omx * omy * wz
    w010 = omx * wy * omz;  w011 = omx * wy * wz
    w100 = wx * omy * omz;  w101 = wx * omy * wz
    w110 = wx * wy * omz;   w111 = wx * wy * wz
    out = np.empty_like(pos)
    for col, fld in enumerate((ux, uy, uz)):
        out[:, col] = (w000 * fld[ix0, iy0, iz0] + w001 * fld[ix0, iy0, iz1] +
                       w010 * fld[ix0, iy1, iz0] + w011 * fld[ix0, iy1, iz1] +
                       w100 * fld[ix1, iy0, iz0] + w101 * fld[ix1, iy0, iz1] +
                       w110 * fld[ix1, iy1, iz0] + w111 * fld[ix1, iy1, iz1])
    return out


def _run_3d_case(label, kw):
    t0 = time.time()
    mode = kw.get("mode", "narrow")
    N = kw.get("N", 48)
    m_hyp = kw.get("m_hyp", 1)
    nu = kw.get("nu", 0.007)
    nu_rate = kw.get("nu_rate", 0.0)
    beta = kw.get("beta", 0.0)
    eps0 = kw.get("eps0", 0.55)
    tau_f = kw.get("tau_f", 0.03)
    dt = kw.get("dt", 0.006)
    n_steps = kw.get("n_steps", 850)
    transient = kw.get("transient", 350)
    k_fit = kw.get("k_fit", (3, 9))
    st_list = kw.get("st_list", ())
    n_tracers = kw.get("n_tracers", 160)
    seed = kw.get("seed", 11)

    L = 2.0 * np.pi; dx = L / N
    kf = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    kr = 2.0 * np.pi * np.fft.rfftfreq(N, d=dx)
    KX, KY, KZ = np.meshgrid(kf, kf, kr, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2; K = np.sqrt(K2); K2s = np.where(K2 > 0, K2, 1.0)
    kmax = (2.0 / 3.0) * (np.pi / dx); dealias = K <= kmax
    w = np.full(len(kr), 2.0); w[0] = 1.0
    if N % 2 == 0:
        w[-1] = 1.0
    rw = w[None, None, :] / (N**6)
    sh = np.floor(K + 0.5).astype(int); ns = int(kmax) + 1
    val_sh = sh < ns; shv = sh[val_sh]
    full_w = np.broadcast_to(w[None, None, :], K.shape)
    shell_modes = np.bincount(shv, weights=full_w[val_sh], minlength=ns)

    if nu_rate > 0.0:
        nu_m = nu_rate / (kmax**(2 * m_hyp))
        L_diss = np.where(dealias, -nu_m * (K2**m_hyp), 0.0)
    else:
        L_diss = np.where(dealias, -nu * K2, 0.0)
    L_diss[0, 0, 0] = 0.0
    e1, e2, e3, phi1 = _if_ab3_coeffs(L_diss, dt, dealias)

    # Isotropic upper-half-space forcing including KZ==0 with exact Hermitian conjugate pairs
    upper = (KZ > 0) | ((KZ == 0) & ((KY > 0) | ((KY == 0) & (KX > 0))))
    if mode == "narrow":
        w_spec = np.where(dealias & (K >= 0.8) & (K <= 2.05) & upper & (KZ < np.max(kr)), 1.0, 0.0)
    else:
        K_safe = np.maximum(K, 1.0)
        w_spec = np.where(dealias & (K >= 1.0) & (K <= 13.0) & upper & (KZ < np.max(kr)), K_safe**(-2.2), 0.0)
    fi = np.where(w_spec > 0)
    nf_m = len(fi[0])
    c_norm = np.sqrt(eps0 / (4.0 * tau_f * float(np.sum(w_spec[fi])) / (N**6)))
    sig_fi = c_norm * np.sqrt(w_spec[fi]) / np.sqrt(2.0)
    is_z0 = (fi[2] == 0)
    z0_i = fi[0][is_z0]; z0_j = fi[1][is_z0]
    z0_ic = (-z0_i) % N; z0_jc = (-z0_j) % N

    def proj(fx, fy, fz):
        kd = (KX * fx + KY * fy + KZ * fz) / K2s
        px = (fx - KX * kd) * dealias; py = (fy - KY * kd) * dealias; pz = (fz - KZ * kd) * dealias
        px[0, 0, 0] = 0.0; py[0, 0, 0] = 0.0; pz[0, 0, 0] = 0.0
        return px, py, pz

    rng = np.random.default_rng(seed)
    ax3 = (0, 1, 2); s3 = (N, N, N)
    K_safe = np.maximum(K, 1.0)
    amp0 = np.where(dealias & (K >= 1.0) & (K <= 11.0), (K_safe**(-11.0 / 6.0)) * np.exp(-0.5 * (K / 9.0)**2), 0.0)
    uxh, uyh, uzh = proj(
        sfft.rfftn(rng.normal(0, 1.0, s3), axes=ax3, workers=1) * amp0,
        sfft.rfftn(rng.normal(0, 1.0, s3), axes=ax3, workers=1) * amp0,
        sfft.rfftn(rng.normal(0, 1.0, s3), axes=ax3, workers=1) * amp0,
    )
    E0 = 0.5 * float(np.sum((np.abs(uxh)**2 + np.abs(uyh)**2 + np.abs(uzh)**2) * rw))
    sc = np.sqrt(1.5 / max(E0, 1e-30))
    uxh *= sc; uyh *= sc; uzh *= sc
    fxh = np.zeros_like(uxh); fyh = np.zeros_like(uyh); fzh = np.zeros_like(uzh)
    dec = np.exp(-dt / tau_f); noi = np.sqrt(1.0 - dec**2)

    n_st = len(st_list)
    p_pos = [rng.uniform(0, L, size=(n_tracers, 3)) for _ in range(n_st)]
    p_vel = [np.zeros((n_tracers, 3)) for _ in range(n_st)]
    rec_every = 2
    n_rec = (n_steps - transient) // rec_every if n_st > 0 else 0
    tr_pos = [np.zeros((n_rec, n_tracers, 3)) for _ in range(n_st)]
    tr_vel = [np.zeros((n_rec, n_tracers, 3)) for _ in range(n_st)]
    rec_i = 0

    def nl(ux_h, uy_h, uz_h, fx_h, fy_h, fz_h):
        ux = sfft.irfftn(ux_h, s=s3, axes=ax3, workers=1)
        uy = sfft.irfftn(uy_h, s=s3, axes=ax3, workers=1)
        uz = sfft.irfftn(uz_h, s=s3, axes=ax3, workers=1)
        wx = sfft.irfftn(1j * (KY * uz_h - KZ * uy_h), s=s3, axes=ax3, workers=1)
        wy = sfft.irfftn(1j * (KZ * ux_h - KX * uz_h), s=s3, axes=ax3, workers=1)
        wz = sfft.irfftn(1j * (KX * uy_h - KY * ux_h), s=s3, axes=ax3, workers=1)
        nx = sfft.rfftn(uy * wz - uz * wy, axes=ax3, workers=1) + fx_h
        ny = sfft.rfftn(uz * wx - ux * wz, axes=ax3, workers=1) + fy_h
        nz = sfft.rfftn(ux * wy - uy * wx, axes=ax3, workers=1) + fz_h
        if beta != 0.0:
            u2 = ux * ux + uy * uy + uz * uz
            nx -= beta * sfft.rfftn(u2 * ux, axes=ax3, workers=1)
            ny -= beta * sfft.rfftn(u2 * uy, axes=ax3, workers=1)
            nz -= beta * sfft.rfftn(u2 * uz, axes=ax3, workers=1)
        return proj(nx, ny, nz), (ux, uy, uz, wx, wy, wz)

    acc_E = np.zeros(ns); acc_I = np.zeros(ns); acc_Db = np.zeros(ns)
    acc_Dn = np.zeros(ns); acc_Pi = np.zeros(ns)
    k1, k2 = k_fit
    r_lo, r_hi = np.pi / k2, np.pi / k1
    ri_lo = max(1, int(np.floor(r_lo / dx)))
    ri_hi = min(N // 2 - 1, int(np.ceil(r_hi / dx)))
    ri_list = np.arange(ri_lo, ri_hi + 1)
    r_lags = ri_list * dx
    n_rl = len(ri_list)
    acc_s2p = np.zeros(n_rl); acc_s3tot = np.zeros(n_rl); acc_sav = np.zeros(n_rl)
    cnt = 0

    (r1x, r1y, r1z), (ux_c, uy_c, uz_c, wx_c, wy_c, wz_c) = nl(uxh, uyh, uzh, fxh, fyh, fzh)
    rp1x, rp1y, rp1z = r1x.copy(), r1y.copy(), r1z.copy()
    rp2x, rp2y, rp2z = r1x.copy(), r1y.copy(), r1z.copy()
    for step in range(n_steps):
        fxn = dec * fxh; fyn = dec * fyh; fzn = dec * fzh
        z = rng.normal(0.0, 1.0, size=(6, nf_m))
        fxn[fi] += noi * sig_fi * (z[0] + 1j * z[1])
        fyn[fi] += noi * sig_fi * (z[2] + 1j * z[3])
        fzn[fi] += noi * sig_fi * (z[4] + 1j * z[5])
        kd_f = (KX[fi] * fxn[fi] + KY[fi] * fyn[fi] + KZ[fi] * fzn[fi]) / K2s[fi]
        fxn[fi] -= KX[fi] * kd_f; fyn[fi] -= KY[fi] * kd_f; fzn[fi] -= KZ[fi] * kd_f
        if len(z0_i) > 0:
            fxn[z0_ic, z0_jc, 0] = np.conj(fxn[z0_i, z0_j, 0])
            fyn[z0_ic, z0_jc, 0] = np.conj(fyn[z0_i, z0_j, 0])
            fzn[z0_ic, z0_jc, 0] = np.conj(fzn[z0_i, z0_j, 0])

        if step < 2:
            uxp = e1 * uxh + phi1 * r1x; uyp = e1 * uyh + phi1 * r1y; uzp = e1 * uzh + phi1 * r1z
            (rpx, rpy, rpz), _ = nl(uxp, uyp, uzp, fxn, fyn, fzn)
            uxn = e1 * (uxh + 0.5 * dt * r1x) + 0.5 * dt * rpx
            uyn = e1 * (uyh + 0.5 * dt * r1y) + 0.5 * dt * rpy
            uzn = e1 * (uzh + 0.5 * dt * r1z) + 0.5 * dt * rpz
        else:
            uxn = e1 * uxh + (dt / 12.0) * (23.0 * e1 * r1x - 16.0 * e2 * rp1x + 5.0 * e3 * rp2x)
            uyn = e1 * uyh + (dt / 12.0) * (23.0 * e1 * r1y - 16.0 * e2 * rp1y + 5.0 * e3 * rp2y)
            uzn = e1 * uzh + (dt / 12.0) * (23.0 * e1 * r1z - 16.0 * e2 * rp1z + 5.0 * e3 * rp2z)
        (rn_x, rn_y, rn_z), (ux_n, uy_n, uz_n, wx_n, wy_n, wz_n) = nl(uxn, uyn, uzn, fxn, fyn, fzn)

        if n_st > 0 and step >= transient - 120:
            for si, St in enumerate(st_list):
                u1 = _trilinear_vec3(ux_c, uy_c, uz_c, p_pos[si], L)
                if St <= 0.0:
                    pp = (p_pos[si] + dt * u1) % L
                    u2 = _trilinear_vec3(ux_n, uy_n, uz_n, pp, L)
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (u1 + u2)) % L
                    p_vel[si] = u1
                else:
                    a1 = (u1 - p_vel[si]) / St
                    pp = (p_pos[si] + dt * p_vel[si]) % L
                    vp = p_vel[si] + dt * a1
                    u2 = _trilinear_vec3(ux_n, uy_n, uz_n, pp, L)
                    a2 = (u2 - vp) / St
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (p_vel[si] + vp)) % L
                    p_vel[si] = p_vel[si] + 0.5 * dt * (a1 + a2)
            if step >= transient and (step - transient) % rec_every == 0 and rec_i < n_rec:
                for si in range(n_st):
                    tr_pos[si][rec_i] = p_pos[si]
                    tr_vel[si][rec_i] = p_vel[si]
                rec_i += 1

        if step >= transient and (step - transient) % 15 == 0:
            u2h = (np.abs(uxh)**2 + np.abs(uyh)**2 + np.abs(uzh)**2) * rw
            E_m = 0.5 * u2h
            I_m = np.real(np.conj(uxh) * fxh + np.conj(uyh) * fyh + np.conj(uzh) * fzh) * rw
            Dn_m = (-L_diss) * u2h
            if beta != 0.0:
                u2 = ux_c * ux_c + uy_c * uy_c + uz_c * uz_c
                bx, by, bz = proj(sfft.rfftn(beta * u2 * ux_c, axes=ax3, workers=1),
                                  sfft.rfftn(beta * u2 * uy_c, axes=ax3, workers=1),
                                  sfft.rfftn(beta * u2 * uz_c, axes=ax3, workers=1))
                Db_m = np.real(np.conj(uxh) * bx + np.conj(uyh) * by + np.conj(uzh) * bz) * rw
                ax_h, ay_h, az_h = r1x - fxh + bx, r1y - fyh + by, r1z - fzh + bz
            else:
                Db_m = np.zeros_like(E_m)
                ax_h, ay_h, az_h = r1x - fxh, r1y - fyh, r1z - fzh
            T_m = np.real(np.conj(uxh) * ax_h + np.conj(uyh) * ay_h + np.conj(uzh) * az_h) * rw

            acc_E += np.bincount(shv, weights=E_m[val_sh], minlength=ns)
            acc_I += np.bincount(shv, weights=I_m[val_sh], minlength=ns)
            acc_Db += np.bincount(shv, weights=Db_m[val_sh], minlength=ns)
            acc_Dn += np.bincount(shv, weights=Dn_m[val_sh], minlength=ns)
            acc_Pi += -np.cumsum(np.bincount(shv, weights=T_m[val_sh], minlength=ns))

            dt_ux = sfft.irfftn(L_diss * uxh + r1x, s=s3, axes=ax3, workers=1)
            dt_uy = sfft.irfftn(L_diss * uyh + r1y, s=s3, axes=ax3, workers=1)
            dt_uz = sfft.irfftn(L_diss * uzh + r1z, s=s3, axes=ax3, workers=1)
            uhalf = sfft.rfftn(0.5 * (ux_c**2 + uy_c**2 + uz_c**2), axes=ax3, workers=1) * dealias
            axL = dt_ux - (uy_c * wz_c - uz_c * wy_c) + sfft.irfftn(1j * KX * uhalf, s=s3, axes=ax3, workers=1)
            ayL = dt_uy - (uz_c * wx_c - ux_c * wz_c) + sfft.irfftn(1j * KY * uhalf, s=s3, axes=ax3, workers=1)
            azL = dt_uz - (ux_c * wy_c - uy_c * wx_c) + sfft.irfftn(1j * KZ * uhalf, s=s3, axes=ax3, workers=1)
            for idx, ri in enumerate(ri_list):
                # Average over all 3 orthogonal axes (x, y, z) for lower statistical variance
                s2_loc = 0.0; s3_loc = 0.0; sav_loc = 0.0
                for axis, long_idx in ((0, 0), (1, 1), (2, 2)):
                    dux = np.roll(ux_c, -ri, axis=axis) - ux_c
                    duy = np.roll(uy_c, -ri, axis=axis) - uy_c
                    duz = np.roll(uz_c, -ri, axis=axis) - uz_c
                    dax = np.roll(axL, -ri, axis=axis) - axL
                    day = np.roll(ayL, -ri, axis=axis) - ayL
                    daz = np.roll(azL, -ri, axis=axis) - azL
                    du_l = dux if long_idx == 0 else (duy if long_idx == 1 else duz)
                    s2_loc += np.mean(du_l * du_l)
                    s3_loc += np.mean(du_l * (dux * dux + duy * duy + duz * duz))
                    sav_loc += np.mean(dax * dux + day * duy + daz * duz)
                acc_s2p[idx] += s2_loc / 3.0
                acc_s3tot[idx] += s3_loc / 3.0
                acc_sav[idx] += sav_loc / 3.0
            cnt += 1

        rp2x, rp2y, rp2z = rp1x, rp1y, rp1z
        rp1x, rp1y, rp1z = r1x, r1y, r1z
        uxh, uyh, uzh = uxn, uyn, uzn
        fxh, fyh, fzh = fxn, fyn, fzn
        r1x, r1y, r1z = rn_x, rn_y, rn_z
        ux_c, uy_c, uz_c, wx_c, wy_c, wz_c = ux_n, uy_n, uz_n, wx_n, wy_n, wz_n

    Ek = acc_E / cnt; Ik = acc_I / cnt; Dbk = acc_Db / cnt; Dnk = acc_Dn / cnt; Pik = acc_Pi / cnt
    kk = np.arange(ns)
    E_tot = float(np.sum(Ek)); u_rms = float(np.sqrt(2.0 * E_tot))
    cont_modes = 4.0 * np.pi * (kk**2 + 1.0 / 12.0)
    Ek_iso = np.where(shell_modes > 0, Ek * cont_modes / np.maximum(shell_modes, 1.0), 0.0)
    sl_E = float(np.polyfit(np.log(kk[k1:k2+1]), np.log(Ek[k1:k2+1] + 1e-30), 1)[0])
    sl_E_iso = float(np.polyfit(np.log(kk[k1:k2+1]), np.log(Ek_iso[k1:k2+1] + 1e-30), 1)[0])
    sl_E_iso49 = float(np.polyfit(np.log(kk[4:k2+1]), np.log(Ek_iso[4:k2+1] + 1e-30), 1)[0]) if k2 >= 6 else sl_E_iso
    Pi_m = float(np.mean(Pik[k1:k2+1]))
    d_Pi = float(np.max(np.abs(Pik[k1:k2+1] - Pi_m)) / (abs(Pi_m) + 1e-30))
    I_leak = float(np.sum(np.abs(Ik[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    Db_leak = float(np.sum(np.abs(Dbk[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    Dn_leak = float(np.sum(np.abs(Dnk[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    Db_ratio_3d = float(np.sum(Dbk[k1:k2+1]) / ((20.0 / 3.0) * beta * E_tot * np.sum(Ek[k1:k2+1]) + 1e-30)) if beta > 0 else 0.0

    s2p = acc_s2p / cnt; s3t = acc_s3tot / cnt; sav = acc_sav / cnt
    mr = (r_lags >= r_lo) & (r_lags <= r_hi) & (s2p > 0)
    z2_eul = float(np.polyfit(np.log(r_lags[mr]), np.log(s2p[mr]), 1)[0])
    s3r = float(np.mean(s3t[mr] / r_lags[mr]))
    sav_m = float(np.mean(sav[mr]))

    lagr_out = []
    if n_st > 0:
        dt_rec = dt * rec_every
        for si, St in enumerate(st_list):
            pm = tr_pos[si][:rec_i]; vm = tr_vel[si][:rec_i]
            am = (vm[2:] - vm[:-2]) / (2.0 * dt_rec)
            vm = vm[1:-1]; pm = pm[1:-1]
            vx = vm[:, :, 0].ravel(); ax = am[:, :, 0].ravel()
            kv = float(np.mean(vx**4) / (np.mean(vx**2)**2 + 1e-30))
            ka = float(np.mean(ax**4) / (np.mean(ax**2)**2 + 1e-30))
            dp = np.diff(pm, axis=0); dp -= L * np.round(dp / L)
            pu = np.concatenate([np.zeros((1, pm.shape[1], 3)), np.cumsum(dp, axis=0)], axis=0)
            lags = [l for l in [1, 2, 5, 10, 20, 40, 80, 140, 200, 260, 320] if l < len(pm) // 2]
            msd = [np.mean(np.sum((pu[l:] - pu[:-l])**2, axis=2)) for l in lags]
            msd_sl = float(np.polyfit(np.log(np.array(lags[-3:]) * dt_rec), np.log(msd[-3:]), 1)[0])

            def acf(arr):
                nfft = 1 << int(np.ceil(np.log2(2 * arr.shape[0])))
                F = sfft.rfft(arr, n=nfft, axis=0, workers=1)
                ac = sfft.irfft(F * np.conj(F), n=nfft, axis=0, workers=1)[:arr.shape[0]]
                ac = np.mean(ac / np.arange(arr.shape[0], 0, -1)[:, None, None], axis=(1, 2))
                return ac / (ac[0] + 1e-30)

            Rvv = acf(vm); Raa = acf(am)
            ml = min(len(Rvv) // 2, int(10.0 / dt_rec)); tl = np.arange(ml) * dt_rec
            zv = np.where(Rvv[:ml] <= 0)[0]
            T_L = float(np.trapezoid(Rvv[:zv[0]+1], tl[:zv[0]+1])) if len(zv) > 0 else float(np.trapezoid(Rvv[:ml], tl))
            za = np.where(Raa[:ml] <= 0)[0]
            tau_eta = float(np.trapezoid(Raa[:za[0]+1], tl[:za[0]+1])) if len(za) > 0 else float(np.trapezoid(Raa[:ml], tl))
            Re_L = float((T_L / max(tau_eta, 1e-9))**2)

            nb = 20; re = np.linspace(0, L/2, nb+1); rc = 0.5*(re[:-1]+re[1:]); drb = re[1]-re[0]
            cc = np.zeros(nb); ss = np.zeros(nb); ii, jj = np.triu_indices(pm.shape[1], k=1)
            for t in range(0, len(pm), max(1, len(pm)//45)):
                dr = pm[t, ii] - pm[t, jj]; dr -= L * np.round(dr / L)
                rr = np.sqrt(np.sum(dr**2, axis=1))
                val = (rr > 1e-9) & (rr < L/2)
                rr = rr[val]; rh = dr[val] / rr[:, None]
                dv = vm[t, ii[val]] - vm[t, jj[val]]
                dvp = np.sum(dv * rh, axis=1)
                bb = np.clip(np.floor(rr / drb).astype(int), 0, nb-1)
                np.add.at(cc, bb, 1); np.add.at(ss, bb, dvp**2)
            s2p_p = np.where(cc > 20, ss / np.maximum(cc, 1), np.nan)
            mfp = (rc >= r_lo) & (rc <= r_hi) & np.isfinite(s2p_p) & (s2p_p > 0)
            pz2 = float(np.polyfit(np.log(rc[mfp]), np.log(s2p_p[mfp]), 1)[0]) if np.sum(mfp) >= 3 else np.nan
            lagr_out.append(dict(St=St, kv=kv, ka=ka, msd_sl=msd_sl, T_L=T_L, tau_eta=tau_eta, Re_L=Re_L, pz2=pz2))

    return dict(label=label, elapsed=time.time()-t0, u_rms=u_rms, I_tot=float(np.sum(Ik)),
                Db_tot=float(np.sum(Dbk)), Dn_tot=float(np.sum(Dnk)),
                sl_E=sl_E, sl_E_iso=sl_E_iso, sl_E_iso49=sl_E_iso49, z2_eul=z2_eul, Pi_m=Pi_m, d_Pi=d_Pi,
                I_leak=I_leak, Db_leak=Db_leak, Dn_leak=Dn_leak, Db_ratio_3d=Db_ratio_3d,
                s3r=s3r, sav_m=sav_m, lagr=lagr_out)


def verify_module3():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 3: 3D Active Navier-Stokes Direct Cascade + 3D Lagrangian Tracking")
    print("=" * 78)
    jobs = [
        ("3D-K41", dict(N=64, mode="narrow", m_hyp=3, nu_rate=55.0, beta=0.0, eps0=0.55,
                        dt=0.006, n_steps=1300, transient=480, k_fit=(3, 9), st_list=(0.0, 0.30, 1.00), n_tracers=160)),
        ("3D-Newt-FinRe", dict(N=48, mode="narrow", m_hyp=1, nu=0.007, nu_rate=0.0, beta=0.0, eps0=0.55,
                               dt=0.007, n_steps=950, transient=400, k_fit=(3, 9), st_list=(0.0,), n_tracers=120)),
        ("3D-BroadKernel", dict(N=48, mode="broad", m_hyp=3, nu_rate=25.0, beta=0.0, eps0=0.55,
                                dt=0.006, n_steps=700, transient=320, k_fit=(3, 9))),
        ("3D-CubicBeta", dict(N=48, mode="narrow", m_hyp=3, nu_rate=25.0, beta=0.35, eps0=0.55,
                              dt=0.006, n_steps=850, transient=380, k_fit=(3, 9))),
        ("3D-LowRe", dict(N=48, mode="narrow", m_hyp=1, nu=0.08, nu_rate=0.0, beta=0.0, eps0=0.55,
                          dt=0.007, n_steps=600, transient=280, k_fit=(3, 9))),
    ]
    res = {}
    for name, kw in jobs:
        r = _run_3d_case(name, kw)
        res[name] = r
        dbr_s = f", Db_ratio3d={r['Db_ratio_3d']:.3f}" if r["Db_ratio_3d"] > 0 else ""
        print(f"  {name:14s} ({r['elapsed']:.1f}s): u={r['u_rms']:.3f}, I={r['I_tot']:.3f}, Db={r['Db_tot']:.3f}, Dn={r['Dn_tot']:.3f} | "
              f"E_sl={r['sl_E']:+.3f} (iso={r['sl_E_iso']:+.3f}, [4..9]={r['sl_E_iso49']:+.3f}), Pi={r['Pi_m']:+.3f}, dPi={r['d_Pi']:.3f}, "
              f"leaks(I/Db/Dn)={r['I_leak']:.2f}/{r['Db_leak']:.2f}/{r['Dn_leak']:.2f}{dbr_s}")
        print(f"    3D KHM: z2={r['z2_eul']:.3f}, <S3/r>={r['s3r']:+.3f} (pred -4/3*Pi={-4/3*r['Pi_m']:+.3f}), "
              f"<Sav>={r['sav_m']:+.3f} (pred -2*Pi={-2*r['Pi_m']:+.3f})")
        for lg in r["lagr"]:
            print(f"    3D Lagr(St={lg['St']:.2f}): kv={lg['kv']:.2f}, ka={lg['ka']:.2f}, MSD_sl={lg['msd_sl']:.2f}, "
                  f"T_L={lg['T_L']:.3f}, tau_eta={lg['tau_eta']:.3f}, Re_L={lg['Re_L']:.1f}, p_zeta2={lg['pz2']:.3f}")

    r1 = res["3D-K41"]
    assert r1["Pi_m"] > 0.40 and r1["d_Pi"] <= 0.20 and r1["I_leak"] <= 0.01 and r1["Dn_leak"] <= 0.20
    assert -1.85 <= r1["sl_E_iso49"] <= -1.35
    assert abs(r1["s3r"] - (-4.0 / 3.0) * r1["Pi_m"]) / abs((-4.0 / 3.0) * r1["Pi_m"]) < 0.20
    assert abs(r1["sav_m"] - (-2.0) * r1["Pi_m"]) / abs((-2.0) * r1["Pi_m"]) < 0.20
    assert r1["lagr"][0]["ka"] > r1["lagr"][0]["kv"] + 1.0
    assert r1["lagr"][2]["pz2"] < 0.75 * r1["lagr"][0]["pz2"]

    r_nf = res["3D-Newt-FinRe"]
    assert r_nf["Dn_leak"] > 0.30 and r_nf["Pi_m"] > 0.25

    r2, r3, r4 = res["3D-BroadKernel"], res["3D-CubicBeta"], res["3D-LowRe"]
    assert r2["I_leak"] > 0.70 and r2["d_Pi"] > 0.25 and r2["sl_E_iso"] > r1["sl_E_iso"] + 0.20
    assert r3["Db_tot"] > 0.90 * (r3["Db_tot"] + r3["Dn_tot"]) and r3["Db_leak"] > 2.0 and r3["Pi_m"] < 0.15 * r1["Pi_m"] and r3["d_Pi"] > 1.0
    assert 0.55 < r3["Db_ratio_3d"] < 1.25
    assert r4["Dn_leak"] > 4.0 and r4["Pi_m"] < 0.15 * r1["Pi_m"] and r4["d_Pi"] > 2.0
    print(f"  [Module 3 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 4: DISCRETE 2D CAMPHOR SURFERS (GOUILLER 2021 + EXTENSIONS + p-KHM)
# =============================================================================
def _run_camphor_case(label, kw):
    t0 = time.time()
    L = kw.get("L", 50.0)
    Ngrid = kw.get("Ngrid", 64)
    M = kw.get("M", 44.4)
    alpha_bar = kw.get("alpha_bar", 0.13)
    St = kw.get("St", 0.0)
    d_hc = kw.get("d_hc", 0.0)
    eps_hc = kw.get("eps_hc", 20.0)
    Gamma_s = kw.get("Gamma_s", np.inf)
    use_ns = kw.get("use_ns", False)
    nu_f = kw.get("nu_f", 0.03)
    mu_f = kw.get("mu_f", 0.02)
    f_couple = kw.get("f_couple", 1.5)
    dt = kw.get("dt", 0.04)
    n_steps = kw.get("n_steps", 10000)
    transient = kw.get("transient", 2500)
    Np = kw.get("Np", 30)
    n_tracers = kw.get("n_tracers", 0)
    seed = kw.get("seed", 77)

    dx = L / Ngrid
    kx = 2.0 * np.pi * np.fft.rfftfreq(Ngrid, d=dx)
    ky = 2.0 * np.pi * np.fft.fftfreq(Ngrid, d=dx)
    KX, KY = np.meshgrid(kx, ky)
    K2 = KX**2 + KY**2
    K2s = np.where(K2 > 0, K2, 1.0)
    G_hat = np.exp(-0.5 * K2)
    dealias = (np.abs(KX) <= (2.0/3.0)*np.max(np.abs(kx))) & (np.abs(KY) <= (2.0/3.0)*np.max(np.abs(ky)))
    lin_c = K2 + alpha_bar
    exp_c = np.exp(-lin_c * dt)
    phi1_c = np.where(lin_c > 1e-12, (1.0 - exp_c) / lin_c, dt)
    lin_w = nu_f * K2 + mu_f
    exp_w = np.exp(-lin_w * dt)
    phi1_w = np.where(lin_w > 1e-12, (1.0 - exp_w) / lin_w, dt)
    w = np.full(len(kx), 2.0); w[0] = 1.0
    if Ngrid % 2 == 0:
        w[-1] = 1.0
    scale = w / (Ngrid * Ngrid)
    src_pref = (1.0 / (dx * dx)) * G_hat
    mult_s = G_hat * scale[None, :]
    nz_k2 = K2 > 0

    def samp_with_exp(fxh, fyh, ex_p, ey_p):
        return np.column_stack([np.real(np.sum(ey_p * ((fxh * mult_s) @ ex_p).T, axis=1)),
                                np.real(np.sum(ey_p * ((fyh * mult_s) @ ex_p).T, axis=1))])

    def uM_hat(Gh):
        if np.isinf(Gamma_s):
            return -M * (1j * KX) * Gh, -M * (1j * KY) * Gh
        Gp = np.maximum(sfft.irfft2(Gh, (Ngrid, Ngrid), workers=1), 0.0)
        gx = sfft.irfft2(1j * KX * Gh, (Ngrid, Ngrid), workers=1)
        gy = sfft.irfft2(1j * KY * Gh, (Ngrid, Ngrid), workers=1)
        fac = -M / ((1.0 + Gp / Gamma_s)**2)
        return sfft.rfft2(fac * gx, workers=1) * dealias, sfft.rfft2(fac * gy, workers=1) * dealias

    def steric(pos):
        if d_hc <= 0.0 or pos.shape[0] < 2:
            return np.zeros_like(pos)
        dr = pos[:, None, :] - pos[None, :, :]
        dr -= L * np.round(dr / L)
        d2 = dr[:, :, 0]**2 + dr[:, :, 1]**2
        np.fill_diagonal(d2, np.inf)
        mask = d2 < d_hc * d_hc
        if not np.any(mask):
            return np.zeros_like(pos)
        dist = np.sqrt(np.where(mask, d2, 1.0))
        ov = np.where(mask, 1.0 - dist / d_hc, 0.0)
        return np.sum((eps_hc * (ov**1.5) / dist)[:, :, None] * dr, axis=1)

    rng = np.random.default_rng(seed)
    if Np == 1:
        pos = np.array([[0.5 * L, 0.5 * L]])
        vel = np.array([[0.0, 0.2]])
    else:
        pts = []
        while len(pts) < Np:
            c = rng.uniform(0, L, 2)
            if all(np.hypot(*((c - p) - L * np.round((c - p) / L))) > 3.0 for p in pts):
                pts.append(c)
        pos = np.array(pts)
        vel = rng.normal(0, 0.7, (Np, 2))
    tr_pos = rng.uniform(0, L, (n_tracers, 2)) if n_tracers > 0 else None

    Gamma_hat = np.zeros_like(K2, dtype=np.complex128)
    omega_hat = np.zeros_like(K2, dtype=np.complex128)
    rec_every = 2
    n_rec = max(1, (n_steps - transient) // rec_every)
    pos_r = np.zeros((n_rec, Np, 2)); vel_r = np.zeros((n_rec, Np, 2)); acc_r = np.zeros((n_rec, Np, 2))
    tr_pr = np.zeros((n_rec, n_tracers, 2)) if n_tracers > 0 else None
    tr_vr = np.zeros((n_rec, n_tracers, 2)) if n_tracers > 0 else None
    rec_i = 0

    def eval_fields(p, Gh, wh, need_grid=False):
        ex_m = np.exp(-1j * np.outer(p[:, 0], kx))
        ey_m = np.exp(-1j * np.outer(ky, p[:, 1]))
        ex_p = ex_m.conj().T
        ey_p = ey_m.conj().T
        Sh = src_pref * (ey_m @ ex_m)
        uMx, uMy = uM_hat(Gh)
        if use_ns:
            psih = np.where(nz_k2, wh / K2s, 0.0)
            uNx, uNy = 1j * KY * psih, -1j * KX * psih
            utx, uty = uMx + uNx, uMy + uNy
            uNxp = sfft.irfft2(uNx, (Ngrid, Ngrid), workers=1); uNyp = sfft.irfft2(uNy, (Ngrid, Ngrid), workers=1)
            wxp = sfft.irfft2(1j * KX * wh, (Ngrid, Ngrid), workers=1); wyp = sfft.irfft2(1j * KY * wh, (Ngrid, Ngrid), workers=1)
            nlw = -sfft.rfft2(uNxp * wxp + uNyp * wyp, workers=1) * dealias
            uMp = samp_with_exp(uMx, uMy, ex_p, ey_p)
            vec = f_couple * uMp
            fxh = src_pref * (ey_m @ (vec[:, 0:1] * ex_m))
            fyh = src_pref * (ey_m @ (vec[:, 1:2] * ex_m))
            rw_h = nlw + (1j * KX * fyh - 1j * KY * fxh) * dealias
            up = uMp + samp_with_exp(uNx, uNy, ex_p, ey_p)
        else:
            utx, uty = uMx, uMy
            rw_h = None
            up = samp_with_exp(utx, uty, ex_p, ey_p)
        Fs = steric(p)
        if need_grid:
            ugx = sfft.irfft2(utx, (Ngrid, Ngrid), workers=1)
            ugy = sfft.irfft2(uty, (Ngrid, Ngrid), workers=1)
            return Sh, rw_h, up, Fs, ugx, ugy
        return Sh, rw_h, up, Fs, None, None

    for step in range(n_steps):
        track_tr = (tr_pos is not None) and (step >= transient - 300)
        S1, rw1, u1, Fs1, ugx1, ugy1 = eval_fields(pos, Gamma_hat, omega_hat, need_grid=track_tr)
        vt1 = _bilinear_vec2(ugx1, ugy1, tr_pos, L) if track_tr else None

        if step >= transient and (step - transient) % rec_every == 0 and rec_i < n_rec:
            pos_r[rec_i] = pos
            if St <= 0.0:
                vel_r[rec_i] = u1 + Fs1
            else:
                vel_r[rec_i] = vel
                acc_r[rec_i] = (u1 + Fs1 - vel) / St
            if tr_pos is not None:
                tr_pr[rec_i] = tr_pos
                tr_vr[rec_i] = vt1
            rec_i += 1

        G_p = exp_c * Gamma_hat + phi1_c * S1
        w_p = (exp_w * omega_hat + phi1_w * rw1) if use_ns else omega_hat
        if St <= 0.0:
            v1 = u1 + Fs1
            pos_p = (pos + dt * v1) % L
            S2, rw2, u2, Fs2, ugx2, ugy2 = eval_fields(pos_p, G_p, w_p, need_grid=track_tr)
            v2 = u2 + Fs2
            Gamma_hat = exp_c * Gamma_hat + 0.5 * phi1_c * (S1 + S2)
            if use_ns:
                omega_hat = exp_w * omega_hat + 0.5 * phi1_w * (rw1 + rw2)
            pos = (pos + 0.5 * dt * (v1 + v2)) % L
            vel = v2
        else:
            a1 = (u1 + Fs1 - vel) / St
            pos_p = (pos + dt * vel) % L
            vel_p = vel + dt * a1
            S2, rw2, u2, Fs2, ugx2, ugy2 = eval_fields(pos_p, G_p, w_p, need_grid=track_tr)
            a2 = (u2 + Fs2 - vel_p) / St
            Gamma_hat = exp_c * Gamma_hat + 0.5 * phi1_c * (S1 + S2)
            if use_ns:
                omega_hat = exp_w * omega_hat + 0.5 * phi1_w * (rw1 + rw2)
            pos = (pos + 0.5 * dt * (vel + vel_p)) % L
            vel = vel + 0.5 * dt * (a1 + a2)

        if track_tr:
            tp_p = (tr_pos + dt * vt1) % L
            vt2 = _bilinear_vec2(ugx2, ugy2, tp_p, L)
            tr_pos = (tr_pos + 0.5 * dt * (vt1 + vt2)) % L

    if Np == 1:
        return dict(label=label, v_final=float(np.linalg.norm(vel[0])), elapsed=time.time()-t0)

    pos_r, vel_r, acc_r = pos_r[:rec_i], vel_r[:rec_i], acc_r[:rec_i]
    dt_r = dt * rec_every
    if St <= 0.0:
        acc_r = (vel_r[2:] - vel_r[:-2]) / (2.0 * dt_r)
        pos_r, vel_r = pos_r[1:-1], vel_r[1:-1]
        if tr_pos is not None:
            tr_pr, tr_vr = tr_pr[1:rec_i-1], tr_vr[1:rec_i-1]

    T = pos_r.shape[0]
    vx = vel_r[:, :, 0].ravel(); ax = acc_r[:, :, 0].ravel()
    v_rms_m = float(np.sqrt(np.mean(np.sum(vel_r**2, axis=2))))
    kv = float(np.mean(vx**4) / (np.mean(vx**2)**2 + 1e-30))
    ka = float(np.mean(ax**4) / (np.mean(ax**2)**2 + 1e-30))

    def acf(arr):
        nfft = 1 << int(np.ceil(np.log2(2 * arr.shape[0])))
        F = sfft.rfft(arr, n=nfft, axis=0, workers=1)
        ac = sfft.irfft(F * np.conj(F), n=nfft, axis=0, workers=1)[:arr.shape[0]]
        ac = np.mean(ac / np.arange(arr.shape[0], 0, -1)[:, None, None], axis=(1, 2))
        return ac / (ac[0] + 1e-30)

    Rvv = acf(vel_r); Raa = acf(acc_r)
    ml = min(T // 3, int(60.0 / dt_r)); tl = np.arange(ml) * dt_r
    zv = np.where(Rvv[:ml] <= 0)[0]
    T_L = float(np.trapezoid(Rvv[:zv[0]+1], tl[:zv[0]+1])) if len(zv) > 0 else float(np.trapezoid(Rvv[:ml], tl))
    za = np.where(Raa[:ml] <= 0)[0]
    tau_eta = float(np.trapezoid(Raa[:za[0]+1], tl[:za[0]+1])) if len(za) > 0 else float(np.trapezoid(Raa[:ml], tl))
    Re_L = float((T_L / max(tau_eta, 1e-9))**2)

    nb = 50; r_max = L / 2.0
    r_edges = np.linspace(0.0, r_max, nb + 1); r_c = 0.5*(r_edges[:-1] + r_edges[1:]); dr_b = r_edges[1] - r_edges[0]
    counts = np.zeros(nb); s1p = np.zeros(nb); s2p = np.zeros(nb)
    s3t = np.zeros(nb); sav = np.zeros(nb); sav_hc2 = np.zeros(nb)
    ii, jj = np.triu_indices(Np, k=1)
    stride = max(1, T // 2000); frames = range(0, T, stride)
    for t in frames:
        dr = pos_r[t, ii] - pos_r[t, jj]; dr -= L * np.round(dr / L)
        r = np.sqrt(dr[:, 0]**2 + dr[:, 1]**2)
        val = (r > 1e-9) & (r < r_max)
        i2, j2 = ii[val], jj[val]; r = r[val]; rh = dr[val] / r[:, None]
        dv = vel_r[t, i2] - vel_r[t, j2]; da = acc_r[t, i2] - acc_r[t, j2]
        dvp = dv[:, 0]*rh[:, 0] + dv[:, 1]*rh[:, 1]
        b = np.clip(np.floor(r / dr_b).astype(int), 0, nb - 1)
        np.add.at(counts, b, 1)
        np.add.at(s1p, b, dvp)
        np.add.at(s2p, b, dvp**2)
        np.add.at(s3t, b, dvp * (dv[:, 0]**2 + dv[:, 1]**2))
        np.add.at(sav, b, da[:, 0]*dv[:, 0] + da[:, 1]*dv[:, 1])
        if St > 0.0 and d_hc > 0.0:
            ov = np.where(r < d_hc, 1.0 - r / d_hc, 0.0)
            np.add.at(sav_hc2, b, 2.0 * eps_hc * (ov**1.5) * dvp / St)

    g_r = counts / (len(frames) * (Np*(Np-1)/2.0) * (2.0*np.pi*r_c*dr_b) / (L*L) + 1e-30)
    mask = counts > 30
    mask_hi = counts > 250
    S1p = np.where(mask_hi, s1p / np.maximum(counts, 1), 0.0)
    S2p = np.where(mask, s2p / np.maximum(counts, 1), np.nan)
    S3t = np.where(mask, s3t / np.maximum(counts, 1), 0.0)
    Sav = np.where(mask, sav / np.maximum(counts, 1), 0.0)
    Sav_hc2 = np.where(mask_hi, sav_hc2 / np.maximum(counts, 1), 0.0)
    F_r = 0.5 * r_c * g_r * S3t
    INT_RHS = np.cumsum(r_c * g_r * Sav) * dr_b
    m_khm = mask & (r_c <= 14.0)
    khm_err = float(np.linalg.norm(F_r[m_khm] - INT_RHS[m_khm]) / (np.linalg.norm(F_r[m_khm]) + 1e-12))

    m_sm = mask & (r_c >= 2.0) & (r_c <= 5.0)
    m_md = mask & (r_c >= 6.5) & (r_c <= 12.0)
    sav_small = float(np.mean(Sav[m_sm])) if np.any(m_sm) else 0.0
    sav_mid = float(np.mean(Sav[m_md])) if np.any(m_md) else 0.0

    fm = mask & (r_c >= 4.0) & (r_c <= 18.0) & np.isfinite(S2p) & (S2p > 0)
    zeta2 = float(np.polyfit(np.log(r_c[fm]), np.log(S2p[fm]), 1)[0]) if np.sum(fm) >= 4 else np.nan

    zeta2_fl = np.nan; v_fl_rms = np.nan
    if tr_pos is not None:
        v_fl_rms = float(np.sqrt(np.mean(np.sum(tr_vr**2, axis=2))))
        ti, tj = np.triu_indices(n_tracers, k=1)
        cf = np.zeros(nb); sf = np.zeros(nb)
        for t in range(0, len(tr_pr), max(1, len(tr_pr)//250)):
            dr = tr_pr[t, ti] - tr_pr[t, tj]; dr -= L * np.round(dr / L)
            r = np.sqrt(dr[:, 0]**2 + dr[:, 1]**2)
            val = (r > 1e-9) & (r < r_max)
            r = r[val]; rh = dr[val] / r[:, None]
            dv = tr_vr[t, ti[val]] - tr_vr[t, tj[val]]
            dvp = dv[:, 0]*rh[:, 0] + dv[:, 1]*rh[:, 1]
            b = np.clip(np.floor(r / dr_b).astype(int), 0, nb - 1)
            np.add.at(cf, b, 1); np.add.at(sf, b, dvp**2)
        S2fl = np.where(cf > 30, sf / np.maximum(cf, 1), np.nan)
        fmf = (r_c >= 4.0) & (r_c <= 18.0) & np.isfinite(S2fl) & (S2fl > 0)
        if np.sum(fmf) >= 4:
            zeta2_fl = float(np.polyfit(np.log(r_c[fmf]), np.log(S2fl[fmf]), 1)[0])

    return dict(label=label, elapsed=time.time()-t0, v_rms_m=v_rms_m, v_fl_rms=v_fl_rms,
                kv=kv, ka=ka, Re_L=Re_L, khm_err=khm_err,
                max_s1_rel=float(np.max(np.abs(S1p))/(v_rms_m+1e-9)),
                max_sav_hc2=float(np.max(np.abs(Sav_hc2))),
                sav_small=sav_small, sav_mid=sav_mid, zeta2=zeta2, zeta2_fl=zeta2_fl)


def verify_module4():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 4: Discrete 2D Camphor Surfers (Gouiller 2021 + Extensions + Exact p-KHM)")
    print("=" * 78)
    jobs = [
        ("1sw-sub", dict(Np=1, L=63.8, Ngrid=64, M=23.1, alpha_bar=0.13, St=0.05, dt=0.05, n_steps=3000, transient=2500)),
        ("1sw-44", dict(Np=1, L=63.8, Ngrid=64, M=44.4, alpha_bar=0.13, St=0.05, dt=0.05, n_steps=3000, transient=2500)),
        ("Gouiller-St0", dict(Np=30, L=63.8, Ngrid=64, M=44.4, alpha_bar=0.13, St=0.0, d_hc=0.0, dt=0.05, n_steps=12000, transient=3000)),
        ("Inertial-St3", dict(Np=30, L=63.8, Ngrid=64, M=60.0, alpha_bar=0.04, St=3.0, d_hc=2.0, eps_hc=40.0, dt=0.04, n_steps=12000, transient=3000)),
        ("Langmuir-Sat", dict(Np=30, L=50.0, Ngrid=64, M=120.0, alpha_bar=0.03, Gamma_s=0.45, St=0.0, d_hc=2.0, dt=0.03, n_steps=10000, transient=2500)),
        ("Camphor+2DNS", dict(Np=30, L=50.0, Ngrid=64, M=44.4, alpha_bar=0.06, use_ns=True, nu_f=0.03, mu_f=0.02, f_couple=1.5, St=0.0, d_hc=2.0, dt=0.02, n_steps=11000, transient=3000, n_tracers=80)),
    ]
    res = {name: _run_camphor_case(name, kw) for name, kw in jobs}

    print(f"  Single-swimmer benchmark (alpha_bar=0.13): M=23.1 -> V_s={res['1sw-sub']['v_final']:.5f} (no swim); M=44.4 -> V_s={res['1sw-44']['v_final']:.4f} (Gouiller Fig. 4b ~1.00)")
    assert res["1sw-sub"]["v_final"] < 1e-4
    assert abs(res["1sw-44"]["v_final"] - 1.0) < 0.01

    for name in ["Gouiller-St0", "Inertial-St3", "Langmuir-Sat", "Camphor+2DNS"]:
        r = res[name]
        fl_s = f", fl_v={r['v_fl_rms']:.3f}, fl_zeta2={r['zeta2_fl']:+.3f}" if np.isfinite(r["zeta2_fl"]) else ""
        hc_s = f", max|Sav_hc2|={r['max_sav_hc2']:.4f}" if name == "Inertial-St3" else ""
        print(f"  {name:14s} ({r['elapsed']:.1f}s): v={r['v_rms_m']:.3f}, kv={r['kv']:.2f}, ka={r['ka']:.2f}, Re_L={r['Re_L']:.1f}, "
              f"zeta2[4..18]={r['zeta2']:+.3f}, Sav(sm/md)={r['sav_small']:+.3f}/{r['sav_mid']:+.3f}, "
              f"p-KHM_err={r['khm_err']:.3f}, max|S1|/v={r['max_s1_rel']:.4f}{hc_s}{fl_s}")

    r_g = res["Gouiller-St0"]
    assert r_g["khm_err"] < 0.25 and r_g["max_s1_rel"] < 0.03
    assert r_g["sav_small"] < -0.02 and r_g["sav_mid"] > 0.005
    assert r_g["kv"] < 2.2 and r_g["ka"] > 4.0 and r_g["zeta2"] < 0.45

    r_in = res["Inertial-St3"]
    assert r_in["khm_err"] < 0.25 and r_in["max_sav_hc2"] < 0.15
    assert r_in["zeta2"] < 0.25 and r_in["ka"] > 25.0 and r_in["Re_L"] > 100.0

    r_ls = res["Langmuir-Sat"]
    assert r_ls["khm_err"] < 0.20 and r_ls["sav_small"] < -0.03 and r_ls["sav_mid"] > 0.0 and r_ls["zeta2"] < 0.35

    r_ns = res["Camphor+2DNS"]
    assert r_ns["khm_err"] < 0.20 and r_ns["zeta2"] > 0.42
    assert r_ns["v_fl_rms"] < 0.75 * r_ns["v_rms_m"] and r_ns["zeta2_fl"] < 0.20
    print(f"  [Module 4 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 5: EXACT 2-BODY + 3-BODY COLLISIONAL PAIR-SPACE KHM (2D HARD DISKS)
# =============================================================================
def _run_harddisk_case(e_rest):
    t0 = time.time()
    N = 50; L = 12.0; d0 = 1.0; gamma = 0.25; sigma_ou = 1.2; tau_ou = 0.4
    dt = 0.002; n_steps = 45000; transient = 9000
    nb = 50; r_max = L / 2.0
    r_edges = np.linspace(d0, r_max, nb + 1); r_c = 0.5*(r_edges[:-1] + r_edges[1:]); dr_b = r_edges[1] - r_edges[0]
    idx_i, idx_j = np.triu_indices(N, k=1)

    rng = np.random.default_rng(123)
    pts = []
    while len(pts) < N:
        c = rng.uniform(0, L, 2)
        if all(np.hypot(*((c - p) - L*np.round((c - p)/L))) > 1.1*d0 for p in pts):
            pts.append(c)
    pos = np.array(pts); vel = rng.normal(0, 1.0, (N, 2)); f_act = rng.normal(0, sigma_ou, (N, 2))

    counts = np.zeros(nb); s3tot = np.zeros(nb); sav_cont = np.zeros(nb); jump3_sum = np.zeros(nb)
    jump3_all = 0.0
    coll_vn2_sum = 0.0; n_coll = 0; n_frames = 0
    T_obs = (n_steps - transient) * dt
    dec = np.exp(-dt / tau_ou); noi = sigma_ou * np.sqrt(1.0 - dec**2)

    for step in range(n_steps):
        acc = -gamma * vel + f_act
        if step >= transient and step % 2 == 0:
            dr = pos[idx_i] - pos[idx_j]; dr -= L * np.round(dr / L)
            r = np.sqrt(dr[:, 0]**2 + dr[:, 1]**2)
            val = (r > d0) & (r < r_max)
            ii, jj = idx_i[val], idx_j[val]; r = r[val]; rh = dr[val] / r[:, None]
            dv = vel[ii] - vel[jj]; da = acc[ii] - acc[jj]
            b = np.clip(np.floor((r - d0) / dr_b).astype(int), 0, nb - 1)
            np.add.at(counts, b, 1)
            np.add.at(s3tot, b, (dv[:, 0]*rh[:, 0] + dv[:, 1]*rh[:, 1]) * (dv[:, 0]**2 + dv[:, 1]**2))
            np.add.at(sav_cont, b, da[:, 0]*dv[:, 0] + da[:, 1]*dv[:, 1])
            n_frames += 1

        v_mid = vel + 0.5 * dt * acc
        vel += dt * acc
        pos = (pos + dt * v_mid) % L
        f_act = dec * f_act + noi * rng.normal(size=(N, 2))

        dr = pos[idx_i] - pos[idx_j]; dr -= L * np.round(dr / L)
        hits = np.where(dr[:, 0]**2 + dr[:, 1]**2 < d0 * d0)[0]
        for h in hits:
            i, j = idx_i[h], idx_j[h]
            dvec = pos[i] - pos[j]; dvec -= L * np.round(dvec / L)
            dist = np.hypot(dvec[0], dvec[1])
            if 1e-12 < dist < d0:
                nhat = dvec / dist
                corr = 0.5 * (d0 - dist + 1e-9) * nhat
                pos[i] = (pos[i] + corr) % L; pos[j] = (pos[j] - corr) % L
                vn = np.dot(vel[i] - vel[j], nhat)
                if vn < 0.0:
                    imp = 0.5 * (1.0 + e_rest) * vn * nhat
                    vi_old = vel[i].copy(); vj_old = vel[j].copy()
                    vel[i] -= imp; vel[j] += imp
                    if step >= transient:
                        coll_vn2_sum += vn * vn
                        n_coll += 1
                        for p_hit, v_old, v_new in ((i, vi_old, vel[i]), (j, vj_old, vel[j])):
                            dpk = pos[p_hit] - pos; dpk -= L * np.round(dpk / L)
                            rk = np.sqrt(dpk[:, 0]**2 + dpk[:, 1]**2)
                            mk_all = np.ones(N, dtype=bool); mk_all[i] = False; mk_all[j] = False
                            dKE_all = np.sum((v_new - vel[mk_all])**2 - (v_old - vel[mk_all])**2, axis=1)
                            jump3_all += float(np.sum(dKE_all))
                            mk = (rk > d0) & (rk < r_max); mk[i] = False; mk[j] = False
                            if np.any(mk):
                                dKE = np.sum((v_new - vel[mk])**2 - (v_old - vel[mk])**2, axis=1)
                                bk = np.clip(np.floor((rk[mk] - d0) / dr_b).astype(int), 0, nb - 1)
                                np.add.at(jump3_sum, bk, dKE)

    n_pairs = N * (N - 1) / 2.0
    p_r = counts / (n_frames * n_pairs * 2.0 * np.pi * r_c * dr_b + 1e-30)
    S3 = np.where(counts > 20, s3tot / np.maximum(counts, 1), 0.0)
    Sav_c = np.where(counts > 20, sav_cont / np.maximum(counts, 1), 0.0)
    dF_cont = 2.0 * np.pi * r_c * p_r * Sav_c * dr_b
    dF_coll3 = jump3_sum / (N * (N - 1) * T_obs)
    F_coll3_tot = jump3_all / (N * (N - 1) * T_obs)
    Sav_coll3 = dF_coll3 / (2.0 * np.pi * r_c * p_r * dr_b + 1e-30)
    F_r = np.pi * r_c * p_r * S3
    F_d0_th = -(1.0 - e_rest**2) * (coll_vn2_sum / T_obs) / (N * (N - 1))
    F_pred = F_d0_th + np.cumsum(dF_cont + dF_coll3)
    rel_err = float(np.linalg.norm(F_r - F_pred) / (np.linalg.norm(F_r) + 1e-12))
    eps_coll_2 = 0.5 * (N - 1) * abs(F_d0_th)
    sum3_ratio = float(abs(np.sum(dF_coll3)) / (np.sum(np.abs(dF_coll3)) + 1e-30))
    frac_2body = float(F_d0_th / (F_d0_th + F_coll3_tot)) if abs(F_d0_th + F_coll3_tot) > 1e-12 else 0.0
    return dict(e=e_rest, N=N, n_coll=n_coll, F0_meas=float(F_r[0]), F0_th=float(F_d0_th),
                rel_err=rel_err, sav_c_far=float(np.mean(Sav_c[25:40])),
                sav_3_far=float(np.mean(Sav_coll3[25:40])),
                sav_3_mid=float(np.mean(Sav_coll3[2:12])),
                sum3_ratio=sum3_ratio, frac_2body=frac_2body,
                two_eps_coll=float(eps_coll_2), elapsed=time.time()-t0)


def verify_module5():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 5: Exact 2-Body + 3-Body Hard-Core Collisional Pair-Space KHM Theorem")
    print("=" * 78)
    res = {e_val: _run_harddisk_case(e_val) for e_val in [1.0, 0.5]}
    for e_val in [1.0, 0.5]:
        r = res[e_val]
        f2_s = f", 2-body frac={r['frac_2body']:.6f} (exact 2/N={2.0/r['N']:.6f})" if e_val < 1.0 else ""
        print(f"  Hard-Disk e={e_val:.1f} ({r['elapsed']:.1f}s, n_coll={r['n_coll']}): F(d0^+) meas={r['F0_meas']:+.6f} vs th={r['F0_th']:+.6f} | "
              f"L2 err={r['rel_err']:.4f}, |sum dF_3|/sum|dF_3|={r['sum3_ratio']:.3f}{f2_s}")
        print(f"    Far-field (r in [3.5,5.0]): Sav_cont={r['sav_c_far']:+.4f}, Sav_coll3={r['sav_3_far']:+.4f} "
              f"(sum={r['sav_c_far']+r['sav_3_far']:+.4f}, expect 0; 2*eps_coll={r['two_eps_coll']:.4f}) | near-mid Sav_coll3={r['sav_3_mid']:+.4f}")

    re1, re05 = res[1.0], res[0.5]
    assert abs(re1["F0_meas"]) < 0.003 and abs(re1["F0_th"]) < 1e-12
    assert re1["sav_3_mid"] > 0.03 and re1["sum3_ratio"] < 0.20
    assert abs(re05["F0_meas"] - re05["F0_th"]) / abs(re05["F0_th"]) < 0.18
    assert re05["rel_err"] < 0.15
    assert re05["sum3_ratio"] > 0.90
    assert abs(re05["frac_2body"] - 2.0 / re05["N"]) < 1e-12
    assert abs(re05["sav_c_far"] + re05["sav_3_far"]) / re05["two_eps_coll"] < 0.15
    assert abs(abs(re05["sav_3_far"]) - re05["two_eps_coll"]) / re05["two_eps_coll"] < 0.15
    print(f"  [Module 5 PASSED in {time.time()-t0:.2f}s]\n")


def main():
    t_start = time.time()
    verify_module1()
    verify_module2()
    verify_module3()
    verify_module4()
    verify_module5()
    elapsed = time.time() - t_start
    print("=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED! Total runtime: {elapsed:.2f}s")
    print("=" * 78)


if __name__ == "__main__":
    main()
