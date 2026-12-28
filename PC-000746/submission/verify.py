#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-000746 (PC-746):
"When active turbulence shares the scaling of inertial turbulence"

Uses Python 3 standard library, numpy, and scipy ONLY (zero network access).
Reproduces and asserts every analytical bound, exact identity, and numerical
result reported in SOLUTION.md across five self-contained modules:
  Module 1: Analytical flux-constancy bounds (Theorem 2A/2B), exact Gouiller (2021)
            single-swimmer pitchfork threshold M_c(alpha_bar), Gaussian Wick factors,
            and Bourgoin et al. (PRX 2020) Fig. 4(d) p-KHM sign audit.
  Module 2: 2D Continuum Active Fluid PDE suite (N=128^2) with smooth OU active-stress
            forcing and simultaneous Lagrangian fluid tracers (St=0) + inertial
            particles (St>0): K41 inverse cascade, cubic-damping obstruction (beta>0),
            classic 2D TTSH, broad-kernel violation, Stokes limit (lam=0), and broken
            Galilean invariance (lam=2).
  Module 3: 3D Active Navier-Stokes Direct Cascade suite (N=48^3, pure Newtonian
            viscosity) verifying Criteria C1-C3 and exact 3D KHM laws.
  Module 4: Discrete 2D Marangoni camphor-surfer simulations (exact Gouiller 2021
            model + inertia, steric repulsion, Langmuir saturation, and coupled 2D
            rotational NS subphase + fluid tracers), verifying exact pair-space KHM.
  Module 5: Active 2D hard-disk simulations (elastic e=1.0 vs inelastic e=0.5)
            verifying the exact collisional boundary-flux theorem F(d0^+) and the
            3-body collisional jump term S_av^(coll,3)(r).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import exp1
from scipy.integrate import quad


# =============================================================================
# MODULE 1: ANALYTICAL THEOREMS, GOUILLER THRESHOLD, & LITERATURE AUDIT
# =============================================================================
def verify_module1():
    t0 = time.time()
    print("=" * 78)
    print("MODULE 1: Analytical Flux-Constancy Bounds, Exact M_c, & Bourgoin Fig. 4(d) Audit")
    print("=" * 78)

    # 1A. Exact closed-form pitchfork swimming threshold of Gouiller et al. (PRE 2021, Eq. 19):
    #     1 = (M_c / 8pi) * int_0^inf [u * exp(-u) / (u + alpha_bar)^2] du
    #       = (M_c / 8pi) * [(1 + alpha_bar) * exp(alpha_bar) * E_1(alpha_bar) - 1]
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

    # 1B. Exact Theorem 2A spectral flux-leakage integrals on K41 E(k) = C_K * (|Pi_0|/lam)^(2/3) * k^(-5/3)
    C_K_3d, C_K_2d = 1.5, 6.0
    eps_flux = 0.20
    lam, Pi0, nu, alpha_fr = 1.0, 0.5, 1e-3, 0.05
    k1, k2 = 2.0, 20.0
    k_eta = (lam**2 * Pi0 / (nu**3))**0.25
    k_alpha = (alpha_fr**3 / (lam**2 * Pi0))**0.5

    E_k_3d = lambda k: C_K_3d * (Pi0 / lam)**(2.0 / 3.0) * k**(-5.0 / 3.0)
    D_nu_quad, _ = quad(lambda k: 2.0 * nu * k**2 * E_k_3d(k) / Pi0, k1, k2, epsrel=1e-12)
    D_nu_exact = 1.5 * C_K_3d * (k2 / k_eta)**(4.0 / 3.0) * (1.0 - (k2 / k1)**(-4.0 / 3.0))
    assert abs(D_nu_quad - D_nu_exact) < 1e-12

    D_al_quad, _ = quad(lambda k: 2.0 * alpha_fr * E_k_3d(k) / Pi0, k1, k2, epsrel=1e-12)
    D_al_exact = 3.0 * C_K_3d * (k_alpha / k1)**(2.0 / 3.0) * (1.0 - (k2 / k1)**(-2.0 / 3.0))
    assert abs(D_al_quad - D_al_exact) < 1e-12

    # Minimum active Reynolds numbers Re_a = (k_eta/k1)^(4/3) for 3D direct cascade (eps_flux=0.20, C_K=1.5)
    Re_a_min_1dec = (1.5 * C_K_3d / eps_flux) * (10.0**(4.0 / 3.0)) * (1.0 - 10.0**(-4.0 / 3.0))
    Re_a_min_half = (1.5 * C_K_3d / eps_flux) * (3.5**(4.0 / 3.0)) * (1.0 - 3.5**(-4.0 / 3.0))
    # 2D friction separation ratio k1 / k_alpha (eps_flux=0.20, C_K=6.0, R=5)
    k1_over_ka_2d = ((3.0 * C_K_2d / eps_flux) * (1.0 - 5.0**(-2.0 / 3.0)))**1.5
    # Bourgoin (2020) non-intermittent scale ratio check: (L_E / 2a)^(4/3) vs Re^L = (T_L / tau_eta^L)^2
    bourgoin_scale_ratio = (25.0 / 5.0)**(4.0 / 3.0)
    bourgoin_Re_L = (0.6 / 0.2)**2
    print(f"  Theorem 2A exact leakage integrals verified to <1e-12 (D_nu={D_nu_exact:.6f}, D_alpha={D_al_exact:.6f})")
    print(f"  3D K41 min Re_a (eps_flux=0.20, C_K=1.5): R=10 -> {Re_a_min_1dec:.1f}; R=3.5 -> {Re_a_min_half:.1f}")
    print(f"  2D K41 friction separation k1/k_alpha (eps_flux=0.20, C_K=6.0, R=5): {k1_over_ka_2d:.1f}")
    print(f"  Bourgoin (PRX 2020) non-intermittent check: (L_E/2a)^(4/3)={bourgoin_scale_ratio:.2f} vs Re^L={bourgoin_Re_L:.2f}")
    assert abs(Re_a_min_1dec - 231.1) < 0.5
    assert abs(Re_a_min_half - 48.5) < 0.5
    assert abs(k1_over_ka_2d - 455.7) < 0.5
    assert abs(bourgoin_scale_ratio - 8.55) < 0.05

    # 1C. Exact Gaussian cubic dissipation Wick factor (d+2)/d in d=2 and d=3
    rng = np.random.default_rng(2026)
    for d in (2, 3):
        u = rng.normal(0.0, 1.0, size=(200000, d))
        u2 = np.sum(u * u, axis=1)
        ratio = np.mean(u2 * u2) / (np.mean(u2)**2)
        expected = (d + 2.0) / d
        assert abs(ratio - expected) < 0.015
        print(f"  Gaussian cubic Wick factor (d={d}): MC={ratio:.4f} vs exact (d+2)/d={expected:.4f}")

    # 1D. Bourgoin et al. (PRX 2020) Fig. 4(d) p-KHM sign audit for smooth/filtered trajectories (F(d0^+)=0)
    r_b = np.array([5.2, 5.8, 6.5, 7.5, 9.0, 11.0, 13.5, 16.5, 20.0])
    sav_b = np.array([0.14, 0.075, 0.0, -0.020, -0.015, -0.009, -0.004, 0.0, 0.002])
    D_dish = 140.0
    x = r_b / D_dish
    p_dish = (2.0 / np.pi) * (np.arccos(x) - x * np.sqrt(1.0 - x**2))
    cum_flux = np.zeros_like(r_b)
    for i in range(1, len(r_b)):
        cum_flux[i] = cum_flux[i - 1] + 0.5 * (r_b[i] - r_b[i - 1]) * (
            r_b[i - 1] * p_dish[i - 1] * sav_b[i - 1] + r_b[i] * p_dish[i] * sav_b[i]
        )
    print(f"  Bourgoin Fig. 4(d) p-KHM cumulative flux F(r)/(2*pi*p0): at 6.5mm={cum_flux[2]:+.3f}, at 9.0mm={cum_flux[4]:+.3f}, at 11.0mm={cum_flux[5]:+.3f}")
    assert cum_flux[2] > 0.40 and cum_flux[4] > 0.15
    print(f"  [Module 1 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 2: 2D CONTINUUM ACTIVE FLUID PDE SUITE + LAGRANGIAN TRACERS (N=128^2)
# =============================================================================
def _bilinear_periodic(field, pos, L):
    Ny, Nx = field.shape
    fx = (pos[:, 0] / L) * Nx
    fy = (pos[:, 1] / L) * Ny
    ix0 = np.floor(fx).astype(int) % Nx
    iy0 = np.floor(fy).astype(int) % Ny
    ix1 = (ix0 + 1) % Nx
    iy1 = (iy0 + 1) % Ny
    dx = fx - np.floor(fx)
    dy = fy - np.floor(fy)
    return ((1 - dx) * (1 - dy) * field[iy0, ix0] +
            dx * (1 - dy) * field[iy0, ix1] +
            (1 - dx) * dy * field[iy1, ix0] +
            dx * dy * field[iy1, ix1])


def _run_2d_pde_case(args):
    label, kw = args
    t0 = time.time()
    mode = kw.get("mode", "ou_narrow")
    lam = kw.get("lam", 1.0)
    alpha = kw.get("alpha", 0.06)
    beta = kw.get("beta", 0.0)
    k_a = kw.get("k_a", 24.0)
    eps0 = kw.get("eps0", 1.2)
    tau_f = kw.get("tau_f", 0.015)
    dt = kw.get("dt", 0.0025)
    n_steps = kw.get("n_steps", 10000)
    transient = kw.get("transient", 5000)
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

    nu8 = 25.0 / (kmax**8)
    L_diss = np.where(dealias, -1e-4 * K2 - nu8 * (K2**4), 0.0)
    if mode == "ttsh":
        G0 = 0.02
        G2 = G0 / (2.0 * 18.0**2)
        sig_sh = np.where(dealias, G0 * K2 - G2 * (K2**2), 0.0)
        sig_sh[0, 0] = 0.0
        L_lin = np.where(dealias, sig_sh - alpha, 0.0)
        L_diss = np.where(dealias, -G2 * (K2**2), 0.0)
    else:
        sig_sh = np.zeros_like(K)
        L_lin = np.where(dealias, -alpha + L_diss, 0.0)
    L_lin[0, 0] = 0.0
    arg = np.clip(L_lin * dt, -30.0, 30.0)
    exp_dt = np.where(dealias, np.exp(arg), 0.0)
    phi1 = np.where(dealias,
                    np.where(np.abs(arg) > 1e-7, (exp_dt - 1.0) / np.where(np.abs(L_lin) > 1e-12, L_lin, 1.0), dt),
                    0.0)

    if mode == "ou_narrow":
        w_spec = np.where(dealias & (K >= k_a - 1.5) & (K <= k_a + 1.5), 1.0, 0.0)
        sigma_f = np.sqrt((eps0 / (tau_f * np.sum(w_spec * rw))) * K2 * w_spec)
    elif mode == "ou_broad":
        K_safe = np.where(K > 0, K, 1.0)
        w_spec = np.where(dealias & (K >= 3.0) & (K <= 24.0), K_safe**(-1.5), 0.0)
        sigma_f = np.sqrt((eps0 / (tau_f * np.sum(w_spec * rw))) * K2 * w_spec)
    else:
        sigma_f = None

    rng = np.random.default_rng(seed)
    w_h = np.fft.rfft2(rng.normal(0, 1.0, (N, N))) * np.exp(-0.5 * ((K - 10.0) / 6.0)**2) * dealias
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
        ux = np.fft.irfft2(1j * KY * psi, (N, N))
        uy = np.fft.irfft2(-1j * KX * psi, (N, N))
        r = fwh.copy()
        if lam != 0.0:
            ww = np.fft.irfft2(wh, (N, N))
            r -= lam * (1j * KX * np.fft.rfft2(ux * ww) + 1j * KY * np.fft.rfft2(uy * ww))
        if beta != 0.0:
            u2 = ux * ux + uy * uy
            r -= beta * (1j * KX * np.fft.rfft2(u2 * uy) - 1j * KY * np.fft.rfft2(u2 * ux))
        r *= dealias
        r[0, 0] = 0.0
        return r, ux, uy

    Ek_a = np.zeros(ns); Ik_a = np.zeros(ns); Dak_a = np.zeros(ns)
    Dbk_a = np.zeros(ns); Dnk_a = np.zeros(ns); Pik_a = np.zeros(ns)
    n_lags_r = N // 2
    s2p_a = np.zeros(n_lags_r); s3p_a = np.zeros(n_lags_r)
    s4p_a = np.zeros(n_lags_r); s5p_a = np.zeros(n_lags_r)
    s3t_a = np.zeros(n_lags_r); sav_a = np.zeros(n_lags_r)
    cnt = 0

    rec_every = 4
    n_rec = (n_steps - transient) // rec_every
    tr_pos = [np.zeros((n_rec, n_tracers, 2)) for _ in range(n_st)]
    tr_vel = [np.zeros((n_rec, n_tracers, 2)) for _ in range(n_st)]
    rec_i = 0

    r_curr, ux_curr, uy_curr = rhs_and_u(w_h, fw_h)
    for step in range(n_steps):
        if sigma_f is not None:
            nh = np.fft.rfft2(rng.normal(0, 1.0, (N, N))) / N
            fw_next = ou_decay * fw_h + ou_noise * sigma_f * nh
            fw_next[0, 0] = 0.0
        else:
            fw_next = fw_h

        wp = exp_dt * w_h + phi1 * r_curr
        r2, _, _ = rhs_and_u(wp, fw_next)
        w_new = exp_dt * w_h + 0.5 * phi1 * (r_curr + r2)
        r_next, ux_next, uy_next = rhs_and_u(w_new, fw_next)

        if step >= transient - 500:
            for si, St in enumerate(st_list):
                u1 = np.column_stack([_bilinear_periodic(ux_curr, p_pos[si], L),
                                      _bilinear_periodic(uy_curr, p_pos[si], L)])
                if St <= 0.0:
                    pp = (p_pos[si] + dt * u1) % L
                    u2 = np.column_stack([_bilinear_periodic(ux_next, pp, L),
                                          _bilinear_periodic(uy_next, pp, L)])
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (u1 + u2)) % L
                    p_vel[si] = u1
                else:
                    a1 = (u1 - p_vel[si]) / St
                    pp = (p_pos[si] + dt * p_vel[si]) % L
                    vp = p_vel[si] + dt * a1
                    u2 = np.column_stack([_bilinear_periodic(ux_next, pp, L),
                                          _bilinear_periodic(uy_next, pp, L)])
                    a2 = (u2 - vp) / St
                    p_pos[si] = (p_pos[si] + 0.5 * dt * (p_vel[si] + vp)) % L
                    p_vel[si] = p_vel[si] + 0.5 * dt * (a1 + a2)

            if step >= transient and (step - transient) % rec_every == 0 and rec_i < n_rec:
                for si in range(n_st):
                    tr_pos[si][rec_i] = p_pos[si]
                    tr_vel[si][rec_i] = p_vel[si]
                rec_i += 1

        if step >= transient and (step - transient) % 40 == 0:
            psi = w_h / K2s; psi[0, 0] = 0.0
            uxh = 1j * KY * psi; uyh = -1j * KX * psi
            u2h = (np.abs(uxh)**2 + np.abs(uyh)**2) * rw
            E_m = 0.5 * u2h
            Da_m = alpha * u2h
            Dn_m = (-L_diss) * u2h
            I_m = (np.real(np.conj(psi) * fw_h) * rw) if sigma_f is not None else (sig_sh * u2h)

            if lam != 0.0:
                ww = np.fft.irfft2(w_h, (N, N))
                adv_w = -lam * (1j * KX * np.fft.rfft2(ux_curr * ww) + 1j * KY * np.fft.rfft2(uy_curr * ww)) * dealias
                T_m = np.real(np.conj(psi) * adv_w) * rw
            else:
                T_m = np.zeros_like(E_m)

            if beta != 0.0:
                u2 = ux_curr * ux_curr + uy_curr * uy_curr
                bx = np.fft.rfft2(beta * u2 * ux_curr) * dealias
                by = np.fft.rfft2(beta * u2 * uy_curr) * dealias
                Db_m = np.real(np.conj(uxh) * bx + np.conj(uyh) * by) * rw
            else:
                Db_m = np.zeros_like(E_m)

            val = sh < ns; shv = sh[val]
            Ek_a += np.bincount(shv, weights=E_m[val], minlength=ns)
            Ik_a += np.bincount(shv, weights=I_m[val], minlength=ns)
            Dak_a += np.bincount(shv, weights=Da_m[val], minlength=ns)
            Dbk_a += np.bincount(shv, weights=Db_m[val], minlength=ns)
            Dnk_a += np.bincount(shv, weights=Dn_m[val], minlength=ns)
            Pik_a += -np.cumsum(np.bincount(shv, weights=T_m[val], minlength=ns))

            dt_w = L_lin * w_h + r_curr
            dt_psi = dt_w / K2s; dt_psi[0, 0] = 0.0
            dt_ux = np.fft.irfft2(1j * KY * dt_psi, (N, N))
            dt_uy = np.fft.irfft2(-1j * KX * dt_psi, (N, N))
            axL = dt_ux + ux_curr * np.fft.irfft2(1j * KX * uxh, (N, N)) + uy_curr * np.fft.irfft2(1j * KY * uxh, (N, N))
            ayL = dt_uy + ux_curr * np.fft.irfft2(1j * KX * uyh, (N, N)) + uy_curr * np.fft.irfft2(1j * KY * uyh, (N, N))

            for ri in range(1, n_lags_r):
                dux = np.roll(ux_curr, -ri, axis=1) - ux_curr
                duy = np.roll(uy_curr, -ri, axis=1) - uy_curr
                dax = np.roll(axL, -ri, axis=1) - axL
                day = np.roll(ayL, -ri, axis=1) - ayL
                dux2 = np.roll(ux_curr, -ri, axis=0) - ux_curr
                duy2 = np.roll(uy_curr, -ri, axis=0) - uy_curr
                dax2 = np.roll(axL, -ri, axis=0) - axL
                day2 = np.roll(ayL, -ri, axis=0) - ayL
                s2p_a[ri] += 0.5 * (np.mean(dux**2) + np.mean(duy2**2))
                s3p_a[ri] += 0.5 * (np.mean(np.abs(dux)**3) + np.mean(np.abs(duy2)**3))
                s4p_a[ri] += 0.5 * (np.mean(dux**4) + np.mean(duy2**4))
                s5p_a[ri] += 0.5 * (np.mean(np.abs(dux)**5) + np.mean(np.abs(duy2)**5))
                s3t_a[ri] += 0.5 * (np.mean(dux * (dux**2 + duy**2)) + np.mean(duy2 * (dux2**2 + duy2**2)))
                sav_a[ri] += 0.5 * (np.mean(dax * dux + day * duy) + np.mean(dax2 * dux2 + day2 * duy2))
            cnt += 1

        w_h, fw_h = w_new, fw_next
        r_curr, ux_curr, uy_curr = r_next, ux_next, uy_next

    Ek = Ek_a / cnt; Ik = Ik_a / cnt; Dak = Dak_a / cnt
    Dbk = Dbk_a / cnt; Dnk = Dnk_a / cnt; Pik = Pik_a / cnt
    r = np.arange(n_lags_r) * dx
    s2p, s3p, s4p, s5p, s3t, sav = s2p_a/cnt, s3p_a/cnt, s4p_a/cnt, s5p_a/cnt, s3t_a/cnt, sav_a/cnt

    kk = np.arange(ns); k1, k2 = k_fit
    E_tot = float(np.sum(Ek)); u_rms = float(np.sqrt(2.0 * E_tot))
    L_E = float(np.pi * np.sum(Ek[1:] / kk[1:]) / (E_tot + 1e-30))
    sl_E = float(np.polyfit(np.log(kk[k1:k2+1]), np.log(Ek[k1:k2+1] + 1e-30), 1)[0])
    Pi_m = float(np.mean(Pik[k1:k2+1]))
    d_Pi = float(np.max(np.abs(Pik[k1:k2+1] - Pi_m)) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    I_leak = float(np.sum(np.abs(Ik[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Da_leak = float(np.sum(np.abs(Dak[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else np.inf
    Db_leak = float(np.sum(np.abs(Dbk[k1:k2+1])) / (abs(Pi_m) + 1e-30)) if abs(Pi_m) > 1e-12 else 0.0
    Fr_b = float((2.0 * beta * u_rms**2) / (max(lam, 1e-9)**(2.0/3.0) * max(abs(Pi_m), 1e-12)**(1.0/3.0) * k1**(2.0/3.0))) if beta > 0 else 0.0
    Db_ratio = float(np.sum(Dbk[k1:k2+1]) / (4.0 * beta * E_tot * np.sum(Ek[k1:k2+1]) + 1e-30)) if beta > 0 else 0.0

    r_lo, r_hi = np.pi / k2, np.pi / k1
    mr = (r >= r_lo) & (r <= r_hi) & (s2p > 0)
    z = [float(np.polyfit(np.log(r[mr]), np.log(sn[mr]), 1)[0]) for sn in [s2p, s3p, s4p, s5p]]
    s3r = float(np.mean(s3t[mr] / r[mr]))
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
            F = np.fft.rfft(arr, n=nfft, axis=0)
            ac = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:arr.shape[0]]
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
                sl_E=sl_E, Pi_m=Pi_m, d_Pi=d_Pi, I_leak=I_leak, Da_leak=Da_leak, Db_leak=Db_leak,
                Fr_b=Fr_b, Db_ratio=Db_ratio, z=z, s3r=s3r, sav_m=sav_m, pred_khm=pred_khm, lagr=lagr_out)


def verify_module2(pool):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 2: 2D Continuum Active Fluid PDE Suite + Lagrangian Tracers (N=128^2)")
    print("=" * 78)
    jobs = [
        ("2D-K41", dict(mode="ou_narrow", lam=1.0, alpha=0.06, beta=0.0, k_a=24.0, eps0=1.2,
                        dt=0.0025, n_steps=10000, transient=5000, k_fit=(4, 18), st_list=(0.0, 0.15, 0.8))),
        ("2D-CubicBeta", dict(mode="ou_narrow", lam=1.0, alpha=0.01, beta=0.15, k_a=24.0, eps0=1.2,
                              dt=0.0025, n_steps=9000, transient=4500, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-TTSH", dict(mode="ttsh", lam=3.5, alpha=-1.0, beta=0.5, k_a=18.0,
                         dt=0.0008, n_steps=9000, transient=4500, k_fit=(3, 14), st_list=(0.0,))),
        ("2D-BroadKernel", dict(mode="ou_broad", lam=1.0, alpha=0.06, beta=0.0, k_a=24.0, eps0=1.2,
                                dt=0.0015, n_steps=9000, transient=4500, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-Stokes", dict(mode="ou_narrow", lam=0.0, alpha=0.06, beta=0.0, k_a=24.0, eps0=1.2,
                           dt=0.0025, n_steps=5000, transient=2500, k_fit=(4, 18), st_list=(0.0,))),
        ("2D-Galilean2", dict(mode="ou_narrow", lam=2.0, alpha=0.06, beta=0.0, k_a=24.0, eps0=1.2,
                              dt=0.0012, n_steps=10000, transient=5000, k_fit=(4, 18), st_list=(0.0,))),
    ]
    results = {r["label"]: r for r in pool.map(_run_2d_pde_case, jobs)}

    for name in ["2D-K41", "2D-CubicBeta", "2D-TTSH", "2D-BroadKernel", "2D-Stokes", "2D-Galilean2"]:
        r = results[name]
        zr = [round(x / r["z"][0], 3) for x in r["z"]] if abs(r["z"][0]) > 0.05 else [np.nan]*4
        da_str = f"{r['Da_leak']:.2f}" if np.isfinite(r["Da_leak"]) else "inf"
        print(f"  {name:14s}: u={r['u_rms']:.3f}, E_sl={r['sl_E']:+.3f}, Pi={r['Pi_m']:+.3f}, dPi={r['d_Pi']:.3f}, "
              f"leaks(I/Da/Db)={r['I_leak']:.2f}/{da_str}/{r['Db_leak']:.2f}, Fr_b={r['Fr_b']:.2f}")
        print(f"    Eul zeta_2..5={[round(x,3) for x in r['z']]} (ratios={zr}), <S3/r>={r['s3r']:+.3f}, <Sav>={r['sav_m']:+.3f} (pred={r['pred_khm']:+.3f})")
        for lg in r["lagr"]:
            ex = f", p_zeta2={lg['pz2']:.3f}" if lg["St"] > 0 else f", ReE_inv={lg['Re_E_inv']:.1f}"
            print(f"    Lagr(St={lg['St']:.2f}): kv={lg['kv']:.2f}, ka={lg['ka']:.2f}, MSD_sl={lg['msd_sl']:.2f}, T_L={lg['T_L']:.3f}, tau_eta={lg['tau_eta']:.3f}, Re_L={lg['Re_L']:.1f}{ex}")

    r_k41 = results["2D-K41"]
    assert -1.85 <= r_k41["sl_E"] <= -1.50
    assert r_k41["Pi_m"] < -0.25 and r_k41["d_Pi"] < 0.25
    assert abs(r_k41["z"][1] / r_k41["z"][0] - 1.5) < 0.05
    assert abs(r_k41["z"][2] / r_k41["z"][0] - 2.0) < 0.05
    assert abs(r_k41["z"][3] / r_k41["z"][0] - 2.5) < 0.05
    assert r_k41["s3r"] > 0.50 and r_k41["sav_m"] > 0.30
    assert r_k41["lagr"][2]["pz2"] < 0.45 * r_k41["z"][0]

    r_cb = results["2D-CubicBeta"]
    assert r_cb["d_Pi"] > 0.65 and r_cb["sl_E"] > -0.5 and r_cb["Db_leak"] > 1.0 and 0.8 < r_cb["Db_ratio"] < 2.5

    r_ttsh = results["2D-TTSH"]
    assert r_ttsh["d_Pi"] > 0.50 and r_ttsh["sl_E"] > -1.50 and r_ttsh["Db_tot"] > 2.0
    assert r_ttsh["lagr"][0]["Re_L"] > 3.0 * r_ttsh["lagr"][0]["Re_E_inv"]

    r_br = results["2D-BroadKernel"]
    assert r_br["I_leak"] > 1.5 and r_br["d_Pi"] > 0.7 and r_br["sl_E"] < -2.1

    r_st = results["2D-Stokes"]
    assert abs(r_st["Pi_m"]) < 1e-12 and abs(r_st["z"][0]) < 0.1

    r_g2 = results["2D-Galilean2"]
    assert r_g2["d_Pi"] < 0.25 and -1.90 < r_g2["sl_E"] < -1.50
    assert abs(r_g2["s3r"] - r_g2["pred_khm"]) / abs(r_g2["pred_khm"]) < 0.25
    assert r_g2["lagr"][0]["tau_eta"] < 0.70 * r_k41["lagr"][0]["tau_eta"]
    assert r_g2["lagr"][0]["Re_L"] > 1.8 * r_k41["lagr"][0]["Re_L"]

    print(f"  [Module 2 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 3: 3D ACTIVE NAVIER-STOKES DIRECT CASCADE SUITE (N=48^3, NEWTONIAN)
# =============================================================================
def _run_3d_case(args):
    label, kw = args
    t0 = time.time()
    mode = kw.get("mode", "narrow")
    beta = kw.get("beta", 0.0)
    nu = kw.get("nu", 0.007)
    eps0 = kw.get("eps0", 0.6)
    tau_f = kw.get("tau_f", 0.03)
    dt = kw.get("dt", 0.008)
    n_steps = kw.get("n_steps", 1100)
    transient = kw.get("transient", 550)
    N = kw.get("N", 48)
    seed = kw.get("seed", 11)

    L = 2.0 * np.pi; dx = L / N
    kf = 2.0 * np.pi * np.fft.fftfreq(N, d=dx)
    kr = 2.0 * np.pi * np.fft.rfftfreq(N, d=dx)
    KX, KY, KZ = np.meshgrid(kf, kf, kr, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2; K = np.sqrt(K2)
    K2s = np.where(K2 > 0, K2, 1.0)
    kmax = (2.0 / 3.0) * (np.pi / dx)
    dealias = K <= kmax
    w = np.full(len(kr), 2.0); w[0] = 1.0
    if N % 2 == 0:
        w[-1] = 1.0
    rw = w[None, None, :] / (N**6)
    sh = np.floor(K + 0.5).astype(int); ns = int(kmax) + 1

    L_diss = np.where(dealias, -nu * K2, 0.0)
    L_diss[0, 0, 0] = 0.0
    arg = np.clip(L_diss * dt, -30.0, 30.0)
    exp_dt = np.where(dealias, np.exp(arg), 0.0)
    phi1 = np.where(dealias, np.where(np.abs(arg) > 1e-7, (exp_dt - 1.0) / np.where(np.abs(L_diss) > 1e-12, L_diss, 1.0), dt), 0.0)

    if mode == "narrow":
        w_spec = np.where(dealias & (K >= 0.8) & (K <= 2.6), 1.0, 0.0)
    else:
        K_safe = np.where(K > 0, K, 1.0)
        w_spec = np.where(dealias & (K >= 1.0) & (K <= 13.0), K_safe**(-2.5), 0.0)
    sigma_f = np.sqrt((eps0 / np.sum(2.0 * tau_f * w_spec * rw)) * w_spec)

    def proj(fx, fy, fz):
        kd = (KX * fx + KY * fy + KZ * fz) / K2s
        px = (fx - KX * kd) * dealias; py = (fy - KY * kd) * dealias; pz = (fz - KZ * kd) * dealias
        px[0, 0, 0] = 0.0; py[0, 0, 0] = 0.0; pz[0, 0, 0] = 0.0
        return px, py, pz

    rng = np.random.default_rng(seed)
    ax3 = (0, 1, 2); s3 = (N, N, N)
    uxh, uyh, uzh = proj(
        np.fft.rfftn(rng.normal(0, 0.4, s3), axes=ax3) * np.exp(-0.5*(K/3.0)**2),
        np.fft.rfftn(rng.normal(0, 0.4, s3), axes=ax3) * np.exp(-0.5*(K/3.0)**2),
        np.fft.rfftn(rng.normal(0, 0.4, s3), axes=ax3) * np.exp(-0.5*(K/3.0)**2),
    )
    fxh = np.zeros_like(uxh); fyh = np.zeros_like(uyh); fzh = np.zeros_like(uzh)
    dec = np.exp(-dt / tau_f); noi = np.sqrt(1.0 - dec**2)

    def nl(ux_h, uy_h, uz_h, fx_h, fy_h, fz_h):
        ux = np.fft.irfftn(ux_h, s=s3, axes=ax3)
        uy = np.fft.irfftn(uy_h, s=s3, axes=ax3)
        uz = np.fft.irfftn(uz_h, s=s3, axes=ax3)
        wx = np.fft.irfftn(1j * (KY * uz_h - KZ * uy_h), s=s3, axes=ax3)
        wy = np.fft.irfftn(1j * (KZ * ux_h - KX * uz_h), s=s3, axes=ax3)
        wz = np.fft.irfftn(1j * (KX * uy_h - KY * ux_h), s=s3, axes=ax3)
        nx = np.fft.rfftn(uy * wz - uz * wy, axes=ax3) + fx_h
        ny = np.fft.rfftn(uz * wx - ux * wz, axes=ax3) + fy_h
        nz = np.fft.rfftn(ux * wy - uy * wx, axes=ax3) + fz_h
        if beta != 0.0:
            u2 = ux*ux + uy*uy + uz*uz
            nx -= beta * np.fft.rfftn(u2 * ux, axes=ax3)
            ny -= beta * np.fft.rfftn(u2 * uy, axes=ax3)
            nz -= beta * np.fft.rfftn(u2 * uz, axes=ax3)
        return proj(nx, ny, nz)

    acc_E = np.zeros(ns); acc_I = np.zeros(ns); acc_Db = np.zeros(ns)
    acc_Dn = np.zeros(ns); acc_Pi = np.zeros(ns)
    n_lags = N // 2
    acc_s2p = np.zeros(n_lags); acc_s3tot = np.zeros(n_lags); acc_sav = np.zeros(n_lags)
    cnt = 0

    for step in range(n_steps):
        n1 = np.fft.rfftn(rng.normal(0, 1.0, s3), axes=ax3) / (N**1.5)
        n2 = np.fft.rfftn(rng.normal(0, 1.0, s3), axes=ax3) / (N**1.5)
        n3 = np.fft.rfftn(rng.normal(0, 1.0, s3), axes=ax3) / (N**1.5)
        fxn, fyn, fzn = proj(dec*fxh + noi*sigma_f*n1, dec*fyh + noi*sigma_f*n2, dec*fzh + noi*sigma_f*n3)

        r1x, r1y, r1z = nl(uxh, uyh, uzh, fxh, fyh, fzh)
        uxp = exp_dt*uxh + phi1*r1x; uyp = exp_dt*uyh + phi1*r1y; uzp = exp_dt*uzh + phi1*r1z
        r2x, r2y, r2z = nl(uxp, uyp, uzp, fxn, fyn, fzn)
        uxn = exp_dt*uxh + 0.5*phi1*(r1x + r2x)
        uyn = exp_dt*uyh + 0.5*phi1*(r1y + r2y)
        uzn = exp_dt*uzh + 0.5*phi1*(r1z + r2z)

        if step >= transient and (step - transient) % 15 == 0:
            u2h = (np.abs(uxh)**2 + np.abs(uyh)**2 + np.abs(uzh)**2) * rw
            E_m = 0.5 * u2h
            I_m = np.real(np.conj(uxh)*fxh + np.conj(uyh)*fyh + np.conj(uzh)*fzh) * rw
            Dn_m = (-L_diss) * u2h
            ux = np.fft.irfftn(uxh, s=s3, axes=ax3)
            uy = np.fft.irfftn(uyh, s=s3, axes=ax3)
            uz = np.fft.irfftn(uzh, s=s3, axes=ax3)
            wx = np.fft.irfftn(1j * (KY * uzh - KZ * uyh), s=s3, axes=ax3)
            wy = np.fft.irfftn(1j * (KZ * uxh - KX * uzh), s=s3, axes=ax3)
            wz = np.fft.irfftn(1j * (KX * uyh - KY * uxh), s=s3, axes=ax3)
            ax_h, ay_h, az_h = proj(np.fft.rfftn(uy*wz - uz*wy, axes=ax3),
                                    np.fft.rfftn(uz*wx - ux*wz, axes=ax3),
                                    np.fft.rfftn(ux*wy - uy*wx, axes=ax3))
            T_m = np.real(np.conj(uxh)*ax_h + np.conj(uyh)*ay_h + np.conj(uzh)*az_h) * rw
            if beta != 0.0:
                u2 = ux*ux + uy*uy + uz*uz
                bx, by, bz = proj(np.fft.rfftn(beta*u2*ux, axes=ax3),
                                  np.fft.rfftn(beta*u2*uy, axes=ax3),
                                  np.fft.rfftn(beta*u2*uz, axes=ax3))
                Db_m = np.real(np.conj(uxh)*bx + np.conj(uyh)*by + np.conj(uzh)*bz) * rw
            else:
                Db_m = np.zeros_like(E_m)

            val = sh < ns; shv = sh[val]
            acc_E += np.bincount(shv, weights=E_m[val], minlength=ns)
            acc_I += np.bincount(shv, weights=I_m[val], minlength=ns)
            acc_Db += np.bincount(shv, weights=Db_m[val], minlength=ns)
            acc_Dn += np.bincount(shv, weights=Dn_m[val], minlength=ns)
            acc_Pi += -np.cumsum(np.bincount(shv, weights=T_m[val], minlength=ns))

            dt_ux = np.fft.irfftn(L_diss*uxh + r1x, s=s3, axes=ax3)
            dt_uy = np.fft.irfftn(L_diss*uyh + r1y, s=s3, axes=ax3)
            dt_uz = np.fft.irfftn(L_diss*uzh + r1z, s=s3, axes=ax3)
            uhalf = np.fft.rfftn(0.5*(ux*ux + uy*uy + uz*uz), axes=ax3) * dealias
            axL = dt_ux - (uy*wz - uz*wy) + np.fft.irfftn(1j*KX*uhalf, s=s3, axes=ax3)
            ayL = dt_uy - (uz*wx - ux*wz) + np.fft.irfftn(1j*KY*uhalf, s=s3, axes=ax3)
            azL = dt_uz - (ux*wy - uy*wx) + np.fft.irfftn(1j*KZ*uhalf, s=s3, axes=ax3)
            for ri in range(1, n_lags):
                dux = np.roll(ux, -ri, axis=0) - ux
                duy = np.roll(uy, -ri, axis=0) - uy
                duz = np.roll(uz, -ri, axis=0) - uz
                dax = np.roll(axL, -ri, axis=0) - axL
                day = np.roll(ayL, -ri, axis=0) - ayL
                daz = np.roll(azL, -ri, axis=0) - azL
                acc_s2p[ri] += np.mean(dux**2)
                acc_s3tot[ri] += np.mean(dux*(dux**2 + duy**2 + duz**2))
                acc_sav[ri] += np.mean(dax*dux + day*duy + daz*duz)
            cnt += 1

        uxh, uyh, uzh = uxn, uyn, uzn
        fxh, fyh, fzh = fxn, fyn, fzn

    Ek = acc_E/cnt; Ik = acc_I/cnt; Dbk = acc_Db/cnt; Dnk = acc_Dn/cnt; Pik = acc_Pi/cnt
    kk = np.arange(ns); k1, k2 = 3, 9
    u_rms = float(np.sqrt(2.0 * np.sum(Ek)))
    sl_E = float(np.polyfit(np.log(kk[k1:k2+1]), np.log(Ek[k1:k2+1]+1e-30), 1)[0])
    Pi_m = float(np.mean(Pik[k1:k2+1]))
    d_Pi = float(np.max(np.abs(Pik[k1:k2+1] - Pi_m)) / (abs(Pi_m) + 1e-30))
    I_leak = float(np.sum(np.abs(Ik[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    Db_leak = float(np.sum(np.abs(Dbk[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    Dn_leak = float(np.sum(np.abs(Dnk[k1:k2+1])) / (abs(Pi_m) + 1e-30))
    r = np.arange(n_lags) * dx
    mr = (r >= np.pi/k2) & (r <= np.pi/k1) & (acc_s2p/cnt > 0)
    s3r = float(np.mean((acc_s3tot/cnt)[mr] / r[mr]))
    sav_m = float(np.mean((acc_sav/cnt)[mr]))
    return dict(label=label, elapsed=time.time()-t0, u_rms=u_rms, I_tot=float(np.sum(Ik)),
                Db_tot=float(np.sum(Dbk)), Dn_tot=float(np.sum(Dnk)),
                sl_E=sl_E, Pi_m=Pi_m, d_Pi=d_Pi, I_leak=I_leak, Db_leak=Db_leak, Dn_leak=Dn_leak,
                s3r=s3r, sav_m=sav_m)


def verify_module3(pool):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 3: 3D Active Navier-Stokes Direct Cascade Suite (N=48^3, Newtonian)")
    print("=" * 78)
    jobs = [
        ("3D-K41", dict(N=48, mode="narrow", beta=0.0, nu=0.007)),
        ("3D-BroadKernel", dict(N=48, mode="broad", beta=0.0, nu=0.007)),
        ("3D-CubicBeta", dict(N=48, mode="narrow", beta=0.35, nu=0.007)),
        ("3D-LowRe", dict(N=48, mode="narrow", beta=0.0, nu=0.08)),
    ]
    res = {r["label"]: r for r in pool.map(_run_3d_case, jobs)}
    for name in ["3D-K41", "3D-BroadKernel", "3D-CubicBeta", "3D-LowRe"]:
        r = res[name]
        print(f"  {name:14s}: u={r['u_rms']:.3f}, I={r['I_tot']:.3f}, Db={r['Db_tot']:.3f}, Dn={r['Dn_tot']:.3f} | "
              f"E_sl={r['sl_E']:+.3f}, Pi={r['Pi_m']:+.3f}, dPi={r['d_Pi']:.3f}, leaks(I/Db/Dn)={r['I_leak']:.2f}/{r['Db_leak']:.2f}/{r['Dn_leak']:.2f}")
        print(f"    3D KHM: <S3/r>={r['s3r']:+.3f} (pred -4/3*Pi={-4/3*r['Pi_m']:+.3f}), <Sav>={r['sav_m']:+.3f} (pred -2*Pi={-2*r['Pi_m']:+.3f})")

    r1, r2, r3, r4 = res["3D-K41"], res["3D-BroadKernel"], res["3D-CubicBeta"], res["3D-LowRe"]
    assert -1.80 < r1["sl_E"] < -1.35 and r1["Pi_m"] > 0.30 and r1["d_Pi"] < 0.28 and r1["I_leak"] < 0.01
    assert abs(r1["s3r"] - (-4.0/3.0)*r1["Pi_m"]) / abs((-4.0/3.0)*r1["Pi_m"]) < 0.20
    assert abs(r1["sav_m"] - (-2.0)*r1["Pi_m"]) / abs((-2.0)*r1["Pi_m"]) < 0.25
    assert r2["I_leak"] > 0.80 and r2["sl_E"] > r1["sl_E"] + 0.40 and r2["d_Pi"] > r1["d_Pi"]
    assert r3["Db_tot"] > 0.80 * r3["I_tot"] and r3["Pi_m"] < 0.15 * r1["Pi_m"] and r3["d_Pi"] > 1.0
    assert r4["Dn_leak"] > 4.0 and r4["Pi_m"] < 0.15 * r1["Pi_m"] and r4["d_Pi"] > 2.0
    print(f"  [Module 3 PASSED in {time.time()-t0:.2f}s]\n")


# =============================================================================
# MODULE 4: DISCRETE 2D CAMPHOR SURFERS (GOUILLER 2021 + EXTENSIONS + p-KHM)
# =============================================================================
def _run_camphor_case(args):
    label, kw = args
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

    def src_hat(pos):
        return src_pref * (np.exp(-1j * np.outer(ky, pos[:, 1])) @ np.exp(-1j * np.outer(pos[:, 0], kx)))

    def dep_vec(pos, vec):
        ex = np.exp(-1j * np.outer(pos[:, 0], kx))
        ey = np.exp(-1j * np.outer(ky, pos[:, 1]))
        return src_pref * (ey @ (vec[:, 0:1] * ex)), src_pref * (ey @ (vec[:, 1:2] * ex))

    def samp(fxh, fyh, pos):
        ex = np.exp(1j * np.outer(kx, pos[:, 0]))
        ey = np.exp(1j * np.outer(pos[:, 1], ky))
        mult = G_hat * scale[None, :]
        return np.column_stack([np.real(np.sum(ey * ((fxh * mult) @ ex).T, axis=1)),
                                np.real(np.sum(ey * ((fyh * mult) @ ex).T, axis=1))])

    def uM_hat(Gh):
        if np.isinf(Gamma_s):
            return -M * (1j * KX) * Gh, -M * (1j * KY) * Gh
        Gp = np.maximum(np.fft.irfft2(Gh, (Ngrid, Ngrid)), 0.0)
        gx = np.fft.irfft2(1j * KX * Gh, (Ngrid, Ngrid))
        gy = np.fft.irfft2(1j * KY * Gh, (Ngrid, Ngrid))
        fac = -M / ((1.0 + Gp / Gamma_s)**2)
        return np.fft.rfft2(fac * gx) * dealias, np.fft.rfft2(fac * gy) * dealias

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
        Sh = src_hat(p)
        uMx, uMy = uM_hat(Gh)
        if use_ns:
            psih = np.where(K2 > 0, wh / K2s, 0.0)
            uNx, uNy = 1j * KY * psih, -1j * KX * psih
            utx, uty = uMx + uNx, uMy + uNy
            uNxp = np.fft.irfft2(uNx, (Ngrid, Ngrid)); uNyp = np.fft.irfft2(uNy, (Ngrid, Ngrid))
            wxp = np.fft.irfft2(1j * KX * wh, (Ngrid, Ngrid)); wyp = np.fft.irfft2(1j * KY * wh, (Ngrid, Ngrid))
            nlw = -np.fft.rfft2(uNxp * wxp + uNyp * wyp) * dealias
            uMp = samp(uMx, uMy, p)
            fxh, fyh = dep_vec(p, f_couple * uMp)
            rw_h = nlw + (1j * KX * fyh - 1j * KY * fxh) * dealias
        else:
            utx, uty = uMx, uMy
            rw_h = None
        up = samp(utx, uty, p)
        Fs = steric(p)
        if need_grid:
            ugx = np.fft.irfft2(utx, (Ngrid, Ngrid))
            ugy = np.fft.irfft2(uty, (Ngrid, Ngrid))
            return Sh, rw_h, up, Fs, ugx, ugy
        return Sh, rw_h, up, Fs, None, None

    for step in range(n_steps):
        track_tr = (tr_pos is not None) and (step >= transient - 300)
        S1, rw1, u1, Fs1, ugx1, ugy1 = eval_fields(pos, Gamma_hat, omega_hat, need_grid=track_tr)
        vt1 = np.column_stack([_bilinear_periodic(ugx1, tr_pos, L),
                               _bilinear_periodic(ugy1, tr_pos, L)]) if track_tr else None

        # Record EXACT instantaneous state (pos(t), vel(t), acc(t)) BEFORE advancing!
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
            vt2 = np.column_stack([_bilinear_periodic(ugx2, tp_p, L),
                                   _bilinear_periodic(ugy2, tp_p, L)])
            tr_pos = (tr_pos + 0.5 * dt * (vt1 + vt2)) % L

    if Np == 1:
        return dict(label=label, v_final=float(np.linalg.norm(vel[0])))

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
        F = np.fft.rfft(arr, n=nfft, axis=0)
        ac = np.fft.irfft(F * np.conj(F), n=nfft, axis=0)[:arr.shape[0]]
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


def verify_module4(pool):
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
    res = {r["label"]: r for r in pool.map(_run_camphor_case, jobs)}

    print(f"  Single-swimmer benchmark (alpha_bar=0.13): M=23.1 -> V_s={res['1sw-sub']['v_final']:.5f} (no swim); M=44.4 -> V_s={res['1sw-44']['v_final']:.4f} (Gouiller Fig. 4b ~1.00)")
    assert res["1sw-sub"]["v_final"] < 1e-4
    assert abs(res["1sw-44"]["v_final"] - 1.0) < 0.01

    for name in ["Gouiller-St0", "Inertial-St3", "Langmuir-Sat", "Camphor+2DNS"]:
        r = res[name]
        fl_s = f", fl_v={r['v_fl_rms']:.3f}, fl_zeta2={r['zeta2_fl']:+.3f}" if np.isfinite(r["zeta2_fl"]) else ""
        hc_s = f", max|Sav_hc2|={r['max_sav_hc2']:.4f}" if name == "Inertial-St3" else ""
        print(f"  {name:14s}: v={r['v_rms_m']:.3f}, kv={r['kv']:.2f}, ka={r['ka']:.2f}, Re_L={r['Re_L']:.1f}, "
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
    Sav_coll3 = dF_coll3 / (2.0 * np.pi * r_c * p_r * dr_b + 1e-30)
    F_r = np.pi * r_c * p_r * S3
    F_d0_th = -(1.0 - e_rest**2) * (coll_vn2_sum / T_obs) / (N * (N - 1))
    F_pred = F_d0_th + np.cumsum(dF_cont + dF_coll3)
    rel_err = float(np.linalg.norm(F_r - F_pred) / (np.linalg.norm(F_r) + 1e-12))
    eps_coll_2 = 0.5 * (N - 1) * abs(F_d0_th)
    sum3_ratio = float(abs(np.sum(dF_coll3)) / (np.sum(np.abs(dF_coll3)) + 1e-30))
    return dict(e=e_rest, n_coll=n_coll, F0_meas=float(F_r[0]), F0_th=float(F_d0_th),
                rel_err=rel_err, sav_c_far=float(np.mean(Sav_c[25:40])),
                sav_3_far=float(np.mean(Sav_coll3[25:40])),
                sav_3_mid=float(np.mean(Sav_coll3[2:12])),
                sum3_ratio=sum3_ratio,
                two_eps_coll=float(eps_coll_2), elapsed=time.time()-t0)


def verify_module5(pool):
    t0 = time.time()
    print("=" * 78)
    print("MODULE 5: Exact 2-Body + 3-Body Hard-Core Collisional Pair-Space KHM Theorem")
    print("=" * 78)
    res = {r["e"]: r for r in pool.map(_run_harddisk_case, [1.0, 0.5])}
    for e_val in [1.0, 0.5]:
        r = res[e_val]
        print(f"  Hard-Disk e={e_val:.1f} (n_coll={r['n_coll']}): F(d0^+) meas={r['F0_meas']:+.6f} vs th={r['F0_th']:+.6f} | "
              f"L2 err={r['rel_err']:.4f}, |sum dF_3|/sum|dF_3|={r['sum3_ratio']:.3f}")
        print(f"    Far-field (r in [3.5,5.0]): Sav_cont={r['sav_c_far']:+.4f}, Sav_coll3={r['sav_3_far']:+.4f} "
              f"(sum={r['sav_c_far']+r['sav_3_far']:+.4f}, expect 0; 2*eps_coll={r['two_eps_coll']:.4f}) | near-mid Sav_coll3={r['sav_3_mid']:+.4f}")

    re1, re05 = res[1.0], res[0.5]
    # Elastic e=1.0: zero contact flux, nonzero nonequilibrium 3-body transfer, global conservative integral ~ 0
    assert abs(re1["F0_meas"]) < 0.003 and abs(re1["F0_th"]) < 1e-12
    assert re1["sav_3_mid"] > 0.03 and re1["sum3_ratio"] < 0.20
    # Inelastic e=0.5: contact flux matches theory, exact full profile L2 err < 15%, far-field cancels -2*eps_coll
    assert abs(re05["F0_meas"] - re05["F0_th"]) / abs(re05["F0_th"]) < 0.18
    assert re05["rel_err"] < 0.15
    assert re05["sum3_ratio"] > 0.90
    assert abs(re05["sav_c_far"] + re05["sav_3_far"]) / re05["two_eps_coll"] < 0.15
    assert abs(abs(re05["sav_3_far"]) - re05["two_eps_coll"]) / re05["two_eps_coll"] < 0.15

    print(f"  [Module 5 PASSED in {time.time()-t0:.2f}s]\n")


def main():
    t_start = time.time()
    n_workers = min(6, os.cpu_count() or 1)
    verify_module1()
    with ProcessPoolExecutor(max_workers=n_workers) as pool:
        verify_module2(pool)
        verify_module3(pool)
        verify_module4(pool)
        verify_module5(pool)
    elapsed = time.time() - t_start
    print("=" * 78)
    print(f"ALL 5 VERIFICATION MODULES PASSED! Total wall-clock time: {elapsed:.2f}s")
    print("=" * 78)
    assert elapsed < 300.0, f"Verification exceeded 5-minute budget ({elapsed:.1f}s)"


if __name__ == "__main__":
    main()
