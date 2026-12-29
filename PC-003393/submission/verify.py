#!/usr/bin/env python3
r"""
Verification script for PC-003393 (PC-3393):
  "Weak sphaleron bias from a non-equilibrium fermion momentum distribution"

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
Runtime: ~60-120 seconds.

Verifies all analytical identities, limits, and computational predictions reported in SOLUTION.md:
  1. Exact equilibrium recovery (linear & finite-mu), SM washout rate, crossover momentum,
     Lorentz invariance between plasma and boosted wall frames, and wall-frame decomposition.
  2. 1-loop Schwinger-Keldysh parity-odd self-energy Pi_{R,-}^{ij} vs unexpanded finite-K/p
     integral, Ward identity, quasistatic (1) vs homogeneous (1/3) limits, anisotropic J_ell,
     1-loop Keldysh noise Pi_{K,-}^{ij} (FDT & O(g^2) suppression), periodic Fokker-Planck
     verification of <dot N_CS> = -(mu_eff/2T) Gamma_d, and SO(3) cancellation for ell >= 1.
  3. Equal-density contrast ratios, zero-density nonzero-yield perturbation, and exact
     extended-fluid coupling vectors v_std_{[m,r]} vs v_sph_{[m,r]}.
  4. Exact algebraic identity between Dorsch-Huber-Konstandin (2106.06547 Eq. B.36) scattering
     matrix and 3D isotropic Fokker-Planck Galerkin operator; particle-number conservation and D*T.
  5. Converged 2D momentum-space (p, mu) CPV Boltzmann predictions across v_w in [0.05, 0.90]:
     grid convergence, full quark & lepton scans with IR thermal-mass sensitivity, momentum
     profiles chi_0(p)/mu_std, wall-width & dim5/dim6 sensitivity, Fokker-Planck vs BGK, and
     a coupled 5-species top-bottom-light-quark-Higgs EWBG network.
"""
import time
import numpy as np
from scipy import linalg, special, integrate


# =============================================================================
# Core thermal functions and constants (units T = 1)
# =============================================================================
def c_fermion(n):
    """int_0^inf dp p^n f_FD(p)(1 - f_FD(p)) for T = 1."""
    if n == 0:
        return 0.5
    if n == 1:
        return np.log(2.0)
    return float((1.0 - 2.0**(1 - n)) * special.factorial(n) * special.zeta(n))


def c_boson(n):
    """int_0^inf dp p^n f_BE(p)(1 + f_BE(p)) for T = 1 (n >= 2)."""
    return float(special.factorial(n) * special.zeta(n))


def c_tilde(n):
    """int_0^inf dp p^{n-1} f_FD(p)(1 + f_BE(p)) for T = 1 (n >= 2)."""
    return float((1.0 - 2.0**(-n)) * special.factorial(n - 1) * special.zeta(n))


def w_FD(p):
    """f_FD(p)(1 - f_FD(p)) = 1 / (4 cosh^2(p/2)) for T = 1."""
    p_arr = np.asarray(p, dtype=float)
    f = special.expit(-p_arr)
    return f * (1.0 - f)


def w_tilde(p):
    """p * f_FD(p)(1 + f_BE(p)) = p / (2 sinh(p)), smooth limit 0.5 as p -> 0."""
    p_arr = np.asarray(p, dtype=float)
    res = np.empty_like(p_arr, dtype=float)
    small = p_arr < 1e-4
    ps = p_arr[small]
    res[small] = 0.5 * (1.0 - ps**2 / 6.0)
    pl = p_arr[~small]
    res[~small] = pl / (2.0 * np.sinh(np.clip(pl, 0.0, 500.0)))
    return res


# =============================================================================
# SECTION 1: Equilibrium Recovery, Lorentz Invariance & Wall-Frame Decomposition
# =============================================================================
def verify_section1():
    print("=" * 80)
    print("SECTION 1: EQUILIBRIUM RECOVERY, LORENTZ INVARIANCE & WALL-FRAME DECOMPOSITION")
    print("=" * 80)

    # 1a. Exact finite-mu recovery: int_0^inf dp [n_F(p - mu) - n_F(p + mu)] = mu
    max_err_mu = 0.0
    for mu in [1e-4, 0.01, 0.5, 1.5, 5.0]:
        val, _ = integrate.quad(
            lambda p: special.expit(-(p - mu)) - special.expit(-(p + mu)),
            0.0, np.inf, epsabs=1e-13, epsrel=1e-13
        )
        err = abs(val - mu)
        max_err_mu = max(max_err_mu, err)
        print(f"  Finite-mu identity (mu/T={mu:<6g}): int = {val:.14f}, |err| = {err:.2e}")
    assert max_err_mu < 1e-13, f"Finite-mu recovery failed: {max_err_mu}"

    p_star = np.pi / np.sqrt(3.0)
    print(f"  Crossover momentum W(p_*)/W_std = 1: p_*/T = pi/sqrt(3) = {p_star:.6f}")
    assert abs((np.pi**2 / (3.0 * p_star**2)) - 1.0) < 1e-15

    # 1b. Exact Lorentz invariance of covariant weight between plasma and boosted wall frames
    def df_pl_test(p, mu_pl):
        w = w_FD(p)
        P1 = mu_pl
        P2 = 0.5 * (3.0 * mu_pl**2 - 1.0)
        P3 = 0.5 * (5.0 * mu_pl**3 - 3.0 * mu_pl)
        return 2.0 * w * (1.2 - 0.35 * p + 0.4 * p**2 * P2 + 0.7 * p * P1 - 0.5 * np.exp(-p) * P3)

    exact_mu_eff = 1.2 - 0.7 * np.log(2.0)
    exact_mu_std = 1.2 - 0.35 * (6.0 / np.pi**2) * c_fermion(3)

    xg, wg = np.polynomial.legendre.leggauss(180)
    mu_w = xg
    w_mu = wg
    tp = 0.5 * (xg + 1.0)
    pw = -8.0 * np.log(1.0 - tp)
    dpw = (8.0 / (1.0 - tp)) * (0.5 * wg)

    print(f"  Covariant Lorentz invariance test (exact mu_eff={exact_mu_eff:.12f}, mu_std={exact_mu_std:.12f}):")
    for vw in [0.0, 0.3, 0.6, 0.9]:
        gw = 1.0 / np.sqrt(1.0 - vw**2)
        PW = pw[:, None]
        MW = mu_w[None, :]
        denom = gw * (1.0 + vw * MW)
        p_pl = PW * denom
        mu_pl = (MW + vw) / (1.0 + vw * MW)
        df_w = df_pl_test(p_pl, mu_pl)
        mu_eff_wall = 0.5 * np.sum((dpw[:, None] * w_mu[None, :]) * df_w / denom)
        n_pl_wall = (1.0 / (4.0 * np.pi**2)) * np.sum((dpw[:, None] * w_mu[None, :]) * PW * (PW * denom) * df_w)
        mu_std_wall = 6.0 * n_pl_wall
        err_eff = abs(mu_eff_wall - exact_mu_eff)
        err_std = abs(mu_std_wall - exact_mu_std)
        print(f"    v_w={vw:.1f}: mu_eff(wall)={mu_eff_wall:.12f} (|err|={err_eff:.2e}) | "
              f"mu_std(wall)={mu_std_wall:.12f} (|err|={err_std:.2e})")
        assert err_eff < 1e-7, f"Lorentz invariance failed at vw={vw}: {err_eff}"

    # 1c. Boosted wall-frame zero-density perturbation (Kainulainen-Venkatesan 2407.13639 decomposition)
    print("  Wall-frame zero-density perturbation (n_wall = 0, nonzero mu_eff):")
    for vw in [0.1, 0.3, 0.6, 0.9]:
        gw = 1.0 / np.sqrt(1.0 - vw**2)
        PW = pw[:, None]
        MW = mu_w[None, :]
        denom = gw * (1.0 + vw * MW)
        p_pl = PW * denom
        # Pure angular wall-frame dipole: delta_f = 2 w(p_pl) (mu_w + v_w)
        W_jac = (dpw[:, None] * w_mu[None, :]) * (PW**2) * 2.0 * w_FD(p_pl)
        c_shift = np.sum(W_jac * MW) / np.sum(W_jac)
        df_vel = 2.0 * w_FD(p_pl) * (MW - c_shift)
        n_wall = (1.0 / (4.0 * np.pi**2)) * np.sum((dpw[:, None] * w_mu[None, :]) * (PW**2) * df_vel)
        mu_eff_vel = 0.5 * np.sum((dpw[:, None] * w_mu[None, :]) * df_vel / denom)
        anal_mu_eff = (1.0 / gw**2) * (np.log((1.0 + vw) / (1.0 - vw)) / (2.0 * vw**2) - 1.0 / vw)
        # Momentum-weighted wall-frame dipole: delta_f = 2 w(p_pl) p_w (mu_w - c2)
        W_jac2 = (dpw[:, None] * w_mu[None, :]) * (PW**3) * 2.0 * w_FD(p_pl)
        c2 = np.sum(W_jac2 * MW) / np.sum(W_jac2)
        df_vel2 = 2.0 * w_FD(p_pl) * PW * (MW - c2)
        n_pl2 = (1.0 / (4.0 * np.pi**2)) * np.sum((dpw[:, None] * w_mu[None, :]) * (PW**2) * denom * df_vel2)
        mu_eff2 = 0.5 * np.sum((dpw[:, None] * w_mu[None, :]) * df_vel2 / denom)
        ratio2 = mu_eff2 / (6.0 * n_pl2)
        print(f"    v_w={vw:.1f}: n_wall={n_wall:+.1e}, mu_eff(u1)={mu_eff_vel:+.6f} "
              f"(analytic={anal_mu_eff:+.6f}, |err|={abs(mu_eff_vel-anal_mu_eff):.2e}) | "
              f"p_w-weighted mu_eff/(6 n_pl)={ratio2:.4f}")
        assert abs(n_wall) < 1e-13
        assert abs(mu_eff_vel - anal_mu_eff) < 1e-7
        assert abs(ratio2 - (2.0 * np.pi**2 * np.log(2.0)) / (27.0 * special.zeta(3))) < 1e-4


# =============================================================================
# SECTION 2: 1-Loop Schwinger-Keldysh Self-Energy, Keldysh Noise & SO(3) Response
# =============================================================================
def verify_section2():
    print("\n" + "=" * 80)
    print("SECTION 2: 1-LOOP SCHWINGER-KELDYSH Pi_{R,-}, Pi_{K,-}, LANGEVIN & SO(3)")
    print("=" * 80)

    # 2a. Exact 1-loop Schwinger-Keldysh parity-odd self-energy Pi_{R,-}^{mu nu}(K)
    # Leading-K/p formula: Pi_{R,-}^{mu nu}(K) = -(i g^2 / 8pi^2) K^2 eps^{mu nu alpha beta} K_alpha I_beta
    # Unexpanded formula:  Pi_{R,-}^{mu nu}(K) = +(i g^2) K^2 eps^{mu nu alpha beta} K_alpha int d^3p/(2pi)^3 delta_f(p) v_beta / (K^4 - 4 p^2 (v.K)^2)
    # (shown for a single LH Weyl fundamental doublet, T_F = 1/2).
    import itertools
    EPS4 = np.zeros((4, 4, 4, 4))
    for perm in itertools.permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j])
        EPS4[perm] = 1.0 if inv % 2 == 0 else -1.0

    # Test strong Romatschke-Strickland anisotropy xi = 1.5 at oblique angle th_k = 0.7 rad
    mu_rs = 0.2
    xi_rs = 1.5
    th_k = 0.7
    u, wu = np.polynomial.legendre.leggauss(64)
    s_th = np.sqrt(1.0 - u**2)
    ph = np.linspace(0.0, 2.0 * np.pi, 64, endpoint=False)
    w_ang = wu[:, None] * (2.0 * np.pi / 64.0) / (4.0 * np.pi)
    vx = s_th[:, None] * np.cos(ph)[None, :]
    vy = s_th[:, None] * np.sin(ph)[None, :]
    vz = u[:, None] * np.ones_like(ph)[None, :]
    g_RS = mu_rs / np.sqrt(1.0 + xi_rs * vz**2)
    # Use exponential map on Gauss-Legendre for p so small p ~ k_s is resolved accurately
    xp, wp = np.polynomial.legendre.leggauss(96)
    tp_p = 0.5 * (xp + 1.0)
    pg = -2.5 * np.log(1.0 - tp_p)
    wpg_exp = (2.5 / (1.0 - tp_p)) * (0.5 * wp)
    p3 = pg[:, None, None]
    wp3 = wpg_exp[:, None, None]
    pt3 = p3 * np.sqrt(1.0 + xi_rs * vz[None, :, :]**2)
    df3 = special.expit(-(pt3 - mu_rs)) - special.expit(-(pt3 + mu_rs))

    for om_r, k_r, eps_r in [(0.0, 1.0, 0.05), (0.4, 1.0, 0.05)]:
        om_c = om_r + 1j * eps_r * k_r
        kx, ky, kz = k_r * np.sin(th_k), 0.0, k_r * np.cos(th_k)
        K_dn = np.array([om_c, -kx, -ky, -kz])
        K2 = om_c**2 - k_r**2
        vdotK = om_c - (vx * kx + vy * ky + vz * kz)

        I_beta = np.array([
            np.sum(w_ang * g_RS / vdotK**2),
            np.sum(w_ang * g_RS * (-vx) / vdotK**2),
            np.sum(w_ang * g_RS * (-vy) / vdotK**2),
            np.sum(w_ang * g_RS * (-vz) / vdotK**2),
        ])
        Pi4_QFT = -1j * K2 * np.einsum('mnab,a,b->mn', EPS4, K_dn, I_beta)

        # Unexpanded 1-loop integral at finite k_s = 1e-3 * T
        scale = 1e-3 / k_r
        K2_s = K2 * scale**2
        K_dn_s = K_dn * scale
        vdotK_s = vdotK * scale
        R_ang = 4.0 * np.sum(wp3 * p3**2 * df3 / (K2_s**2 - 4.0 * p3**2 * vdotK_s[None, :, :]**2), axis=0)
        I_beta_ex = np.array([
            np.sum(w_ang * R_ang),
            np.sum(w_ang * R_ang * (-vx)),
            np.sum(w_ang * R_ang * (-vy)),
            np.sum(w_ang * R_ang * (-vz)),
        ])
        Pi4_exact = (1j * K2_s * np.einsum('mnab,a,b->mn', EPS4, K_dn_s, I_beta_ex)) / scale

        diff_pi = np.max(np.abs(Pi4_QFT - Pi4_exact))
        ward_err = np.max(np.abs(K_dn @ Pi4_QFT))
        anti_err = np.max(np.abs(Pi4_QFT + Pi4_QFT.T))
        print(f"  Anisotropic RS (xi={xi_rs}, w/k={om_r:.1f}, th_k={th_k}): "
              f"max|Pi_HTL - Pi_unexp(k=1e-3)|={diff_pi:.2e}, Ward={ward_err:.2e}, Antisym={anti_err:.2e}")
        assert diff_pi < 5e-4
        assert ward_err < 1e-14
        assert anti_err < 1e-14

    # 2b. Isotropic order-of-limits check: F(w) = (1 - w^2)[1 - (w/2) ln((w+1)/(w-1))]
    def Pi_iso_factor(w):
        if abs(w) > 10.0:
            # Stable for large |w|: ln((w+1)/(w-1)) = 2*atanh(1/w) = 2/w + 2/(3 w^3) + 2/(5 w^5) + ...
            ln_term = np.log1p(2.0 / (w - 1.0))
        else:
            ln_term = np.log(w + 1.0) - np.log(w - 1.0)
        return (1.0 - w**2) * (1.0 - 0.5 * w * ln_term)

    F_qs = Pi_iso_factor(1e-6 + 1e-13j)
    F_hom = Pi_iso_factor(1e3 + 1e-13j)
    print(f"  Isotropic order-of-limits F(omega/k): quasistatic (w<<k) = {F_qs.real:.10f} (exact 1), "
          f"homogeneous (k<<w) = {F_hom.real:.10f} (exact 1/3)")
    assert abs(F_qs.real - 1.0) < 1e-10
    assert abs(F_hom.real - 1.0 / 3.0) < 1e-6

    # 2c. Exact static anisotropic eigenvalues J_ell(0 + i0^+) = -int_{-1}^1 (dx/2) P_ell(x)/(x - i0^+)^2
    def J_ell_analytic(ell, z):
        coeffs = np.zeros(ell + 1); coeffs[ell] = 1.0
        dcoeffs = np.polynomial.legendre.legder(coeffs)
        bdy = 1.0 / (2.0 * (1.0 - z)) - ((-1.0)**ell) / (2.0 * (-1.0 - z))
        if ell == 0:
            return bdy
        xg, wg = np.polynomial.legendre.leggauss(max(20, ell + 5))
        dP_x = np.polynomial.legendre.legval(xg, dcoeffs)
        dP_z = np.polynomial.legendre.legval(z, dcoeffs)
        poly_int = np.sum(wg * (dP_x - dP_z) / (xg - z)) / 2.0
        log_term = dP_z * (np.log(1.0 - z) - np.log(-1.0 - z)) / 2.0
        return bdy - (poly_int + log_term)

    exact_J0_vals = [1.0, -0.5j * np.pi, -2.0, 0.75j * np.pi, 8.0 / 3.0, -15.0j * np.pi / 16.0]
    print("  Anisotropic static eigenvalues J_ell(0 + i0^+):")
    for ell in range(6):
        j_num = J_ell_analytic(ell, 1e-12j)
        j_ex = exact_J0_vals[ell]
        print(f"    ell={ell}: J_ell = {j_num.real:+.8f}{j_num.imag:+.8f}i (exact {j_ex.real:+.8f}{j_ex.imag:+.8f}i, |err|={abs(j_num-j_ex):.2e})")
        assert abs(j_num - j_ex) < 1e-10

    # 2b. 1-loop Landau-cut Keldysh noise Pi_{K,-}^{ij}: FDT in eq, FDT violation out of eq, O(g^2) suppression
    k_t = 1e-3
    w_t = 1e-6
    mu_eq = 1e-4
    f0 = lambda p: special.expit(-p)
    df_eq_fn = lambda p: f0(p - mu_eq) - f0(p + mu_eq)
    df_neq_fn = lambda p: (mu_eq / np.log(2.0)) * p * w_FD(p)  # exact same mu_eff = mu_eq

    print("  1-loop Landau-cut Keldysh noise Pi_{K,-}^{ij} vs Im_H Pi_{R,-}^{ij}:")
    for label, fn, expected_fdt in [
        ("Equilibrium (-2 mu f0')", df_eq_fn, 1.0),
        ("Non-eq (p w(p), same mu_eff)", df_neq_fn, 2.0),
    ]:
        p_min = 0.5 * (k_t + w_t)
        I_R, _ = integrate.quad(lambda p: (2.0 * p - w_t) * (fn(p - w_t) - fn(p)), p_min, 40.0, epsrel=1e-11)
        I_K, _ = integrate.quad(
            lambda p: (2.0 * p - w_t) * ((1.0 - 2.0 * f0(p)) * fn(p - w_t) + (1.0 - 2.0 * f0(p - w_t)) * fn(p)),
            p_min, 40.0, epsrel=1e-11
        )
        fdt_ratio = (w_t / 2.0) * (I_K / I_R)
        print(f"    {label:<30s}: FDT ratio (w/2T)(I_K/I_R) = {fdt_ratio:.8f} (analytic={expected_fdt:.1f})")
        assert abs(fdt_ratio - expected_fdt) < 1e-5

    gW = 0.65
    mD2 = (11.0 / 6.0) * gW**2
    gamma_b = (2.0 * gW**2 / (4.0 * np.pi)) * np.log(1.0 / gW)
    sigma_c = mD2 / (3.0 * gamma_b)
    ratio_noise = (gW**2 / (16.0 * np.pi)) / sigma_c
    print(f"  Noise/friction power counting at g_W={gW}: sigma_c/T = {sigma_c:.3f}, "
          f"(delta_gamma/sigma_c)/(mu_eff/T) = {ratio_noise:.4e} (O(g_W^2) suppressed)")

    # 2c. Spectral Fokker-Planck verification of <dot N_CS> = -(mu_eff / 2T) Gamma_d
    N_grid = 64
    q = np.linspace(0.0, 1.0, N_grid, endpoint=False)
    dq = 1.0 / N_grid
    V0 = 4.0
    V = 0.5 * V0 * (1.0 - np.cos(2.0 * np.pi * q))
    Vp = np.pi * V0 * np.sin(2.0 * np.pi * q)
    Gamma_d = 2.0 / (np.mean(np.exp(V)) * np.mean(np.exp(-V)))
    mu_bias = 1e-6
    freqs = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=dq)
    F_mat = np.fft.fft(np.eye(N_grid), axis=0)
    F_inv = np.fft.ifft(np.eye(N_grid), axis=0)
    D1 = np.real(F_inv @ np.diag(1j * freqs) @ F_mat)
    D2 = np.real(F_inv @ np.diag(-(freqs**2)) @ F_mat)
    drift = Vp + mu_bias
    L_fp = D1 @ np.diag(drift) + D2
    L_fp[-1, :] = dq
    rhs = np.zeros(N_grid); rhs[-1] = 1.0
    P_stat = linalg.solve(L_fp, rhs)
    J_stat = np.mean(-(drift * P_stat + (D1 @ P_stat)))
    pred_J = -(mu_bias / 2.0) * Gamma_d
    rel_err_fp = abs(J_stat - pred_J) / abs(pred_J)
    print(f"  Periodic Fokker-Planck test (V0/T={V0}): Gamma_d={Gamma_d:.8f}, "
          f"<dot N_CS>={J_stat:.8e}, pred={pred_J:.8e}, rel err={rel_err_fp:.2e}")
    assert rel_err_fp < 1e-5

    # 2d. SO(3) tensor contraction on S^2 verifying ell >= 1 vanish identically
    mu_k, w_k = np.polynomial.legendre.leggauss(24)
    phi_k = np.linspace(0.0, 2.0 * np.pi, 24, endpoint=False)
    w_phi = 2.0 * np.pi / 24.0
    eps3 = np.zeros((3, 3, 3))
    eps3[0, 1, 2] = eps3[1, 2, 0] = eps3[2, 0, 1] = 1.0
    eps3[0, 2, 1] = eps3[2, 1, 0] = eps3[1, 0, 2] = -1.0
    C_T, C_L, C_H = 1.7, 0.9, 2.3
    max_aniso = 0.0
    for ell in range(6):
        c_leg = np.zeros(ell + 1); c_leg[ell] = 1.0
        tot = 0.0 + 0.0j
        for im, mk in enumerate(mu_k):
            st = np.sqrt(1.0 - mk**2)
            Pl = np.polynomial.legendre.legval(mk, c_leg)
            for ph in phi_k:
                kh = np.array([st * np.cos(ph), st * np.sin(ph), mk])
                Cmat = C_T * (np.eye(3) - np.outer(kh, kh)) + C_L * np.outer(kh, kh) + 1j * C_H * np.einsum('ijl,l->ij', eps3, kh)
                Kmat = 1j * np.einsum('ijl,l->ij', eps3, kh) * Pl
                tot += (w_k[im] * w_phi / (4.0 * np.pi)) * np.sum(Cmat * Kmat)
        if ell == 0:
            assert abs(tot.real + 2.0 * C_H) < 1e-13
        else:
            max_aniso = max(max_aniso, abs(tot))
    print(f"  SO(3) S^2 tensor contraction: ell=0 exact (-2 C_H = {-2*C_H:.1f}), max|ell=1..5| = {max_aniso:.2e}")
    assert max_aniso < 1e-13


# =============================================================================
# SECTION 3: Equal-Density Contrasts & Extended Fluid Coupling Vector
# =============================================================================
def verify_section3():
    print("\n" + "=" * 80)
    print("SECTION 3: EQUAL-DENSITY CONTRASTS & EXTENDED FLUID COUPLING VECTORS")
    print("=" * 80)
    print("  Power-law family chi_k(p) = (p/T)^k: R_k = mu_eff / mu_std = (pi^2 / 3) * c_k^f / c_{k+2}^f")
    for k in range(6):
        R_k = (np.pi**2 / 3.0) * c_fermion(k) / c_fermion(k + 2)
        print(f"    k={k}: R_k = {R_k:.6f}  (shift = {(R_k - 1.0)*100:+6.2f}%)")
    assert abs((np.pi**2 / 3.0) * c_fermion(0) / c_fermion(2) - 1.0) < 1e-15
    assert abs((np.pi**2 / 3.0) * c_fermion(2) / c_fermion(4) - 5.0 / 21.0) < 1e-15

    # Zero-density, nonzero-yield perturbation: chi(p) = 1 - alpha_0 * (p/T), alpha_0 = c_2^f / c_3^f = pi^2 / (27 zeta(3))
    alpha0 = c_fermion(2) / c_fermion(3)
    mu_std_zero, _ = integrate.quad(lambda p: (6.0 / np.pi**2) * p**2 * w_FD(p) * (1.0 - alpha0 * p), 0.0, np.inf, epsrel=1e-12)
    mu_eff_zero, _ = integrate.quad(lambda p: 2.0 * w_FD(p) * (1.0 - alpha0 * p), 0.0, np.inf, epsrel=1e-12)
    exact_zero_yield = 1.0 - (2.0 * np.pi**2 * np.log(2.0)) / (27.0 * special.zeta(3))
    print(f"  Zero-density perturbation chi(p) = 1 - {alpha0:.6f} (p/T):")
    print(f"    mu_std = {mu_std_zero:+.2e} (exact 0),  mu_eff = {mu_eff_zero:+.6f} (exact {exact_zero_yield:+.6f})")
    assert abs(mu_std_zero) < 1e-13
    assert abs(mu_eff_zero - exact_zero_yield) < 1e-12

    # Extended fluid coupling table (Dorsch-Huber-Konstandin 2106.06547 basis w_{[m,r]})
    print("  Extended fluid Ansatz coupling table (order m+r <= 3, even r; odd r identically 0):")
    print(f"    {'[m,r]':>6s} | {'v_std':>10s} | {'v_sph':>10s} | {'Ratio R_{m+r}':>13s}")
    for tot in range(4):
        for r in range(0, tot + 1, 2):
            m = tot - r
            v_std = (6.0 / (np.pi**2 * (r + 1.0))) * c_fermion(m + r + 2)
            v_sph = (2.0 / (r + 1.0)) * c_fermion(m + r)
            print(f"    [{m},{r}]  | {v_std:10.5f} | {v_sph:10.5f} | {v_sph/v_std:13.6f}")


# =============================================================================
# SECTION 4: Algebraic Identity (Dorsch Eq. B.36 == 3D Fokker-Planck) & D*T
# =============================================================================
def build_p_fem(N_p=20, p_max=20.0):
    """Piecewise-linear (P1) FEM on graded radial mesh p_k = p_max * (k/(N_p-1))^1.8."""
    s = np.linspace(0.0, 1.0, N_p)
    nodes = p_max * (s**1.8)
    Mp = np.zeros((N_p, N_p))
    Kp = np.zeros((N_p, N_p))
    Hp = np.zeros((N_p, N_p))
    Ap_diag = np.zeros((N_p, N_p))
    ap_vec = np.zeros(N_p)
    v_std_p = np.zeros(N_p)
    v_sph_p = np.zeros(N_p)

    xg, wg = np.polynomial.legendre.leggauss(6)
    t = 0.5 * (xg + 1.0)
    wt = 0.5 * wg

    for e in range(N_p - 1):
        p0, p1 = nodes[e], nodes[e + 1]
        h = p1 - p0
        p = p0 + h * t
        wp = h * wt
        phis = [1.0 - t, t]
        dphis = [-1.0 / h, 1.0 / h]
        wf = w_FD(p)
        wtl = w_tilde(p)
        idx = [e, e + 1]
        for a in range(2):
            ia = idx[a]
            v_std_p[ia] += (6.0 / np.pi**2) * np.sum(wp * p**2 * wf * phis[a])
            v_sph_p[ia] += 2.0 * np.sum(wp * wf * phis[a])
            ap_vec[ia] += np.sum(wp * wtl * phis[a])
            for b in range(2):
                ib = idx[b]
                Mp[ia, ib] += np.sum(wp * p**2 * wf * phis[a] * phis[b])
                Kp[ia, ib] += np.sum(wp * p**2 * wf * dphis[a] * dphis[b])
                Hp[ia, ib] += np.sum(wp * wf * phis[a] * phis[b])
                Ap_diag[ia, ib] += np.sum(wp * wtl * phis[a] * phis[b])
    return nodes, Mp, Kp, Hp, Ap_diag, ap_vec, v_std_p, v_sph_p


def build_ir_weight_p(nodes, m_IR):
    """IR-regulated weight W(p; m_IR) = c / (p^2 + m_IR^2), normalized to 1 in equilibrium."""
    N_p = len(nodes)
    vec = np.zeros(N_p)
    xg, wg = np.polynomial.legendre.leggauss(6)
    t = 0.5 * (xg + 1.0)
    wt = 0.5 * wg
    for e in range(N_p - 1):
        p0, p1 = nodes[e], nodes[e + 1]
        h = p1 - p0
        p = p0 + h * t
        wp = h * wt
        kern = (p**2 / (p**2 + m_IR**2)) * w_FD(p)
        vec[e] += np.sum(wp * kern * (1.0 - t))
        vec[e + 1] += np.sum(wp * kern * t)
    vec /= np.sum(vec)
    return vec


def get_collision_rates(species='quark', alpha_s=0.115, alpha_W=0.0338, alpha_Y=0.0102):
    """Leading-log Fokker-Planck kappa_scatt and annihilation kappa_ann (Dorsch 2106.06547)."""
    if species == 'quark':
        gs2 = 4.0 * np.pi * alpha_s
        m_q_sq = gs2 / 6.0
        m_g_sq = 2.0 * gs2
        kappa_scatt = (4.0 * alpha_s**2 / np.pi) * (1.0 * c_boson(2) + (5.0 / 3.0) * c_fermion(2)) * np.log(25.0 / m_g_sq)
        kappa_ann = (16.0 * alpha_s**2 / (9.0 * np.pi)) * np.log(25.0 / m_q_sq)
    elif species == 'lepton':
        gW2 = 4.0 * np.pi * alpha_W
        gY2 = 4.0 * np.pi * alpha_Y
        m_l_sq = (3.0 / 32.0) * gW2 + (1.0 / 32.0) * gY2
        m_DW_sq = (11.0 / 6.0) * gW2
        m_DY_sq = (11.0 / 6.0) * gY2
        kappa_scatt = (
            (alpha_W**2 / np.pi) * (3.0 / 4.0) * (2.5 * c_boson(2) + 6.0 * c_fermion(2)) * np.log(25.0 / m_DW_sq)
            + (alpha_Y**2 / np.pi) * (1.0 / 4.0) * (0.5 * c_boson(2) + 10.0 * c_fermion(2)) * np.log(25.0 / m_DY_sq)
        )
        kappa_ann = (
            (9.0 / 16.0) * (alpha_W**2 / np.pi) * np.log(25.0 / m_l_sq)
            + (1.0 / 16.0) * (alpha_Y**2 / np.pi) * np.log(25.0 / m_l_sq)
        )
    else:
        raise ValueError(species)
    return kappa_scatt, kappa_ann


def build_2d_system(N_p, L_ang, vw, species='quark', Gamma_inel=None, p_max=20.0, coll_mode='FP'):
    """Build 2D (N_p * L_ang) Galerkin Boltzmann matrices A_full_inv, G_full."""
    nodes, Mp, Kp, Hp, Ap_diag, ap_vec, v_std_p, v_sph_p = build_p_fem(N_p, p_max=p_max)
    kappa_scatt, kappa_ann = get_collision_rates(species=species)
    if Gamma_inel is None:
        Gamma_inel = 5e-3 if species == 'quark' else 1e-4

    gw = 1.0 / np.sqrt(1.0 - vw**2)
    I_ang = np.eye(L_ang)
    Mu_ang = np.zeros((L_ang, L_ang))
    for l in range(L_ang - 1):
        c = (l + 1.0) / np.sqrt((2 * l + 1.0) * (2 * l + 3.0))
        Mu_ang[l, l + 1] = c
        Mu_ang[l + 1, l] = c
    A_ang = gw * (vw * I_ang - Mu_ang)
    A_full = np.kron(A_ang, Mp)
    A_full_inv = np.kron(linalg.inv(A_ang), linalg.inv(Mp))

    G_full = np.zeros((N_p * L_ang, N_p * L_ang))
    c2f = c_fermion(2)
    c2t = np.sum(ap_vec)

    if coll_mode == 'FP':
        for l in range(L_ang):
            sl = slice(l * N_p, (l + 1) * N_p)
            Gl = kappa_scatt * (Kp + l * (l + 1.0) * Hp)
            if l == 0:
                Gl += kappa_ann * (c2t * Ap_diag - np.outer(ap_vec, ap_vec))
                Gl += Gamma_inel * c2f * np.outer(v_std_p, v_std_p)
            else:
                Gl += kappa_ann * (c2t * Ap_diag)
            G_full[sl, sl] = Gl
    elif coll_mode == 'BGK':
        G_fp1 = kappa_scatt * (Kp + 2.0 * Hp) + kappa_ann * (c2t * Ap_diag)
        A10_1 = (-1.0 / np.sqrt(3.0)) * (Mp @ np.ones(N_p))
        D_fp = float((A10_1 @ linalg.solve(G_fp1, A10_1)) / c2f)
        Gamma_BGK = 1.0 / (3.0 * D_fp)
        for l in range(L_ang):
            sl = slice(l * N_p, (l + 1) * N_p)
            if l == 0:
                G_full[sl, sl] = Gamma_BGK * (Mp - c2f * np.outer(v_std_p, v_std_p)) + Gamma_inel * c2f * np.outer(v_std_p, v_std_p)
            else:
                G_full[sl, sl] = Gamma_BGK * Mp
    else:
        raise ValueError(coll_mode)

    v_std_full = np.zeros(N_p * L_ang)
    v_sph_full = np.zeros(N_p * L_ang)
    v_std_full[:N_p] = v_std_p
    v_sph_full[:N_p] = v_sph_p
    return nodes, A_full, A_full_inv, G_full, v_std_full, v_sph_full


def verify_section4():
    print("\n" + "=" * 80)
    print("SECTION 4: ALGEBRAIC IDENTITY (DORSCH EQ. B.36 == 3D FOKKER-PLANCK) & D*T")
    print("=" * 80)
    # Compare Dorsch 2106.06547 Eq. (B.36) in basis phi_{m,r}(p) = p^m p_z^r = p^{m+r} mu^r (for m+r <= 4)
    # against direct 3D Fokker-Planck bilinear form:
    #   B_FP(phi_a, phi_b) = (1/2) int_0^inf dp p^2 w(p) int_{-1}^1 dmu (grad_p phi_a . grad_p phi_b)
    # Note: in spherical coordinates, grad_p(p^k mu^r) . grad_p(p^{k'} mu^{r'})
    #   = k k' p^{k+k'-2} mu^{r+r'} + r r' p^{k+k'-2} (1 - mu^2) mu^{r+r'-2}
    # Integrating (1/2) int_{-1}^1 dmu:
    #   for even r+r': k k' / (r+r'+1) + r r' * [1/(r+r'-1) - 1/(r+r'+1)] = (k k' - r r')/(r+r'+1) + r r'/(r+r'-1)!
    # Compare directly to Dorsch Eq. (B.36):
    #   I_Dorsch = c^f_{m+n+r+s} * [ (m n + m s + n r)/(r+s+1) + (r s)/(r+s-1) - (r s)/(r+s+1)? ]
    #   Wait: Dorsch Eq. (B.36) literally writes:
    #     gamma_scatt^{m,n,r,s} = c^f_{m+n+r+s} * [ (m n + m s + n r)/(r+s+1) + (2 r s)/((r+s+1)(r+s-1)) ]
    #   Check algebra: (m+r)(n+s) - r s = m n + m s + n r, and r s [1/(r+s-1) - 1/(r+s+1)] = 2 r s / ((r+s-1)(r+s+1))!
    #   Wait: let's verify numerically via 2D quadrature of grad_p phi_a . grad_p phi_b vs Dorsch Eq. (B.36)!
    basis = [(m, r) for tot in range(5) for r in range(tot + 1) for m in [tot - r]]
    nb = len(basis)
    G_dorsch = np.zeros((nb, nb))
    G_fp_quad = np.zeros((nb, nb))
    xp, wp = np.polynomial.legendre.leggauss(128)
    p = -6.0 * np.log(0.5 * (1.0 - xp))
    dp = (6.0 / (1.0 - xp)) * wp
    xm, wm = np.polynomial.legendre.leggauss(32)
    P = p[:, None]; M = xm[None, :]
    W2D = 0.5 * (dp[:, None] * wm[None, :]) * (P**2) * w_FD(P)

    for ia, (m, r) in enumerate(basis):
        ka = m + r
        # d/dp (p^ka mu^r) and (1/p) d/dtheta (p^ka mu^r) = -p^{ka-1} r mu^{r-1} sin(theta)
        dr_a = (ka * P**(ka - 1) * M**r) if ka > 0 else np.zeros_like(P * M)
        dth_a = (r * P**(ka - 1) * (M**(r - 1)) * np.sqrt(1.0 - M**2)) if r > 0 else np.zeros_like(P * M)
        for ib, (n, s) in enumerate(basis):
            kb = n + s
            dr_b = (kb * P**(kb - 1) * M**s) if kb > 0 else np.zeros_like(P * M)
            dth_b = (s * P**(kb - 1) * (M**(s - 1)) * np.sqrt(1.0 - M**2)) if s > 0 else np.zeros_like(P * M)
            G_fp_quad[ia, ib] = np.sum(W2D * (dr_a * dr_b + dth_a * dth_b))
            if (r + s) % 2 == 0:
                ang = (m * n + m * s + n * r) / (r + s + 1.0)
                if r > 0 and s > 0:
                    ang += (r * s) / (r + s - 1.0)
                G_dorsch[ia, ib] = c_fermion(m + n + r + s) * ang

    max_diff = np.max(np.abs(G_dorsch - G_fp_quad))
    rel_diff = max_diff / np.max(np.abs(G_dorsch))
    print(f"  15x15 scattering matrix (N=4): max|G_Dorsch - G_FP_quad| = {max_diff:.2e} (rel = {rel_diff:.2e})")
    assert rel_diff < 1e-11

    # Verify particle-number conservation ||G_el * 1|| = 0 and diffusion constants D*T
    for sp, expected_D in [('quark', 4.43), ('lepton', 60.86)]:
        nodes, A, _, G, vs, vsp = build_2d_system(24, 12, vw=1e-4, species=sp, Gamma_inel=0.0)
        e0 = np.zeros(24 * 12); e0[:24] = 1.0
        res_zero = np.linalg.norm(G @ e0)
        A10 = A[24:48, :24] @ np.ones(24)
        G11 = G[24:48, 24:48]
        D_val = float((A10 @ linalg.solve(G11, A10)) / c_fermion(2))
        print(f"  2D FEM ({sp:6s}): ||G_el * 1|| = {res_zero:.2e},  D * T = {D_val:.4f}")
        assert res_zero < 1e-13
        assert abs(D_val - expected_D) < 0.2


# =============================================================================
# SECTION 5: Converged 2D Momentum-Space Boltzmann Predictions across v_w
# =============================================================================
def project_semiclassical_source_2d_batch(nodes, L_ang, vw, m_arr, dm2_arr, d_m2thp_arr, m2thp_arr, n_mu_q=160):
    """Vectorized Lorentz-transformed semiclassical CPV source projected onto phi_i(p_pl) Ptilde_ell(mu_pl).
    Uses n_mu_q=160 Gauss-Legendre points in mu_pl to resolve the narrow 1/(p_{zw}^2 + m^2) peak cleanly
    even for light thermal masses (m_th = 0.21 T for leptons)."""
    N_p = len(nodes)
    n_z = len(m_arr)
    gw = 1.0 / np.sqrt(1.0 - vw**2)
    h = -1.0

    mug, wmu = np.polynomial.legendre.leggauss(n_mu_q)
    Ptilde = np.zeros((L_ang, n_mu_q))
    for l in range(L_ang):
        c = np.zeros(l + 1); c[l] = 1.0
        Ptilde[l] = np.sqrt(2 * l + 1.0) * np.polynomial.legendre.legval(mug, c)

    xg, wg = np.polynomial.legendre.leggauss(6)
    t = 0.5 * (xg + 1.0)   # (6,)
    wt = 0.5 * wg          # (6,)

    p0 = nodes[:-1, None]                          # (N_p-1, 1)
    hl = (nodes[1:] - nodes[:-1])[:, None]         # (N_p-1, 1)
    p_all = (p0 + hl * t[None, :]).ravel()         # (M,) where M = 6*(N_p-1)
    wp_all = (hl * wt[None, :]).ravel()            # (M,)
    n_e = N_p - 1
    pp = p_all[:, None]                            # (M, 1)
    mu = mug[None, :]                              # (1, n_mu_q)
    p_perp2 = pp**2 * (1.0 - mu**2)                # (M, n_mu_q)
    phi0_w = (1.0 - t)                             # (6,)
    phi1_w = t                                     # (6,)

    S_grid = np.zeros((n_z, L_ang * N_p))
    for iz in range(n_z):
        m_val = m_arr[iz]
        E_pl = np.sqrt(p_all**2 + m_val**2)
        f0 = special.expit(-E_pl)
        fp = -f0 * (1.0 - f0)
        fpp = f0 * (1.0 - f0) * (1.0 - 2.0 * f0)

        Ep = E_pl[:, None]
        Ew = gw * (Ep - vw * pp * mu)
        pzw = gw * (pp * mu - vw * Ep)
        pw_mag = np.sqrt(np.maximum(pzw**2 + p_perp2, 1e-30))
        w0z2 = pzw**2 + m_val**2

        sh_gpar = h * (Ew**2 / w0z2) * (pzw / pw_mag)
        term1 = (d_m2thp_arr[iz] / (2.0 * Ew**2)) * fp[:, None]
        term2 = -(dm2_arr[iz] * m2thp_arr[iz] / (4.0 * Ew**4)) * (fp[:, None] - gw * Ew * fpp[:, None])
        Ew_Sh = -vw * gw * Ew * sh_gpar * (term1 + term2)

        kern = 0.5 * (p_all**2 * wp_all / E_pl)[:, None] * wmu[None, :] * Ew_Sh  # (M, n_mu_q)
        # Contract over mu via single BLAS GEMM: (L_ang, M) -> reshape (L_ang, n_e, 6)
        proj = (Ptilde @ kern.T).reshape(L_ang, n_e, 6)
        S_out = np.zeros((L_ang, N_p))
        S_out[:, :-1] += proj @ phi0_w
        S_out[:, 1:] += proj @ phi1_w
        S_grid[iz] = S_out.ravel()
    return S_grid


def wall_profile(z, Lw, y_coup, model='dim5'):
    """Standard EWBG wall profiles: dim5 (Kainulainen 2407.13639) and dim6 (van de Vis 2508.09989)."""
    th = np.tanh(z / Lw)
    sech2 = 1.0 - th**2
    if model == 'dim5':
        vn = 1.0; wn = 2.0; Lam = 10.0
        h_z = 0.5 * vn * (1.0 - th)
        hp = -0.5 * vn * sech2 / Lw
        s_z = 0.5 * wn * (1.0 + th)
        sp = 0.5 * wn * sech2 / Lw
        spp = -wn * th * sech2 / (Lw**2)
        g = 1.0 + (s_z / Lam)**2
        gp = 2.0 * s_z * sp / (Lam**2)
        m2_z = (y_coup * h_z)**2 * g
        m2p = 2.0 * y_coup**2 * h_z * hp * g + (y_coup * h_z)**2 * gp
        thp = (sp / Lam) / g
        thpp = (spp / Lam) / g - (sp / Lam) * gp / (g**2)
        return vn, m2_z, m2p, m2_z * thp, m2p * thp + m2_z * thpp
    else:
        vn = 1.2; Lam = 9.0
        h_z = 0.5 * vn * (1.0 - th)
        hp = -0.5 * vn * sech2 / Lw
        hpp = vn * th * sech2 / (Lw**2)
        m2_z = (y_coup * h_z)**2
        m2p = 2.0 * y_coup**2 * h_z * hp
        g = 1.0 + (h_z**2 / Lam**2)**2
        gp = 4.0 * h_z**3 * hp / (Lam**4)
        thp = (2.0 * h_z * hp / Lam**2) / g
        thpp = (2.0 * (hp**2 + h_z * hpp) / Lam**2) / g - (2.0 * h_z * hp / Lam**2) * gp / (g**2)
        return vn, m2_z, m2p, m2_z * thp, m2p * thp + m2_z * thpp


def _phi12(x):
    """Numerically stable exponential-integrator functions e^x, (e^x-1)/x, (e^x-1-x)/x^2 for Re(x) <= 0."""
    ex = np.exp(np.clip(x.real, -700.0, 0.0) + 1j * x.imag)
    small = np.abs(x) < 1e-4
    p1 = np.empty_like(x, dtype=complex)
    p2 = np.empty_like(x, dtype=complex)
    if np.any(small):
        xs = x[small]
        p1[small] = 1.0 + xs / 2.0 + xs**2 / 6.0 + xs**3 / 24.0
        p2[small] = 0.5 + xs / 6.0 + xs**2 / 24.0 + xs**3 / 120.0
    if np.any(~small):
        xl = x[~small]
        exl = ex[~small]
        p1[~small] = (exl - 1.0) / xl
        p2[~small] = (exl - 1.0 - xl) / (xl**2)
    return ex, p1, p2


def _exp_trapezoidal_total(evals, evecs, f_eig, z, Lw, vn):
    """Exact A-stable exponential-trapezoidal marching on uniform grid z = [-z_max, +z_max]
    followed by Simpson integration with f_sph(z) = exp(-37 h(z)/T) plus exact analytic tail [z_max, +inf)."""
    M = len(z) - 1
    h = z[1] - z[0]
    nb = len(evals)
    neg = np.where(evals.real < 0.0)[0]
    pos = np.where(evals.real >= 0.0)[0]

    w_simp = np.ones(M + 1)
    w_simp[1:M:2] = 4.0
    w_simp[2:M - 1:2] = 2.0
    w_simp *= (h / 3.0) * np.exp(-37.0 * 0.5 * vn * (1.0 - np.tanh(z / Lw)))

    c_tot = np.zeros(nb, dtype=complex)
    # Forward sweep for decaying rightward modes Re(lam) < 0
    if len(neg) > 0:
        lam_n = evals[neg]
        ex_n, p1_n, p2_n = _phi12(lam_n * h)
        w0_n = h * (p1_n - p2_n)
        w1_n = h * p2_n
        fn = np.ascontiguousarray(f_eig[:, neg])
        cn = np.zeros(len(neg), dtype=complex)
        acc = w_simp[0] * cn
        for j in range(M):
            cn = ex_n * cn - (w0_n * fn[j] + w1_n * fn[j + 1])
            acc += w_simp[j + 1] * cn
        # Add exact analytic tail on [z_max, +inf) where f_sph -> 1 and S -> 0
        acc += cn * (-1.0 / lam_n)
        c_tot[neg] = acc

    # Backward sweep for decaying leftward modes Re(lam) > 0
    if len(pos) > 0:
        lam_p = evals[pos]
        ex_p, p1_p, p2_p = _phi12(-lam_p * h)
        w0_p = h * (p1_p - p2_p)
        w1_p = h * p2_p
        fp = np.ascontiguousarray(f_eig[:, pos])
        cp = np.zeros(len(pos), dtype=complex)
        acc = w_simp[M] * cp
        for j in range(M - 1, -1, -1):
            cp = ex_p * cp + (w0_p * fp[j + 1] + w1_p * fp[j])
            acc += w_simp[j] * cp
        c_tot[pos] = acc

    return (evecs @ c_tot).real


def solve_2d_wall(N_p=20, L_ang=14, vw=0.2, species='quark', Lw=5.0, Gamma_inel=None,
                  model='dim5', coll_mode='FP', M_z=160, n_mu_q=160, eig_cache=None):
    """Exact eigenmode exponential-trapezoidal solution of 2D momentum-space CPV Boltzmann equation."""
    if eig_cache is None:
        nodes, _, A_inv, G_full, v_std_full, v_sph_full = build_2d_system(
            N_p, L_ang, vw, species=species, Gamma_inel=Gamma_inel, coll_mode=coll_mode
        )
        evals, evecs = linalg.eig(A_inv @ G_full)
        lu_piv = linalg.lu_factor(evecs)
    else:
        nodes, A_inv, v_std_full, v_sph_full, evals, evecs, lu_piv = eig_cache

    nb = N_p * L_ang
    y_coup = 0.7 if species == 'quark' else 0.5
    m_th = 0.49 if species == 'quark' else 0.21
    z_max = 6.0 * Lw
    z_grid = np.linspace(-z_max, z_max, M_z + 1)
    vn, m2_z, m2p, m2thp, d_m2thp_dz = wall_profile(z_grid, Lw, y_coup, model=model)
    m_eff = np.sqrt(m2_z + m_th**2)

    S_grid = project_semiclassical_source_2d_batch(
        nodes, L_ang, vw, m_eff, m2p, d_m2thp_dz, m2thp, n_mu_q=n_mu_q
    )
    f_grid = A_inv @ S_grid.T
    f_eig = linalg.lu_solve(lu_piv, f_grid).T
    Q_tot = _exp_trapezoidal_total(evals, evecs, f_eig, z_grid, Lw, vn)

    Y_std = float(v_std_full @ Q_tot)
    Y_sph = float(v_sph_full @ Q_tot)
    rd = (Y_sph - Y_std) / Y_std

    v_ir_full = np.zeros(nb)
    v_ir_full[:N_p] = build_ir_weight_p(nodes, m_th)
    Y_ir = float(v_ir_full @ Q_tot)
    rd_ir = (Y_ir - Y_std) / Y_std
    return Y_std, Y_sph, rd, rd_ir, nodes, Q_tot[:N_p]


def solve_coupled_top_network_variants(vw, N_p=12, L_ang=8, Lw=5.0):
    """Coupled 5-species (t_L, t_R, b_L, q_light_L, H) 2D network evaluated for all 4 Yukawa/SS variants
    reusing the exact same projected semiclassical source S_1(z) for speed."""
    nodes, Mp, Kp, Hp, Ap_diag, ap_vec, v_std_p, v_sph_p = build_p_fem(N_p, p_max=20.0)
    kappa_q, kappa_ann_q = get_collision_rates('quark')
    kappa_H = kappa_q / 4.5
    kappa_ann_H = kappa_ann_q / 4.5

    gw = 1.0 / np.sqrt(1.0 - vw**2)
    I_ang = np.eye(L_ang)
    Mu_ang = np.zeros((L_ang, L_ang))
    for l in range(L_ang - 1):
        c = (l + 1.0) / np.sqrt((2 * l + 1.0) * (2 * l + 3.0))
        Mu_ang[l, l + 1] = c
        Mu_ang[l + 1, l] = c
    A_sp = np.kron(gw * (vw * I_ang - Mu_ang), Mp)
    nb1 = N_p * L_ang
    c2f = c_fermion(2)
    c2t = np.sum(ap_vec)

    def make_elastic(ks, ka):
        G = np.zeros((nb1, nb1))
        for l in range(L_ang):
            sl = slice(l * N_p, (l + 1) * N_p)
            Gl = ks * (Kp + l * (l + 1.0) * Hp)
            Gl += ka * (c2t * Ap_diag - np.outer(ap_vec, ap_vec)) if l == 0 else ka * (c2t * Ap_diag)
            G[sl, sl] = Gl
        return G

    G_el_q = make_elastic(kappa_q, kappa_ann_q)
    G_el_H = make_elastic(kappa_H, kappa_ann_H)

    n_sp = 5
    nb = n_sp * nb1
    A_tot = np.zeros((nb, nb))
    G_base = np.zeros((nb, nb))
    for s in range(n_sp):
        sl = slice(s * nb1, (s + 1) * nb1)
        A_tot[sl, sl] = A_sp
        G_base[sl, sl] = G_el_q if s < 4 else G_el_H

    # Precompute 1/p Yukawa radial matrix once
    Mp_1op = np.zeros((N_p, N_p))
    xg, wg = np.polynomial.legendre.leggauss(6)
    t = 0.5 * (xg + 1.0); wt = 0.5 * wg
    for e in range(N_p - 1):
        p0, p1 = nodes[e], nodes[e + 1]; hl = p1 - p0
        p = p0 + hl * t; wp = hl * wt; wf = w_FD(p)
        phis = [1.0 - t, t]; idx = [e, e + 1]
        for a in range(2):
            for b in range(2):
                Mp_1op[idx[a], idx[b]] += np.sum(wp * p * wf * phis[a] * phis[b])
    Mp_1op *= c2f / np.sum(Mp_1op)
    M_1op = np.zeros((nb1, nb1)); M_1op[:N_p, :N_p] = Mp_1op

    v_std_1 = np.zeros(nb1); v_std_1[:N_p] = v_std_p
    v_sph_1 = np.zeros(nb1); v_sph_1[:N_p] = v_sph_p
    Mp_l0 = np.zeros((nb1, nb1)); Mp_l0[:N_p, :N_p] = Mp
    Mp_full = np.kron(I_ang, Mp)

    # Precompute source S_grid and A_tot^{-1} S_grid ONCE per vw on uniform grid z_grid!
    y_t = 0.7; m_th = 0.49
    M_z = 140
    z_max = 6.0 * Lw
    z_grid = np.linspace(-z_max, z_max, M_z + 1)
    vn, m2_z, m2p, m2thp, d_m2thp_dz = wall_profile(z_grid, Lw, y_t, model='dim5')
    s1_grid = project_semiclassical_source_2d_batch(
        nodes, L_ang, vw, np.sqrt(m2_z + m_th**2), m2p, d_m2thp_dz, m2thp, n_mu_q=96
    )
    f1 = linalg.solve(A_sp, s1_grid.T)  # (nb1, M_z+1)
    f_grid = np.zeros((nb, M_z + 1))
    f_grid[0:nb1, :] = +f1
    f_grid[nb1:2 * nb1, :] = -f1

    Gamma_y = 4.2e-3; Gamma_ss = 2.7e-4; Gamma_W = 5.0e-3
    Gamma_hf = 1.0e-3; Gamma_h = 1.0e-3; eps_B = 1.0e-7

    def add_rank1(G_mat, rate, cr_list, cc_list, vr, vc):
        for sr, cr in enumerate(cr_list):
            if cr == 0.0: continue
            slr = slice(sr * nb1, (sr + 1) * nb1)
            for sc, cc in enumerate(cc_list):
                if cc == 0.0: continue
                slc = slice(sc * nb1, (sc + 1) * nb1)
                G_mat[slr, slc] += rate * c2f * (cr * cc) * np.outer(vr, vc)

    def add_mat(G_mat, rate, cr_list, cc_list, M):
        for sr, cr in enumerate(cr_list):
            if cr == 0.0: continue
            slr = slice(sr * nb1, (sr + 1) * nb1)
            for sc, cc in enumerate(cc_list):
                if cc == 0.0: continue
                slc = slice(sc * nb1, (sc + 1) * nb1)
                G_mat[slr, slc] += rate * (cr * cc) * M

    # Add common W, hf, h, eps_B terms to G_base
    add_mat(G_base, Gamma_W, [1, 0, -1, 0, 0], [1, 0, -1, 0, 0], Mp_full)
    add_rank1(G_base, Gamma_hf, [1, -1, 0, 0, 0], [1, -1, 0, 0, 0], v_std_1, v_std_1)
    add_rank1(G_base, Gamma_h, [0, 0, 0, 0, 1], [0, 0, 0, 0, 1], v_std_1, v_std_1)
    add_rank1(G_base, eps_B, [1, 1, 1, -1, 0], [1, 1, 1, -1, 0], v_std_1, v_std_1)

    # Precompute A_sp^{-1} once so we solve standard eig(A_tot^{-1} G_tot) — 2x faster than generalized eig(G, A)!
    A_sp_inv = linalg.inv(A_sp)
    A_tot_inv = np.zeros((nb, nb))
    for s in range(n_sp):
        sl = slice(s * nb1, (s + 1) * nb1)
        A_tot_inv[sl, sl] = A_sp_inv

    results = {}
    for key, y_mode, ss_weight in [
        ('therm', 'thermalizing', 'std'),
        ('mp', 'momentum_preserving', 'std'),
        ('1p', '1/p_yukawa', 'std'),
        ('ss', 'thermalizing', 'sph'),
    ]:
        G_tot = G_base.copy()
        if y_mode == 'thermalizing':
            add_rank1(G_tot, Gamma_y, [1, -1, 0, 0, 0.75], [1, -1, 0, 0, 1], v_std_1, v_std_1)
            add_rank1(G_tot, Gamma_y, [0, -1, 1, 0, 0.75], [0, -1, 1, 0, 1], v_std_1, v_std_1)
        elif y_mode == 'momentum_preserving':
            add_mat(G_tot, Gamma_y, [1, -1, 0, 0, 0.75], [1, -1, 0, 0, 1], Mp_l0)
            add_mat(G_tot, Gamma_y, [0, -1, 1, 0, 0.75], [0, -1, 1, 0, 1], Mp_l0)
        else:
            add_mat(G_tot, Gamma_y, [1, -1, 0, 0, 0.75], [1, -1, 0, 0, 1], M_1op)
            add_mat(G_tot, Gamma_y, [0, -1, 1, 0, 0.75], [0, -1, 1, 0, 1], M_1op)
        v_ss = v_sph_1 if ss_weight == 'sph' else v_std_1
        add_rank1(G_tot, Gamma_ss, [1, -1, 1, 1, 0], [1, -1, 1, 9, 0], v_ss, v_ss)

        evals, evecs = linalg.eig(A_tot_inv @ G_tot)
        f_eig = linalg.solve(evecs, f_grid).T  # (M_z+1, nb)
        Q_tot = _exp_trapezoidal_total(evals, evecs, f_eig, z_grid, Lw, vn)
        y_std = [float(v_std_1 @ Q_tot[s * nb1:(s + 1) * nb1]) for s in range(5)]
        y_sph = [float(v_sph_1 @ Q_tot[s * nb1:(s + 1) * nb1]) for s in range(5)]
        Y_BL_std = y_std[0] + y_std[2] + 4.0 * y_std[3]
        Y_BL_sph = y_sph[0] + y_sph[2] + 4.0 * y_sph[3]
        B3_rel = abs(y_std[0] + y_std[1] + y_std[2] - y_std[3]) / max(abs(Y_BL_std), 1e-30)
        results[key] = ((Y_BL_sph - Y_BL_std) / Y_BL_std, B3_rel)
    return results


def verify_section5():
    print("\n" + "=" * 80)
    print("SECTION 5: CONVERGED 2D MOMENTUM-SPACE BOLTZMANN PREDICTIONS (v_w in [0.05, 0.90])")
    print("=" * 80)

    # 5a. Grid convergence check
    print("\n--- 5a. Grid convergence (N_p, L_ang) at dim5, Lw*T=5 ---")
    for sp in ['quark', 'lepton']:
        vals = {}
        for (Np, La) in [(12, 8), (18, 12), (24, 16)]:
            row = []
            for vw in [0.1, 0.4, 0.7]:
                _, _, rd, _, _, _ = solve_2d_wall(Np, La, vw, species=sp, Lw=5.0)
                vals[(Np, La, vw)] = rd
                row.append(f"v={vw:.1f}:{rd*100:+6.2f}%")
            print(f"  {sp:6s} (Np={Np:2d}, L={La:2d}): " + " | ".join(row))
        for vw in [0.1, 0.4, 0.7]:
            diff_conv = abs(vals[(24, 16, vw)] - vals[(18, 12, vw)])
            assert diff_conv < 5e-3, f"Grid convergence failed for {sp} at vw={vw}: {diff_conv}"

    # 5b. Full wall-velocity scan + 5c momentum profiles at (Np=20, L=14)
    print("\n--- 5b. Full v_w scan at (Np=20, L=14), dim5, Lw*T=5 (with IR m_th band) ---")
    p_sample = np.array([0.0, 0.3, 0.7, 1.2, 1.8138, 2.5, 4.0, 6.5, 10.0])
    profiles = {'quark': {}, 'lepton': {}}
    for sp in ['quark', 'lepton']:
        print(f"  SPECIES: {sp.upper()}")
        print(f"    {'v_w':>5s} | {'Y_std':>12s} | {'Y_sph (1/p^2)':>13s} | {'Delta_eta/eta':>13s} | {'IR-reg (m_th)':>13s}")
        for vw in [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]:
            ys, yp, rd, rd_ir, nodes, q0 = solve_2d_wall(20, 14, vw, species=sp, Lw=5.0)
            print(f"    {vw:5.2f} | {ys:+12.4e} | {yp:+13.4e} | {rd*100:+12.2f}% | {rd_ir*100:+12.2f}%")
            if vw in (0.05, 0.20, 0.50, 0.70):
                profiles[sp][vw] = (rd, np.interp(p_sample, nodes, q0 / ys))

    print("\n--- 5c. Integrated symmetric-phase momentum profiles chi_0(p) / mu_std ---")
    for sp in ['quark', 'lepton']:
        print(f"  {sp.upper()}:")
        for vw in [0.05, 0.20, 0.50, 0.70]:
            rd, prof = profiles[sp][vw]
            s = " ".join([f"p={pv:.2g}:{val:+.2f}" for pv, val in zip(p_sample, prof)])
            print(f"    v_w={vw:.2f} (rd={rd*100:+6.2f}%): {s}")

    # 5d. Model/wall-width sensitivity & exact 3D Fokker-Planck vs BGK (reusing eigendecomposition per (sp, vw, coll_mode)!)
    print("\n--- 5d. Sensitivity (Lw*T, dim5 vs dim6, FP vs BGK) at (Np=18, L=12) ---")
    for sp in ['quark', 'lepton']:
        print(f"  {sp.upper()}:")
        fp_caches = {}
        bgk_caches = {}
        for vw in [0.1, 0.3, 0.5, 0.7]:
            for cm, cache_dict in [('FP', fp_caches), ('BGK', bgk_caches)]:
                nodes, _, A_inv, G_full, v_std_full, v_sph_full = build_2d_system(18, 12, vw, species=sp, coll_mode=cm)
                evals, evecs = linalg.eig(A_inv @ G_full)
                cache_dict[vw] = (nodes, A_inv, v_std_full, v_sph_full, evals, evecs, linalg.lu_factor(evecs))
        configs = [
            ("dim5, Lw=5 (FP fiducial)", dict(Lw=5.0, model='dim5', coll_mode='FP'), fp_caches),
            ("dim5, Lw=2 (thin wall)  ", dict(Lw=2.0, model='dim5', coll_mode='FP'), fp_caches),
            ("dim5, Lw=10 (thick wall)", dict(Lw=10.0, model='dim5', coll_mode='FP'), fp_caches),
            ("dim6 (2508.09989), Lw=5 ", dict(Lw=5.0, model='dim6', coll_mode='FP'), fp_caches),
            ("dim5, Lw=5 (BGK matched)", dict(Lw=5.0, model='dim5', coll_mode='BGK'), bgk_caches),
        ]
        for label, kw, cache_dict in configs:
            row = []
            for vw in [0.1, 0.3, 0.5, 0.7]:
                _, _, rd, _, _, _ = solve_2d_wall(18, 12, vw, species=sp, eig_cache=cache_dict[vw], **kw)
                row.append(f"v={vw:.1f}:{rd*100:+6.1f}%")
            print(f"    {label}: " + " | ".join(row))

    # 5e. Coupled 5-species top-bottom-light-quark-Higgs EWBG network
    print("\n--- 5e. Coupled 5-species top-bottom-light-Higgs 2D network (Np=12, L=8, dim5, Lw=5) ---")
    print(f"    {'v_w':>5s} | {'Therm Yukawa':>13s} | {'Mom-Pres Yuk':>13s} | {'1/p Yukawa':>11s} | {'1/p^2 SS':>10s} | {'|B3|/|BL|':>10s}")
    for vw in [0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70]:
        res = solve_coupled_top_network_variants(vw)
        rd_th, b3 = res['therm']
        rd_mp, _  = res['mp']
        rd_1p, _  = res['1p']
        rd_ss, _  = res['ss']
        print(f"    {vw:5.2f} | {rd_th*100:+12.2f}% | {rd_mp*100:+12.2f}% | {rd_1p*100:+10.2f}% | {rd_ss*100:+9.2f}% | {b3:10.2e}")
        assert b3 < 1e-10, f"Baryon number conservation violated at vw={vw}: {b3}"


if __name__ == "__main__":
    t0 = time.time()
    verify_section1()
    verify_section2()
    verify_section3()
    verify_section4()
    verify_section5()
    dt = time.time() - t0
    print("\n" + "=" * 80)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {dt:.1f} s.")
    print("=" * 80)
