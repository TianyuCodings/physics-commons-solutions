#!/usr/bin/env python3
"""
Verification suite for PC-000894:
Biophysical Mechanisms of Animal Magnetoreception — Unified Non-Equilibrium
Path-Space, Magnetostatic, Electrodynamic, and Bicoordinate-Map Fisher-Information Limits.

Uses ONLY Python standard library, numpy, and scipy.
Reproduces every analytical identity, numerical simulation, and table entry in SOLUTION.md.
"""

import math
import time
import numpy as np
from scipy import integrate, linalg, optimize

# =============================================================================
# 0. PHYSICAL CONSTANTS & PUBLISHED BIOPHYSICAL PARAMETERS
# =============================================================================
k_B = 1.380649e-23            # J/K (SI exact)
mu_0 = 4.0 * np.pi * 1e-7     # T*m/A
eps_0 = 8.8541878128e-12      # F/m
mu_B = 9.2740100783e-24       # A*m^2 (Bohr magneton)
N_A = 6.02214076e23           # mol^-1
m_Fe = 55.845e-3 / N_A        # kg per Fe atom (9.27328e-26 kg)

# Geomagnetic & physiological baselines
B0 = 50e-6                    # T (Earth-strength field, 50 uT)
T_bird = 313.15               # K (40 C avian body temperature)
kT_bird = k_B * T_bird        # 4.32350e-21 J
T_turtle = 298.15             # K (25 C juvenile loggerhead sea turtle)
kT_turtle = k_B * T_turtle    # 4.11640e-21 J
T_shark = 290.15              # K (17 C marine elasmobranch)
kT_shark = k_B * T_shark      # 4.00595e-21 J

eta_water_40C = 0.653e-3      # Pa*s (pure water at 40 C, absolute lower bound)
eta_cyto = 5.0e-3             # Pa*s (physiological cytoplasmic viscosity, 2-10 mPa*s)

# Non-asymptotic circular CRB thresholds for heading precision on S^1:
# e^2 = 2(1 - E[cos(alpha_hat - alpha)]) = 4 sin^2(delta/2) => I_bar >= (1 - e^2/2)^2 / e^2
def crb_circular_I_min(deg_err):
    rad = np.deg2rad(deg_err)
    e2 = 4.0 * np.sin(rad / 2.0)**2
    return (1.0 - e2 / 2.0)**2 / e2

I_req_5deg = crb_circular_I_min(5.0)   # 130.3975 rad^-2
I_req_1deg = crb_circular_I_min(1.0)   # 3281.89 rad^-2

# Magnetite (Fe3O4) parameters (Butler & Banerjee 1975; Muxworthy & Williams 2009; Winklhofer & Kirschvink 2010)
Ms_mag = 4.8e5                # A/m (saturation magnetization of biogenic magnetite)
rho_mag = 5170.0              # kg/m^3 (density of Fe3O4)
f_Fe_in_Fe3O4 = (3.0 * 55.845) / (3.0 * 55.845 + 4.0 * 15.999)  # 0.7236 mass fraction Fe

# Ferritin parameters (Meister 2016 eLife; Makhlouf et al. 1997 PRB; Lisowski et al. 2026 Science)
d_fer_out = 12e-9             # m (outer protein cage diameter)
d_fer_core = 8e-9             # m (internal ferrihydrite core diameter)
V_fer_out = (np.pi / 6.0) * d_fer_out**3
N_Fe_per_fer = 4500           # max Fe atoms per ferritin cage
mu_fer = 300.0 * mu_B         # uncompensated ferrihydrite moment (Meister 2016; Makhlouf 1997)
T_B_fer = 12.0                # K (blocking temperature; Makhlouf 1997; Lisowski 2026)
phi_hcp = np.pi / (3.0 * np.sqrt(2.0))  # 0.74048049 (exact HCP packing limit)


def banner(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# 1. THEOREM 1: SUPERPARAMAGNETIC (SPM) MACROPHAGES & NANOPARTICLE CLUSTERS
# =============================================================================
def verify_theorem_1():
    banner("THEOREM 1: SPM MACROPHAGES & CLUSTERS (HELMHOLTZ + GIRSANOV + DISCRETE DIPOLES)")
    rng = np.random.default_rng(20260894)

    # 1(a). Exact analytical spheroid demagnetizing factor check vs linearized -(4/15) eps
    def N_par_prolate(eps):
        # a = R(1 + 2/3 eps), b = R(1 - 1/3 eps) => aspect ratio k = a/b = (1+2/3 eps)/(1-1/3 eps)
        k = (1.0 + 2.0 * eps / 3.0) / (1.0 - eps / 3.0)
        e = np.sqrt(1.0 - 1.0 / k**2)
        return ((1.0 - e**2) / (2.0 * e**3)) * (np.log((1.0 + e) / (1.0 - e)) - 2.0 * e)

    eps_small = 1e-5
    slope_N = (N_par_prolate(eps_small) - 1.0 / 3.0) / eps_small
    err_N = abs(slope_N - (-4.0 / 15.0))
    print(f"[1a] Prolate spheroid dN_par/deps at eps=0: {slope_N:.12f} vs -4/15 = {-4/15:.12f} (err={err_N:.2e})")
    assert err_N < 1e-5

    # 1(b). Exact discrete 3D multi-particle self-consistent dipole-dipole solver
    # Tests Helmholtz-projection ceiling & exact B0 -> -B0 even parity across 6 geometries!
    # m_i = (alpha_p / mu_0) * (B0 + (mu_0 / 4pi) sum_{j!=i} [3(m_j . r_hat) r_hat - m_j] / r^3)
    def solve_discrete_dipoles(coords, alpha_p, B_vec):
        N = len(coords)
        # Matrix A_mat (3N x 3N): (I - (alpha_p / 4pi) T) m = (alpha_p / mu_0) B_stack
        A_mat = np.eye(3 * N)
        c_pref = alpha_p / (4.0 * np.pi)
        for i in range(N):
            for j in range(i + 1, N):
                rv = coords[i] - coords[j]
                r2 = np.dot(rv, rv)
                r = np.sqrt(r2)
                rhat = rv / r
                Tij = (3.0 * np.outer(rhat, rhat) - np.eye(3)) / (r2 * r)
                block = -c_pref * Tij
                A_mat[3*i:3*i+3, 3*j:3*j+3] = block
                A_mat[3*j:3*j+3, 3*i:3*i+3] = block
        rhs = np.tile((alpha_p / mu_0) * B_vec, N)
        m_sol = linalg.solve(A_mat, rhs, assume_a="sym")
        M_tot = m_sol.reshape(N, 3).sum(axis=0)
        F_mag = -0.5 * np.dot(M_tot, B_vec)
        return F_mag, M_tot

    alpha_fer_sp = mu_0 * mu_fer**2 / (3.0 * kT_bird)
    chi_fer_hcp = (phi_hcp / V_fer_out) * alpha_fer_sp
    # Free-ion Fe3+ Curie upper bound (4500 uncoupled S=5/2 ions, mu_eff = sqrt(35) mu_B)
    alpha_fer_curie = mu_0 * N_Fe_per_fer * (35.0 * mu_B**2) / (3.0 * kT_bird)
    chi_fer_curie_hcp = (phi_hcp / V_fer_out) * alpha_fer_curie

    # Generate 6 hard-sphere ferritin assemblies (N=64, min spacing d_fer_out = 12 nm)
    N_disc = 64
    d = d_fer_out
    geoms = {}
    # 1. 1D needle parallel to z
    geoms["needle_par_z"] = np.column_stack([np.zeros(N_disc), np.zeros(N_disc), np.arange(N_disc) * d])
    # 2. 1D needle perpendicular to z (along x)
    geoms["needle_perp_x"] = np.column_stack([np.arange(N_disc) * d, np.zeros(N_disc), np.zeros(N_disc)])
    # 3. 8x8 square monolayer slab in xy-plane (perp to z)
    gx, gy = np.meshgrid(np.arange(8) * d, np.arange(8) * d)
    geoms["slab_xy_perp"] = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(N_disc)])
    # 4. 8x8 slab in xz-plane (par to z)
    geoms["slab_xz_par"] = np.column_stack([gx.ravel(), np.zeros(N_disc), gy.ravel()])
    # 5. 4x4x4 cubic sphere-like cluster
    cx, cy, cz = np.meshgrid(np.arange(4) * d, np.arange(4) * d, np.arange(4) * d)
    geoms["cube_4x4x4"] = np.column_stack([cx.ravel(), cy.ravel(), cz.ravel()])
    # 6. Two separated 2x4x4 subclusters aligned along z (gap 2d)
    c2 = np.column_stack([cx.ravel(), cy.ravel(), cz.ravel()])
    c2[cz.ravel() >= 2 * d, 2] += 2.0 * d
    geoms["two_clusters"] = c2

    B_plus = np.array([0.0, 0.0, B0])
    B_minus = -B_plus
    F_vals = {}
    max_parity_err = 0.0
    for name, coords in geoms.items():
        Fp, _ = solve_discrete_dipoles(coords, alpha_fer_sp, B_plus)
        Fm, _ = solve_discrete_dipoles(coords, alpha_fer_sp, B_minus)
        max_parity_err = max(max_parity_err, abs(Fp - Fm) / abs(Fp))
        F_vals[name] = Fp

    C_64 = N_disc * alpha_fer_sp
    DeltaF_helmholtz_64 = (B0**2 / (2.0 * mu_0)) * C_64 * (chi_fer_hcp / (1.0 + chi_fer_hcp))
    DeltaF_disc_max = max(F_vals.values()) - min(F_vals.values())
    ratio_disc_to_bound = DeltaF_disc_max / DeltaF_helmholtz_64
    # Analytical infinite-chain Lorentz anisotropy ratio: 3*zeta(3)/(2*pi*sqrt(2)) = 0.4058
    zeta3 = 1.2020569031595942
    chain_analytic_ratio = 3.0 * zeta3 / (2.0 * np.pi * np.sqrt(2.0))
    chain_num_ratio = (F_vals["needle_perp_x"] - F_vals["needle_par_z"]) / DeltaF_helmholtz_64
    print(f"[1b] Discrete 64-ferritin dipole solver:")
    print(f"     Max |F(+B0)-F(-B0)|/|F| = {max_parity_err:.2e} (exact even parity)")
    print(f"     Helmholtz ceiling DeltaF_max = {DeltaF_helmholtz_64:.6e} J")
    print(f"     Max discrete DeltaF (all 6 geoms) = {DeltaF_disc_max:.6e} J ({ratio_disc_to_bound:.4f}x ceiling < 1)")
    print(f"     1D chain perp-par ratio: numerical(N=64) = {chain_num_ratio:.4f}, analytic(N->inf) = {chain_analytic_ratio:.4f}")
    assert max_parity_err < 1e-14
    assert ratio_disc_to_bound < 1.0
    assert abs(chain_num_ratio - chain_analytic_ratio) < 0.02

    # Also test strong-chi discrete 64-particle SPM magnetite (d=15 nm, spacing s=2.5*d => chi_bare = 1.869)
    # against BOTH the exact discrete spectral bound AND the Clausius-Mossotti Lorentz-corrected Helmholtz ceiling!
    d_m15 = 15e-9
    V_m15 = (np.pi / 6.0) * d_m15**3
    alpha_m15 = mu_0 * (Ms_mag * V_m15)**2 / (3.0 * kT_bird)
    s_m = 2.5 * d_m15
    chi_m_bare = (np.sqrt(2.0) / s_m**3) * alpha_m15
    chi_m_CM = chi_m_bare / (1.0 - chi_m_bare / 3.0)  # Exact Clausius-Mossotti macroscopic susceptibility
    F_mag_vals = {}
    lam_max_all, lam_min_all = -np.inf, np.inf
    for name, coords in geoms.items():
        c_scaled = coords * (s_m / d)
        Fp, _ = solve_discrete_dipoles(c_scaled, alpha_m15, B_plus)
        F_mag_vals[name] = Fp
        # Inspect dipole operator spectrum for exact microscopic spectral check
        N = len(c_scaled)
        T_mat = np.zeros((3 * N, 3 * N))
        for i in range(N):
            for j in range(i + 1, N):
                rv = c_scaled[i] - c_scaled[j]
                r2 = np.dot(rv, rv)
                r = np.sqrt(r2)
                rhat = rv / r
                Tij = (3.0 * np.outer(rhat, rhat) - np.eye(3)) / (4.0 * np.pi * r2 * r)
                T_mat[3*i:3*i+3, 3*j:3*j+3] = Tij
                T_mat[3*j:3*j+3, 3*i:3*i+3] = Tij
        ev = linalg.eigvalsh(T_mat)
        lam_max_all = max(lam_max_all, ev[-1])
        lam_min_all = min(lam_min_all, ev[0])
    DeltaF_m_CM = (B0**2 / (2.0 * mu_0)) * (N_disc * alpha_m15) * (chi_m_bare / ((1.0 - chi_m_bare / 3.0) * (1.0 + 2.0 * chi_m_bare / 3.0)))
    DeltaF_m_spec = (B0**2 / (2.0 * mu_0)) * (N_disc * alpha_m15) * (
        1.0 / (1.0 - alpha_m15 * lam_max_all) - 1.0 / (1.0 - alpha_m15 * lam_min_all)
    )
    DeltaF_m_disc = max(F_mag_vals.values()) - min(F_mag_vals.values())
    print(f"     Strong-chi discrete SPM (chi_bare={chi_m_bare:.3f}, chi_CM={chi_m_CM:.3f}):")
    print(f"       Discrete DeltaF / CM-Helmholtz = {DeltaF_m_disc/DeltaF_m_CM:.4f} < 1, Discrete DeltaF / exact spectral bound = {DeltaF_m_disc/DeltaF_m_spec:.4f} <= 1")
    assert DeltaF_m_disc < DeltaF_m_CM
    assert DeltaF_m_disc <= DeltaF_m_spec * (1.0 + 1e-12)

    # Also directly verify the continuum Helmholtz variational bound at strong chi=20 using exact 3D FFT Helmholtz projection!
    # Solve (1/chi(r) + P_nabla) M = H0 via conjugate gradient on a 24^3 periodic grid for needle, sphere, slab!
    N_grid = 24
    kx = np.fft.fftfreq(N_grid)
    KX, KY, KZ = np.meshgrid(kx, kx, kx, indexing="ij")
    K2 = KX**2 + KY**2 + KZ**2
    K2_safe = np.where(K2 == 0, 1.0, K2)

    def apply_P_nabla(M_vec):
        # M_vec shape (3, N, N, N)
        Mk = np.fft.fftn(M_vec, axes=(1, 2, 3))
        kdotM = KX * Mk[0] + KY * Mk[1] + KZ * Mk[2]
        # Zero k=0 mode (isolated sample / zero mean demag from periodicity check on small fill fraction)
        factor = np.where(K2 == 0, 0.0, kdotM / K2_safe)
        Pk = np.array([KX * factor, KY * factor, KZ * factor])
        return np.fft.ifftn(Pk, axes=(1, 2, 3)).real

    def solve_continuum_fft(mask, chi_val, B_dir=2):
        # Solve on support mask: (1/chi + P_nabla) M = H0 on mask via CG
        idx = np.where(mask)
        n_vox = len(idx[0])
        def matvec(x):
            M = np.zeros((3, N_grid, N_grid, N_grid))
            x3 = x.reshape(3, n_vox)
            for c in range(3):
                M[c][idx] = x3[c]
            PM = apply_P_nabla(M)
            out = np.zeros_like(x3)
            for c in range(3):
                out[c] = x3[c] / chi_val + PM[c][idx]
            return out.ravel()
        b = np.zeros((3, n_vox))
        b[B_dir] = 1.0  # H0 = 1 along B_dir
        b = b.ravel()
        # Simple CG
        x = np.zeros_like(b)
        r = b - matvec(x)
        p = r.copy()
        rsold = np.dot(r, r)
        for _ in range(120):
            Ap = matvec(p)
            alpha_cg = rsold / np.dot(p, Ap)
            x += alpha_cg * p
            r -= alpha_cg * Ap
            rsnew = np.dot(r, r)
            if np.sqrt(rsnew) < 1e-10 * np.sqrt(np.dot(b, b)):
                break
            p = r + (rsnew / rsold) * p
            rsold = rsnew
        # Dimensionless energy -F / (V_tot B0^2 / (2 mu_0)) = (1/n_vox) sum M_z / H0
        return np.mean(x.reshape(3, n_vox)[B_dir])

    grid = np.arange(N_grid) - N_grid / 2.0 + 0.5
    GX, GY, GZ = np.meshgrid(grid, grid, grid, indexing="ij")
    chi_strong = 20.0
    m_needle = (np.abs(GX) <= 1.0) & (np.abs(GY) <= 1.0) & (np.abs(GZ) <= 9.0)
    m_sphere = (GX**2 + GY**2 + GZ**2) <= 3.5**2
    m_slab = (np.abs(GX) <= 6.0) & (np.abs(GY) <= 6.0) & (np.abs(GZ) <= 1.0)
    e_needle = solve_continuum_fft(m_needle, chi_strong, B_dir=2)
    e_sphere = solve_continuum_fft(m_sphere, chi_strong, B_dir=2)
    e_slab = solve_continuum_fft(m_slab, chi_strong, B_dir=2)
    lo_bound = chi_strong / (1.0 + chi_strong)
    hi_bound = chi_strong
    print(f"     3D FFT continuum magnetostatics (chi={chi_strong:.0f}): bounds [{lo_bound:.4f}, {hi_bound:.4f}]")
    print(f"       slab={e_slab:.4f}, sphere={e_sphere:.4f} (exact 3*chi/(3+chi)={3*chi_strong/(3+chi_strong):.4f}), needle={e_needle:.4f}")
    assert lo_bound <= e_slab <= e_sphere <= e_needle <= hi_bound
    assert (e_needle - e_slab) <= (hi_bound - lo_bound)

    # 1(c). Exact Stokes-flow viscous dissipation verification for l=2 quadrupolar deformation
    # r(th) = R[1 + (2/3) eps P2(cos th)], psi(r,th) = f(r) sin^2(th) cos(th), f(1) = 1/3
    def stokes_dissipation_ratio(a1, a2, b1, b2):
        def integ(th, r, inside):
            s = np.sin(th)
            c = np.cos(th)
            P2 = 0.5 * (3.0 * c**2 - 1.0)
            if inside:
                f = a1 * r**3 + a2 * r**5
                fp = 3.0 * a1 * r**2 + 5.0 * a2 * r**4
                fpp = 6.0 * a1 * r + 20.0 * a2 * r**3
            else:
                f = b1 + b2 / r**2
                fp = -2.0 * b2 / r**3
                fpp = 6.0 * b2 / r**4
            vr = (2.0 * f / r**2) * P2
            dvr_dr = (2.0 * fp / r**2 - 4.0 * f / r**3) * P2
            dvr_dth = (2.0 * f / r**2) * (-3.0 * s * c)
            vt = -(fp / r) * s * c
            dvt_dth = -(fp / r) * (c**2 - s**2)
            Err = dvr_dr
            Ett = dvt_dth / r + vr / r
            Epp = vr / r - (fp / r**2) * c**2
            Ert = 0.5 * (-(fpp / r - 2.0 * fp / r**2) * s * c + dvr_dth / r)
            return 2.0 * (2.0 * np.pi) * r**2 * s * (Err**2 + Ett**2 + Epp**2 + 2.0 * Ert**2)
        D_in, _ = integrate.dblquad(lambda th, r: integ(th, r, True), 0.0, 1.0, 0.0, np.pi)
        D_out, _ = integrate.dblquad(lambda th, r: integ(th, r, False), 1.0, np.inf, 0.0, np.pi)
        V_u = 4.0 * np.pi / 3.0
        return D_in / V_u, D_out / V_u, (D_in + D_out) / V_u

    # Free-slip fluid droplet (eta_in = eta_out): f_in(1)=f_out(1)=1/3, f_in'(1)=f_out'(1), f_in''(1)=f_out''(1)
    # Exact solution: a1=7/12, a2=-1/4, b1=7/12, b2=-1/4 => D_in/V = 31/30, D_out/V = 13/10, sum = 7/3!
    din_fs, dout_fs, tot_fs = stokes_dissipation_ratio(7/12, -1/4, 7/12, -1/4)
    # 2D-inextensible lipid bilayer vesicle (Milner-Safran 1987): div_s v = 0 => v_th(R) = -(2/3) R eps_dot sin(th) cos(th) => f'(1) = 2/3!
    # Inside: a1+a2=1/3, 3a1+5a2=2/3 => a1=1/2, a2=-1/6
    # Outside: b1+b2=1/3, -2 b2=2/3 => b2=-1/3, b1=2/3
    din_ms, dout_ms, tot_ms = stokes_dissipation_ratio(1/2, -1/6, 2/3, -1/3)
    # No-slip boundary (v_th(R) = 0 => f'(1) = 0): a1=5/6, a2=-1/2, b1=1/3, b2=0 => sum = 10/3!
    din_ns, dout_ns, tot_ns = stokes_dissipation_ratio(5/6, -1/2, 1/3, 0.0)
    print(f"[1c] Exact Stokes l=2 viscous friction Gamma_eps / (eta V):")
    print(f"     Free-slip droplet:       {tot_fs:.10f} vs exact 7/3   = {7/3:.10f} (err={abs(tot_fs-7/3):.2e})")
    print(f"     2D-inextensible vesicle: D_in/V={din_ms:.10f} (46/45), D_out/V={dout_ms:.10f} (64/45), sum={tot_ms:.10f} vs 22/9={22/9:.10f} (err={abs(tot_ms-22/9):.2e})")
    print(f"     No-slip cortex (v_th=0): {tot_ns:.10f} vs exact 10/3  = {10/3:.10f} (err={abs(tot_ns-10/3):.2e})")
    assert abs(tot_fs - 7.0/3.0) < 1e-10
    assert abs(tot_ms - 22.0/9.0) < 1e-10
    assert abs(tot_ns - 10.0/3.0) < 1e-10

    # 1(d). Direct stochastic Langevin/OU simulation checking Girsanov path-space Fisher info!
    # d q = -(kappa/gamma) q dt + (f(theta)/gamma) dt + sqrt(2 kT / gamma) dW
    # Path Fisher info for parameter theta: I_path(T) = (f'(theta))^2 / (kappa kT) + (f'(theta))^2 T / (2 gamma kT).
    # Verify empirically on exact discrete OU transitions via Gaussian log-likelihood score wrt f at f=0.
    kappa_sim, gamma_sim, kT_sim = 2.0, 1.0, 1.0
    T_sim, dt_sim = 20.0, 0.005
    n_steps = int(T_sim / dt_sim)
    n_trials = 4000
    f_prime = 1.0
    q0 = rng.normal(0.0, np.sqrt(kT_sim / kappa_sim), size=n_trials)
    q = q0.copy()
    score_path = q0 * (f_prime / kT_sim)
    alpha_step = np.exp(-(kappa_sim / gamma_sim) * dt_sim)
    var_step = (kT_sim / kappa_sim) * (1.0 - alpha_step**2)
    # Exact discrete transition: q_{n+1} | q_n ~ N(alpha q_n + (f/kappa)(1 - alpha), var_step)
    # Score wrt f at f=0: sum_n [(q_{n+1} - alpha q_n) / var_step] * ((1 - alpha)/kappa)
    dmu_df = (1.0 - alpha_step) / kappa_sim
    for _ in range(n_steps):
        q_next = alpha_step * q + rng.normal(0.0, np.sqrt(var_step), size=n_trials)
        score_path += ((q_next - alpha_step * q) / var_step) * dmu_df
        q = q_next
    I_mc = np.var(score_path, ddof=1)
    I_exact_girsanov = (f_prime**2 / (kappa_sim * kT_sim)) + (f_prime**2 * T_sim) / (2.0 * gamma_sim * kT_sim)
    rel_err_g = abs(I_mc - I_exact_girsanov) / I_exact_girsanov
    print(f"[1d] Girsanov OU path-space Monte Carlo (N={n_trials}): I_MC={I_mc:.4f} vs exact={I_exact_girsanov:.4f} (rel err={rel_err_g:.3%})")
    assert rel_err_g < 0.04

    # 1(e). Quantitative evaluation: Pigeon hepatic ferritin macrophages (Lisowski 2026) vs SPM magnetite (Davila 2003/2005)
    # Using MOST OPTIMISTIC free-slip fluid drag Gamma_eps = (7/3) eta V => prefactor = 2/175!
    def spm_magnetostriction(V, chi, eta, T, B=B0, drag_coeff=7.0/3.0):
        kT = k_B * T
        Gamma_eps = drag_coeff * eta * V
        alpha_Q = (1.0 / 5.0) * (V / mu_0) * (chi**2 / (1.0 + chi / 3.0)**2)
        I_ang_dot = (2.0 / 3.0) * (alpha_Q**2 * B**4) / (kT * Gamma_eps)
        I_BB_dot = (8.0 / 9.0) * (alpha_Q**2 * B**2) / (kT * Gamma_eps)
        Lambda_eq = (V * B**2 / (2.0 * mu_0 * kT)) * (chi**2 / (1.0 + chi))
        return I_ang_dot, I_BB_dot, Lambda_eq

    # Verify exact rational prefactor 2/175 for free-slip drag (7/3)
    V_test, chi_test = 1e-16, 1e-3
    Ia_num, Ib_num, _ = spm_magnetostriction(V_test, chi_test, eta_water_40C, T_bird, drag_coeff=7.0/3.0)
    Ia_exact = (2.0 / 175.0) * (V_test / (eta_water_40C * kT_bird)) * (B0**2 / mu_0)**2 * (chi_test / (1.0 + chi_test / 3.0))**4
    assert abs(Ia_num - Ia_exact) / Ia_exact < 1e-14

    # Inter-cluster dipole-dipole attraction at contact (s = r/R = 2, two spheres total volume V_tot = 2V)
    # F_r = -(3 mu_0 m^2)/(2 pi r^4) P2(cos th), m = (V B0 / mu_0) * chi/(1+chi/3)
    # dF_r/dth = (3 mu_0 m^2)/(2 pi r^4) * (3/2) sin(2 th), max at th=45 deg: (9 mu_0 m^2)/(4 pi r^4)
    # Reduced Stokes drag gamma_rel = 3 pi eta R (strict lower bound; lubrication increases drag!)
    # Check prefactor for V_tot = 2V = (8/3) pi R^3:
    # (dF_r/dth)^2 / (2 gamma_rel kT) at s=2 (r=2R):
    # = (81 / (16 pi^2)) * (1 / (256 R^8)) * (16 pi^2 R^6 / 9)^2 / (6 pi eta R kT) * (B0^2/mu_0)^2 * (chi/(1+chi/3))^4
    # Let's compute both numerically and verify exact rational coefficient!
    def spm_intercluster_dd(V_tot, chi, eta, T, s=2.0, B=B0):
        kT = k_B * T
        V_one = 0.5 * V_tot
        R = (3.0 * V_one / (4.0 * np.pi))**(1.0 / 3.0)
        r = s * R
        m_ind = (V_one * B / mu_0) * (chi / (1.0 + chi / 3.0))
        dFr_dth_max = (9.0 * mu_0 * m_ind**2) / (4.0 * np.pi * r**4)
        dFr_dB_max = 2.0 * (3.0 * mu_0 * m_ind**2) / (2.0 * np.pi * r**4 * B)
        gamma_rel = 3.0 * np.pi * eta * R
        I_ang_dot = dFr_dth_max**2 / (2.0 * gamma_rel * kT)
        I_BB_dot = dFr_dB_max**2 / (2.0 * gamma_rel * kT)
        return I_ang_dot, I_BB_dot

    Ia_dd_num, Ib_dd_num = spm_intercluster_dd(V_test, chi_test, eta_water_40C, T_bird, s=2.0)
    unit_scale = (V_test / (eta_water_40C * kT_bird)) * (B0**2 / mu_0)**2 * (chi_test / (1.0 + chi_test / 3.0))**4
    dd_pref = Ia_dd_num / unit_scale
    dd_pref_BB = (Ib_dd_num * B0**2) / unit_scale
    print(f"[1e] Girsanov prefactors (units of V/(eta kT) * (B0^2/mu0)^2 * (chi/(1+chi/3))^4):")
    print(f"     Free-slip magnetostriction:  angle = 2/175 = {2/175:.8f}, intensity*B0^2 = 8/525 = {8/525:.8f}")
    print(f"     Milner-Safran vesicle:       angle = 3/275 = {3/275:.8f} (ratio={(7/3)/(22/9):.4f})")
    print(f"     Inter-cluster DD (s=2):      angle = {dd_pref:.8f} (exact 1/256 = {1/256:.8f}), intensity*B0^2 = {dd_pref_BB:.8f} (exact 1/144 = {1/144:.8f})")
    assert abs(dd_pref - 1.0/256.0) < 1e-14
    assert abs(dd_pref_BB - 1.0/144.0) < 1e-14

    # Real hepatic macrophage & whole-liver ferritin ceilings (Lisowski et al. 2026)
    V_mac = (4.0 / 3.0) * np.pi * (5e-6)**3  # 10 um diameter macrophage = 5.236e-16 m^3
    # Physiological iron-loaded hepatic macrophage: ~1-10 pg Fe (take generous 10 pg Fe = 2.4e7 ferritin shells)
    N_fer_phys_mac = 10e-15 / (N_Fe_per_fer * m_Fe)
    phi_phys_mac = N_fer_phys_mac * V_fer_out / V_mac
    chi_phys_mac = phi_phys_mac * (alpha_fer_sp / V_fer_out)
    # Entire pigeon liver iron in ferritin: generous 2 mg Fe (10 g liver @ 200 ug Fe/g) = 4.79e15 shells
    m_Fe_liver = 2e-6  # kg
    N_fer_liver = m_Fe_liver / (N_Fe_per_fer * m_Fe)
    V_liver_hcp = N_fer_liver * V_fer_out / phi_hcp

    # Free-slip water ceiling (absolute physical upper bound)
    Ia_1mac_phys, _, Lam_1mac_phys = spm_magnetostriction(V_mac, chi_phys_mac, eta_cyto, T_bird, drag_coeff=22/9)
    Ia_1mac_hcp, _, Lam_1mac_hcp = spm_magnetostriction(V_mac, chi_fer_hcp, eta_water_40C, T_bird, drag_coeff=7/3)
    Ia_liv_hcp_sp, Ib_liv_hcp_sp, Lam_liv_hcp_sp = spm_magnetostriction(V_liver_hcp, chi_fer_hcp, eta_water_40C, T_bird, drag_coeff=7/3)
    Ia_liv_hcp_curie, Ib_liv_hcp_curie, Lam_liv_hcp_curie = spm_magnetostriction(V_liver_hcp, chi_fer_curie_hcp, eta_water_40C, T_bird, drag_coeff=7/3)
    # At inclination I = 67 deg (typical mid/high-latitude European homing pigeon loft): cos^2(I) = 0.1527
    cos2_67 = np.cos(np.deg2rad(67.0))**2
    T_int = 10.0  # s

    print(f"\n     FERRITIN MACROPHAGE CEILINGS (B0=50 uT, T=40 C, T_int=10 s):")
    print(f"     chi_fer_sp(HCP 74%) = {chi_fer_hcp:.4e}, chi_fer_Curie_cap(HCP 74%) = {chi_fer_curie_hcp:.4e}")
    print(f"     1 macrophage (10 pg Fe = {N_fer_phys_mac:.2e} fer, phi={phi_phys_mac:.2e}, cyto 5 mPa*s):")
    print(f"       Lambda_eq = {Lam_1mac_phys:.3e} kT, I_ang(10s) = {T_int*Ia_1mac_phys:.3e} rad^-2 (deficit vs 5 deg = {I_req_5deg/(T_int*Ia_1mac_phys):.2e}x)")
    print(f"     1 macrophage (74% HCP ferritin, water 40C, free-slip):")
    print(f"       Lambda_eq = {Lam_1mac_hcp:.3e} kT, I_ang(10s) = {T_int*Ia_1mac_hcp:.3e} rad^-2")
    I_req_200nT = 1.0 / (200e-9)**2
    print(f"     ENTIRE LIVER (2 mg Fe = {N_fer_liver:.2e} fer, 74% HCP, V={V_liver_hcp:.3e} m^3, water 40C, free-slip):")
    print(f"       SP only (300 mu_B):    I_ang(10s) = {T_int*Ia_liv_hcp_sp:.3e} rad^-2 (I=0 deg deficit = {I_req_5deg/(T_int*Ia_liv_hcp_sp):.2e}x; I=67 deg: {T_int*cos2_67*Ia_liv_hcp_sp:.3e}, deficit = {I_req_5deg/(T_int*cos2_67*Ia_liv_hcp_sp):.2e}x)")
    print(f"                              I_BB(10s)  = {T_int*Ib_liv_hcp_sp:.3e} T^-2 (200 nT map deficit = {I_req_200nT/(T_int*Ib_liv_hcp_sp):.2e}x)")
    print(f"       Free-Fe3+ Curie cap:   I_ang(10s) = {T_int*Ia_liv_hcp_curie:.3e} rad^-2 (I=67 deg: {T_int*cos2_67*Ia_liv_hcp_curie:.3e}, deficit = {I_req_5deg/(T_int*cos2_67*Ia_liv_hcp_curie):.2e}x)")
    print(f"                              I_BB(10s)  = {T_int*Ib_liv_hcp_curie:.3e} T^-2 (200 nT map deficit = {I_req_200nT/(T_int*Ib_liv_hcp_curie):.2e}x)")

    # Adversarial loophole stress-tests: inter-particle dipole coupling, stripped 8 nm bare ferrihydrite (hemosiderin),
    # upper low-T moment 500 mu_B (Makhlouf 1997), and additive SP + uncoupled Curie cap
    V_fer_core = (np.pi / 6.0) * d_fer_core**3
    chi_hemo_hcp = (phi_hcp / V_fer_core) * alpha_fer_sp
    V_liver_hemo_hcp = N_fer_liver * V_fer_core / phi_hcp
    E_dd_12 = mu_0 * mu_fer**2 / (2.0 * np.pi * d_fer_out**3)
    E_dd_8 = mu_0 * mu_fer**2 / (2.0 * np.pi * d_fer_core**3)
    cm_fac_12 = 1.0 / (1.0 - chi_fer_hcp / 3.0)
    cm_fac_8 = 1.0 / (1.0 - chi_hemo_hcp / 3.0)
    Ia_liv_hemo, _, _ = spm_magnetostriction(V_liver_hemo_hcp, chi_hemo_hcp, eta_water_40C, T_bird, drag_coeff=7/3)
    chi_fer_500 = chi_fer_hcp * (500.0 / 300.0)**2
    Ia_liv_500, _, _ = spm_magnetostriction(V_liver_hcp, chi_fer_500, eta_water_40C, T_bird, drag_coeff=7/3)
    Ia_liv_sp_plus_curie, _, _ = spm_magnetostriction(V_liver_hcp, chi_fer_hcp + chi_fer_curie_hcp, eta_water_40C, T_bird, drag_coeff=7/3)
    def_hemo_67 = I_req_5deg / (T_int * cos2_67 * Ia_liv_hemo)
    def_500_67 = I_req_5deg / (T_int * cos2_67 * Ia_liv_500)
    def_sum_67 = I_req_5deg / (T_int * cos2_67 * Ia_liv_sp_plus_curie)
    print(f"     ADVERSARIAL LOOPHOLE STRESS-TESTS (whole liver, water 40C, free-slip, I=67 deg):")
    print(f"       Inter-particle dipole coupling: 12 nm cage E_dd/kT = {E_dd_12/kT_bird:.2e} (T_dd={E_dd_12/k_B:.3f} K, CM={cm_fac_12:.6f})")
    print(f"                                        8 nm bare E_dd/kT = {E_dd_8/kT_bird:.2e} (T_dd={E_dd_8/k_B:.3f} K, CM={cm_fac_8:.6f})")
    print(f"       Stripped 8 nm hemosiderin HCP (chi={chi_hemo_hcp:.4e}): deficit = {def_hemo_67:.2e}x")
    print(f"       Upper moment 500 mu_B (12 nm HCP): deficit = {def_500_67:.2e}x")
    print(f"       Additive SP + uncoupled Fe3+ Curie sum (12 nm HCP): deficit = {def_sum_67:.2e}x")
    assert E_dd_8 / kT_bird < 1e-3
    assert def_hemo_67 > 1e5 and def_500_67 > 1e5 and def_sum_67 > 1e5

    # 1(f). Crystallographic easy-axis anisotropy check for ferritin (T_B = 12 K => u_K = 25 T_B / T)
    u_K = 25.0 * T_B_fer / T_bird
    num_p2, _ = integrate.quad(lambda y: (1.5 * y**2 - 0.5) * np.exp(u_K * y**2), -1.0, 1.0)
    den_p2, _ = integrate.quad(lambda y: np.exp(u_K * y**2), -1.0, 1.0)
    P2_uK = num_p2 / den_p2
    # Uniaxial susceptibility anisotropy per ferritin: Delta_alpha = chi_par - chi_perp = 3 <P2> alpha_iso.
    # For N_fer cores with orientational order S2_cryst in organelle of volume V_org (rotational drag >= 6 eta V_org):
    # F_cryst(th) = -(1/2) N_fer S2_cryst (3 <P2> alpha_fer_sp / mu_0) B0^2 cos^2 th,
    # max torque tau_max = (3/2) <P2> S2 (V_org chi_fer / mu_0) B0^2 at th = 45 deg,
    # giving Girsanov rate tau_max^2 / (12 eta V_org kT) = (3 <P2>^2 / 16) (V_org/(eta kT)) (B0^2/mu_0)^2 (S2 chi_fer)^2.
    I_cryst_liv_S1_water = (3.0 * P2_uK**2 / 16.0) * (V_liver_hcp / (eta_water_40C * kT_bird)) * (B0**2 / mu_0)**2 * chi_fer_hcp**2
    I_cryst_liv_S1_cyto = I_cryst_liv_S1_water * (eta_water_40C / eta_cyto)
    # Random easy axes inside each macrophage (N_fer_phys_mac = 2.4e7 cores per mac, 10^8 macs -> S2_rms = 1/sqrt(N_fer_phys_mac)):
    S2_rand_mac = 1.0 / np.sqrt(N_fer_phys_mac)
    I_cryst_liv_rand_cyto = I_cryst_liv_S1_cyto * S2_rand_mac**2
    # Minimum S2_cryst required for 5 deg at I=67 deg in 10 s (even pooling ALL 2 mg Fe in cytoplasm!):
    S2_min_cyto_all = np.sqrt(I_req_5deg / (T_int * cos2_67 * I_cryst_liv_S1_cyto))
    S2_min_water_all = np.sqrt(I_req_5deg / (T_int * cos2_67 * I_cryst_liv_S1_water))
    print(f"\n[1f] Crystallographic Néel anisotropy (T_B=12 K => u_K={u_K:.4f}, <P2>={P2_uK:.4f}):")
    print(f"     Entire liver HCP (S2=1, water 40C): I_ang(10s, I=67 deg) = {T_int*cos2_67*I_cryst_liv_S1_water:.3f} (S2_min = {S2_min_water_all:.2f} > 1 IMPOSSIBLE!)")
    print(f"     Entire liver HCP (S2=1, cyto 5mPa*s): I_ang(10s, I=67 deg) = {T_int*cos2_67*I_cryst_liv_S1_cyto:.3f} (S2_min = {S2_min_cyto_all:.2f} > 1 IMPOSSIBLE!)")
    print(f"     Entire liver random axes (S2~N^-1/2={S2_rand_mac:.2e}, cyto): I_ang(10s, I=67 deg) = {T_int*cos2_67*I_cryst_liv_rand_cyto:.3e} (deficit = {I_req_5deg/(T_int*cos2_67*I_cryst_liv_rand_cyto):.2e}x)")
    assert S2_min_water_all > 1.0  # EVEN IN PURE WATER AT 100% PERFECT ALIGNMENT IT FAILS AT I=67 DEG!!

    # 1(g). SPM Magnetite cluster (d=20 nm, phi=0.30, 1 um dia, cyto 5 mPa*s) & Cryptic Magnetite VSM threshold
    d_spm = 20e-9
    V_spm = (np.pi / 6.0) * d_spm**3
    m_spm = Ms_mag * V_spm
    phi_spm = 0.30
    chi_spm = mu_0 * phi_spm * Ms_mag**2 * V_spm / (3.0 * kT_bird)
    V_cl_1um = (np.pi / 6.0) * (1.0e-6)**3
    Ia_spm_1cl, Ib_spm_1cl, Lam_spm_1cl = spm_magnetostriction(V_cl_1um, chi_spm, eta_cyto, T_bird, drag_coeff=22/9)
    # Volume ratio (SPM mag vs HCP ferritin SP at same viscosity & drag):
    vol_boost = (chi_spm / (1.0 + chi_spm / 3.0))**4 / (chi_fer_hcp / (1.0 + chi_fer_hcp / 3.0))**4
    # Minimum number of 1 um SPM magnetite clusters for 5 deg compass (I=67 deg, T_int=10 s):
    N_cl_5deg = int(np.ceil(I_req_5deg / (T_int * cos2_67 * Ia_spm_1cl)))
    # Total iron mass of those N_cl_5deg SPM magnetite clusters:
    m_Fe_spm_req = N_cl_5deg * (phi_spm * V_cl_1um) * rho_mag * f_Fe_in_Fe3O4
    frac_Fe_spm_vs_liver = m_Fe_spm_req / m_Fe_liver
    # Room-temperature low-field induced magnetic moment ratio (SPM magnetite vs 2 mg liver ferritin):
    # M_fer(B0) = N_fer_liver * (alpha_fer_sp / mu_0) * B0
    # M_spm(B0) = N_cl_5deg * V_cl_1um * (chi_spm / (1 + chi_spm/3)) * B0 / mu_0
    M_liv_fer_50uT = N_fer_liver * (alpha_fer_sp / mu_0) * B0
    M_spm_req_50uT = N_cl_5deg * V_cl_1um * (chi_spm / (1.0 + chi_spm / 3.0)) * (B0 / mu_0)
    # Compare also cryptic SD magnetite (50 nm x 20 chain): how many chains for 5 deg at I=67 deg in 10 s?
    d_sd = 50e-9
    N_c_sd = 20
    m_sd = N_c_sd * Ms_mag * (np.pi / 6.0) * d_sd**3
    L_sd = N_c_sd * d_sd
    delta_perp_20 = -0.662 + 0.917 / N_c_sd - 0.050 / N_c_sd**2
    gamma_r_sd = np.pi * eta_cyto * L_sd**3 / (3.0 * (np.log(N_c_sd) + delta_perp_20))
    I_ang_dot_1sd = (m_sd * B0)**2 / (2.0 * gamma_r_sd * kT_bird)
    # Isotropic 3-axis (1D hinge: 1/3, 2D gimbal: 2/3): take 1D hinge 1/3 * cos^2(67)
    N_sd_5deg = int(np.ceil(I_req_5deg / (T_int * cos2_67 * (1.0 / 3.0) * I_ang_dot_1sd)))
    m_Fe_sd_req = N_sd_5deg * N_c_sd * ((np.pi / 6.0) * d_sd**3) * rho_mag * f_Fe_in_Fe3O4
    frac_Fe_sd_vs_liver = m_Fe_sd_req / m_Fe_liver
    M_rs_sd_req = N_sd_5deg * m_sd  # Room-temperature saturation remanence (A*m^2) vs 0 for ferritin!

    print(f"\n[1g] SPM Magnetite (d=20 nm, phi=0.30, 1 um vesicle, cyto 5 mPa*s) vs Cryptic Magnetite VSM Test:")
    print(f"     m_p={m_spm:.3e} A*m^2 ({m_spm/mu_B:.0f} mu_B), chi_0={chi_spm:.2f}, Lambda_eq={Lam_spm_1cl:.3f} kT")
    print(f"     Per-volume Fisher boost (SPM mag / HCP ferritin SP) = {vol_boost:.3e}x")
    print(f"     1 cluster: I_ang_dot={Ia_spm_1cl:.4e} rad^-2/s, I_BB_dot={Ib_spm_1cl:.3e} T^-2/s")
    print(f"     For 5 deg at I=67 deg in 10 s: N_cl = {N_cl_5deg} clusters (m_Fe = {m_Fe_spm_req*1e12:.2f} ng = {frac_Fe_spm_vs_liver:.2e} of 2 mg liver Fe)")
    print(f"     50 uT moment ratio (minimal SPM mag / 2 mg liver ferritin) = {M_spm_req_50uT/M_liv_fer_50uT:.3f}")
    # SPM magnetite map budgets (200 nT and 50 nT in 10 s; quadrupolar sphere is rotationally isotropic for B0!)
    N_cl_200nT = int(np.ceil((1.0 / (200e-9)**2) / (T_int * Ib_spm_1cl)))
    N_cl_50nT = int(np.ceil((1.0 / (50e-9)**2) / (T_int * Ib_spm_1cl)))
    m_mag_1cl = phi_spm * V_cl_1um * rho_mag  # kg Fe3O4 per 1 um SPM cluster
    print(f"     For 200 nT map (10 s, continuous ceiling): N_cl = {N_cl_200nT} clusters ({N_cl_200nT*m_mag_1cl*1e12:.2f} ng Fe3O4)")
    print(f"     For 50 nT map  (10 s, continuous ceiling): N_cl = {N_cl_50nT} clusters ({N_cl_50nT*m_mag_1cl*1e12:.1f} ng Fe3O4)")
    print(f"     For cryptic SD chains (50 nm x 20, 1D-hinge 3-axis, continuous ceiling): N_sd = {N_sd_5deg} chains (m_Fe = {m_Fe_sd_req*1e15:.3f} pg = {frac_Fe_sd_vs_liver:.2e} of liver Fe)")
    print(f"     Room-T IRM remanence of minimal SD chains: M_rs = {M_rs_sd_req:.3e} A*m^2 (ferritin M_rs = 0!)")

    return {
        "chi_fer_hcp": chi_fer_hcp, "chi_fer_curie_hcp": chi_fer_curie_hcp,
        "vol_boost": vol_boost, "N_cl_5deg": N_cl_5deg, "N_sd_5deg": N_sd_5deg,
        "Ia_spm_1cl": Ia_spm_1cl, "Ib_spm_1cl": Ib_spm_1cl,
    }


# =============================================================================
# 2. THEOREM 2: CIRCUIT-INDEPENDENT 3D FARADAY INDUCTION & CUPULA SHUNT
# =============================================================================
def verify_theorem_2():
    banner("THEOREM 2: 3D MULTI-CANAL THEVENIN-GIRSANOV INDUCTION, CUPULA SHUNT & SHARK SCALING")
    rng = np.random.default_rng(20260895)

    # Pigeon semicircular canal published parameters (Nimpf 2019; Dickman 1996; Nordmann 2025; Kattnig 2026)
    R_p = 3.0e-3              # m (6 mm canal diameter)
    r_d = 150e-6              # m (150 um membranous duct lumen radius)
    sigma_e = 1.8             # S/m (150 mM KCl endolymph at 40 C)
    A_p = np.pi * R_p**2      # 28.274 mm^2
    R_loop = (2.0 * np.pi * R_p) / (sigma_e * np.pi * r_d**2)  # 148.148 kOhm
    omega_scan = 3.0          # rad/s (~172 deg/s continuous 3D RMS head scanning)
    omega_sacc = np.deg2rad(700.0)  # 12.217 rad/s (Nimpf 2019 saccadic peak)
    T_int = 10.0              # s
    cos2_67 = np.cos(np.deg2rad(67.0))**2

    # 2(a). Verify 6-canal 3D Fisher information tensor via exact time-domain matched-filter Monte Carlo!
    # Simulate 6 orthogonal canals (2 bilateral triads) with isotropic 3D rotation omega(t) and Johnson-Nyquist noise
    dt = 1e-3
    n_t = int(T_int / dt)
    t_grid = np.arange(n_t) * dt
    # Construct smooth isotropic 3D head-scanning trajectory with exact RMS |omega| = omega_scan
    # and <omega_i omega_j> = (1/3) omega_scan^2 delta_ij:
    w_x = omega_scan * np.sqrt(2.0 / 3.0) * np.cos(2.0 * np.pi * 0.5 * t_grid)
    w_y = omega_scan * np.sqrt(2.0 / 3.0) * np.cos(2.0 * np.pi * 0.8 * t_grid + 0.7)
    w_z = omega_scan * np.sqrt(2.0 / 3.0) * np.cos(2.0 * np.pi * 1.1 * t_grid + 1.9)
    W_traj = np.column_stack([w_x, w_y, w_z])  # (n_t, 3)
    # Check empirical isotropy of W_traj:
    W_cov = (W_traj.T @ W_traj) / n_t
    # Exact tensor integral: I_B0 = (A^2 / (kT R_loop)) * int (|w|^2 I - w w^T) dt
    I_tensor_exact = (A_p**2 / (kT_bird * R_loop)) * (
        np.sum(np.sum(W_traj**2, axis=1)) * np.eye(3) - (W_traj.T @ W_traj)
    ) * dt
    I_tensor_iso = (np.pi**2 * sigma_e * R_p**3 * r_d**2 * omega_scan**2 * T_int / (3.0 * kT_bird)) * np.eye(3)

    # Monte Carlo MLE estimation of B0 in R^3 from 6 noisy canals (2 ears x 3 orthogonal canals):
    # Each canal k has signal E_k(t) = -A_p (omega(t) x n_k) . B0 = H_k(t) . B0
    # Discrete noise per step dt: Var(xi) = 2 kT R_loop / dt
    H_blocks = []
    for _ear in range(2):
        for axis in range(3):
            n_k = np.zeros(3)
            n_k[axis] = 1.0
            # -A_p * (omega x n_k)
            H_k = -A_p * np.cross(W_traj, n_k)
            H_blocks.append(H_k)
    H_all = np.vstack(H_blocks)  # (6*n_t, 3)
    noise_var = 2.0 * kT_bird * R_loop / dt
    HTH_inv = linalg.inv(H_all.T @ H_all)
    # Run 2000 independent noisy realizations of GLS/MLE estimator B_hat = (H^T H)^-1 H^T (H B0 + xi)
    # Since H^T xi ~ N(0, noise_var * H^T H), simulate directly via Cholesky of noise_var * (H^T H)^-1
    # AND independently simulate 500 full time-series realizations to verify zero shortcut error!
    n_mc_full = 500
    B_errs = np.zeros((n_mc_full, 3))
    sigma_step = np.sqrt(noise_var)
    for m in range(n_mc_full):
        xi = rng.normal(0.0, sigma_step, size=len(H_all))
        B_errs[m] = HTH_inv @ (H_all.T @ xi)
    cov_mc = np.cov(B_errs.T, ddof=1)
    cov_exact = linalg.inv(I_tensor_exact)
    rel_cov_err = linalg.norm(cov_mc - cov_exact) / linalg.norm(cov_exact)

    # Pure yaw test: rank-2 blind axis along z!
    W_yaw = np.column_stack([np.zeros(n_t), np.zeros(n_t), omega_scan * np.sqrt(2.0) * np.cos(2.0 * np.pi * 0.5 * t_grid)])
    I_yaw = (A_p**2 / (kT_bird * R_loop)) * (
        np.sum(np.sum(W_yaw**2, axis=1)) * np.eye(3) - (W_yaw.T @ W_yaw)
    ) * dt
    assert abs(I_yaw[2, 2]) / I_yaw[0, 0] < 1e-14

    I_B_dot_6c = I_tensor_iso[0, 0] / T_int
    I_ang_dot_6c = B0**2 * I_B_dot_6c
    I_head67_10s = T_int * cos2_67 * I_ang_dot_6c
    t_5deg_67_hr = (I_req_5deg / (cos2_67 * I_ang_dot_6c)) / 3600.0
    sigma_B_10s_uT = (1.0 / np.sqrt(T_int * I_B_dot_6c)) * 1e6
    t_200nT_days = ((1.0 / (200e-9)**2) / I_B_dot_6c) / 86400.0
    E_sacc_nV = A_p * omega_sacc * B0 * 1e9
    E_field_sacc_nVcm = (0.5 * R_p * omega_sacc * B0) * 1e7

    print(f"[2a] Pigeon 6-canal zero-shunt Thévenin-Girsanov tensor (R=3 mm, r_d=150 um, R_loop={R_loop/1e3:.2f} kOhm):")
    print(f"     Noise PSD sqrt(4 kT R_loop) = {np.sqrt(4*kT_bird*R_loop)*1e9:.2f} nV/sqrt(Hz)")
    print(f"     Nimpf (2019) saccade check (700 deg/s): EMF = {E_sacc_nV:.2f} nV, E_ind = {E_field_sacc_nVcm:.2f} nV/cm")
    print(f"     Full time-series 6-canal MC (N={n_mc_full}): ||Cov_MC - I^-1|| / ||I^-1|| = {rel_cov_err:.3%}")
    print(f"     Pure yaw I_zz = {I_yaw[2,2]:.2e} (exact rank-2 blind axis along z)")
    print(f"     Isotropic omega_rms=3 rad/s, T=10 s (ZERO-SHUNT CEILING):")
    print(f"       I_heading(I=67 deg, 10 s) = {I_head67_10s:.4e} rad^-2 (deficit = {I_req_5deg/I_head67_10s:.0f}x, time for 5 deg = {t_5deg_67_hr:.2f} h)")
    print(f"       Map sigma_B(10 s) = {sigma_B_10s_uT:.1f} uT (time for 200 nT = {t_200nT_days:.1f} days)")
    assert rel_cov_err < 0.12
    assert abs(I_tensor_exact[0, 0] - I_tensor_iso[0, 0]) / I_tensor_iso[0, 0] < 1e-12

    # 2(b). Exact nodal circuit verification of cupula-shunt & impedance-matching retention eta_circuit
    # Circuit: Node 1 = voltage across R_epi || R_shunt driven by (E, R_loop)
    # Nodal admittance Y = 1/R_loop + 1/R_shunt + 1/R_epi
    # Signal V_sig = (E / R_loop) / Y; Thermal current noise PSD = 4 kT * Y => V_noise PSD = 4 kT / Y
    # => SNR^2/s = V_sig^2 / (2 kT / Y) = (E^2 / (2 kT R_loop)) * (1 / (R_loop * Y))!
    # Check against formula eta_circuit = 1 / (1 + R_loop/R_shunt + R_loop/R_epi)!
    L_cup = 0.4e-3
    r_amp = 300e-6
    R_shunt_pigeon = L_cup / (sigma_e * np.pi * r_amp**2)
    R_epi_pigeon = 100e6 / 3000.0
    for R_sh, R_ep, desc in [
        (1e12, 1e12, "Ideal insulating cupula + high-Z epi"),
        (R_shunt_pigeon, 1e12, "Pigeon endolymph-swollen cupula (L=0.4mm, r_amp=300um) + high-Z epi"),
        (R_shunt_pigeon, R_epi_pigeon, "Pigeon swollen cupula + 3000 hair cells (R_m=100 MOhm => R_epi=33.33 kOhm)"),
        (1e12, 60e3, "Shark Ampulla of Lorenzini (insulated wall + R_epi=60 kOhm, R_c=31.83 kOhm)"),
    ]:
        R_src = R_loop if "Pigeon" in desc or "Ideal" in desc else 0.10 / (4.0 * np.pi * (0.5e-3)**2)
        Y = 1.0 / R_src + 1.0 / R_sh + 1.0 / R_ep
        V_sig_per_E = (1.0 / R_src) / Y
        R_tot = 1.0 / Y
        eta_nodal = (V_sig_per_E**2 / R_tot) * R_src
        eta_formula = 1.0 / (1.0 + R_src / R_sh + R_src / R_ep)
        assert abs(eta_nodal - eta_formula) < 1e-14
        print(f"     [Circuit] {desc}: eta_circuit = {eta_formula:.5e}")

    eta_pigeon_cup = 1.0 / (1.0 + R_loop / R_shunt_pigeon + R_loop / R_epi_pigeon)
    eta_pigeon_cup_only = 1.0 / (1.0 + R_loop / R_shunt_pigeon)
    t_5deg_shunt_days = (I_req_5deg / (cos2_67 * I_ang_dot_6c * eta_pigeon_cup)) / 86400.0
    # Even at Nimpf (2019) extreme 700 deg/s continuous 3D rotation:
    scale_sacc = (omega_sacc / omega_scan)**2
    t_5deg_sacc_zero_min = (I_req_5deg / (cos2_67 * I_ang_dot_6c * scale_sacc)) / 60.0
    t_5deg_sacc_shunt_days = (I_req_5deg / (cos2_67 * I_ang_dot_6c * scale_sacc * eta_pigeon_cup)) / 86400.0
    print(f"[2b] Pigeon swollen cupula: R_shunt={R_shunt_pigeon:.1f} Ohm, R_epi={R_epi_pigeon/1e3:.2f} kOhm")
    print(f"     eta_cupula_only = {eta_pigeon_cup_only:.4e}, eta_total = {eta_pigeon_cup:.4e}")
    print(f"     Total 6-canal heading deficit (I=67 deg, 10 s, 3 rad/s) = {I_req_5deg/(I_head67_10s*eta_pigeon_cup):.2e}x (time = {t_5deg_shunt_days:.1f} days!)")
    print(f"     Even at continuous 700 deg/s 3D saccades: zero-shunt time = {t_5deg_sacc_zero_min:.2f} min, swollen-cupula time = {t_5deg_sacc_shunt_days:.2f} days (deficit = {I_req_5deg/(I_head67_10s*scale_sacc*eta_pigeon_cup):.0f}x)!")
    # Adversarial anatomical & cupula-conductivity sensitivity (r_d = 170 um, sigma_cup = 0.1 * sigma_e):
    for r_d_sens, cup_frac, lbl in [
        (150e-6, 0.1, "r_d=150 um, sigma_cup=0.1*sigma_e"),
        (170e-6, 1.0, "r_d=170 um, sigma_cup=1.0*sigma_e"),
        (170e-6, 0.1, "r_d=170 um, sigma_cup=0.1*sigma_e"),
    ]:
        R_loop_s = (2.0 * R_p) / (sigma_e * r_d_sens**2)
        R_sh_s = L_cup / (cup_frac * sigma_e * np.pi * r_amp**2)
        eta_s = 1.0 / (1.0 + R_loop_s / R_sh_s + R_loop_s / R_epi_pigeon)
        I_h67_s = I_head67_10s * (r_d_sens / r_d)**2
        def_zero_s = I_req_5deg / I_h67_s
        def_tot_s = I_req_5deg / (I_h67_s * eta_s)
        print(f"     [Sens] {lbl}: R_loop={R_loop_s/1e3:.2f} kOhm, zero-shunt def={def_zero_s:.0f}x, eta={eta_s:.4e}, total def={def_tot_s:.2e}x")
        assert def_zero_s > 3000.0 and def_tot_s > 5e4

    # 2(c). Maxwell-Wagner dielectric relaxation (rectilinear flight cancellation) & Shark Ampulla comparison
    tau_MW = 80.0 * eps_0 / sigma_e
    # Shark Ampulla of Lorenzini (Waltman 1966; Kalmijn 1982; Adair et al. 1998)
    L_shark = 0.10            # m (10 cm canal)
    a_shark = 0.5e-3          # m (1 mm diameter)
    sigma_gel = 4.0           # S/m (seawater/gel)
    v_shark = 0.5             # m/s
    R_shark = L_shark / (sigma_gel * np.pi * a_shark**2)  # 31.831 kOhm
    E_shark = v_shark * B0 * L_shark  # 2.50 uV
    I_shark_1c = E_shark**2 / (2.0 * kT_shark * R_shark)
    I_pigeon_1c = (A_p * omega_scan * B0)**2 / (2.0 * kT_bird * R_loop)
    ratio_1c_zero_shunt = I_shark_1c / I_pigeon_1c
    ratio_formula = (2.0 / np.pi) * (sigma_gel * T_bird / (sigma_e * T_shark)) * (a_shark**2 * L_shark * v_shark**2) / (R_p**3 * r_d**2 * omega_scan**2)
    assert abs(ratio_1c_zero_shunt - ratio_formula) / ratio_formula < 1e-13
    eta_shark = 1.0 / (1.0 + R_shark / 60e3)  # Representative high-Z ampullary epithelium R_epi ~ 60 kOhm, R_shunt >> R_shark
    I_shark_1c_loaded = I_shark_1c * eta_shark
    ratio_1c_with_shunt = ratio_1c_zero_shunt * (eta_shark / eta_pigeon_cup)
    # Kalmijn 5 nV/cm = 0.5 uV/m threshold across 10 cm => 50 nV
    E_kalm = 0.5e-6 * L_shark
    SNR2_kalm_1c = E_kalm**2 / (2.0 * kT_shark * R_shark) * eta_shark
    # RF-vs-DC frequency asymmetry at 1.315 MHz, B1 = 15 nT
    f_rf = 1.315e6
    B1_rf = 15e-9
    E_rf_pigeon = A_p * (2.0 * np.pi * f_rf) * B1_rf
    E_dc_pigeon = A_p * omega_scan * B0

    print(f"[2c] Rectilinear flight Maxwell-Wagner time tau_MW = {tau_MW:.3e} s")
    print(f"     Shark Ampulla (L=10 cm, 2a=1 mm, R={R_shark/1e3:.2f} kOhm, v=0.5 m/s): EMF={E_shark*1e6:.2f} uV, I_1c(zero-shunt)={I_shark_1c:.3e}, I_1c(loaded, eta={eta_shark:.3f})={I_shark_1c_loaded:.3e} rad^-2/s")
    print(f"     Shark/Pigeon 1-canal ratio: zero-shunt = {ratio_1c_zero_shunt:.3e}x, with cupula shunt = {ratio_1c_with_shunt:.3e}x")
    print(f"     Kalmijn 5 nV/cm (50 nV, eta_shark={eta_shark:.3f}): 1-canal SNR^2/s = {SNR2_kalm_1c:.2f} (100 canals, 1 s => SNR = {np.sqrt(100*SNR2_kalm_1c):.1f})")
    print(f"     Pigeon canal RF (1.315 MHz, 15 nT) peak EMF = {E_rf_pigeon*1e6:.2f} uV vs DC (3 rad/s) = {E_dc_pigeon*1e9:.2f} nV (ratio = {E_rf_pigeon/E_dc_pigeon:.1f}x; power = {(E_rf_pigeon/E_dc_pigeon)**2:.2e}x)")

    return {
        "R_loop": R_loop, "I_head67_10s": I_head67_10s, "eta_pigeon_cup": eta_pigeon_cup,
        "I_shark_1c": I_shark_1c, "ratio_1c_zero_shunt": ratio_1c_zero_shunt,
        "ratio_1c_with_shunt": ratio_1c_with_shunt,
    }


# =============================================================================
# 3. THEOREM 3: SINGLE-DOMAIN MAGNETITE TORQUE-TRANSDUCERS & 2-STATE CHANNEL
# =============================================================================
def verify_theorem_3():
    banner("THEOREM 3: SD MAGNETITE (UNTETHERED SATURATION, CHAIN TRADEOFF & 2-STATE CHANNEL)")
    rng = np.random.default_rng(20260896)

    # 3(a). Exact Boltzmann numerical quadrature verifying Untethered 1/B0^2 Intensity Saturation
    # vs Elastic-Tether Escape across x = m B0 / kT in [0.5, 50]
    def untethered_quad(x):
        # p(u) propto exp(x u) on u in [-1, 1]; shift by -x for numerical stability
        Z, _ = integrate.quad(lambda u: np.exp(x * (u - 1.0)), -1.0, 1.0)
        mean_u, _ = integrate.quad(lambda u: u * np.exp(x * (u - 1.0)) / Z, -1.0, 1.0)
        var_u, _ = integrate.quad(lambda u: (u - mean_u)**2 * np.exp(x * (u - 1.0)) / Z, -1.0, 1.0)
        # B0^2 * i_BB = x^2 * var_u; i_theta = x^2 * (1/2) * E[1 - u^2]
        mean_s2, _ = integrate.quad(lambda u: (1.0 - u**2) * np.exp(x * (u - 1.0)) / Z, -1.0, 1.0)
        return x**2 * var_u, 0.5 * x**2 * mean_s2

    max_err_uBB = 0.0
    max_err_uth = 0.0
    for x in [0.5, 2.0, 5.0, 10.0, 20.0, 50.0]:
        b2_iBB_num, ith_num = untethered_quad(x)
        b2_iBB_exact = 1.0 - (x / np.sinh(x))**2 if x < 100 else 1.0
        L_x = 1.0 / np.tanh(x) - 1.0 / x
        ith_exact = x * L_x
        max_err_uBB = max(max_err_uBB, abs(b2_iBB_num - b2_iBB_exact))
        max_err_uth = max(max_err_uth, abs(ith_num - ith_exact))
        assert b2_iBB_num < 1.0 + 1e-12
        if x <= 15.0:
            assert b2_iBB_num < 1.0
    print(f"[3a] Untethered SD Boltzmann quadrature (x in [0.5, 50]):")
    print(f"     Max |B0^2 i_BB - (1 - x^2/sinh^2 x)| = {max_err_uBB:.2e} (strictly < 1.0 for all x!)")
    print(f"     Max |i_theta - x L(x)|               = {max_err_uth:.2e}")
    assert max_err_uBB < 1e-12 and max_err_uth < 1e-12

    # Elastic-tether Boltzmann quadrature in 1D hinge potential U(th)/kT = (1/2) k_t (th - th0)^2 - x cos(th)
    # Choose th0 = pi/2 + x/k_t so equilibrium sits at th_bar = pi/2!
    def tethered_quad(x, k_t):
        th0 = 0.5 * np.pi + x / k_t
        def logw(th):
            return -0.5 * k_t * (th - th0)**2 + x * np.cos(th)
        th_grid = np.linspace(-np.pi, 2.0 * np.pi, 4000)
        lw_max = np.max(logw(th_grid))
        Z, _ = integrate.quad(lambda th: np.exp(logw(th) - lw_max), -np.pi, 2.0 * np.pi, limit=200)
        mc, _ = integrate.quad(lambda th: np.cos(th) * np.exp(logw(th) - lw_max) / Z, -np.pi, 2.0 * np.pi, limit=200)
        vc, _ = integrate.quad(lambda th: (np.cos(th) - mc)**2 * np.exp(logw(th) - lw_max) / Z, -np.pi, 2.0 * np.pi, limit=200)
        return x**2 * vc

    print("     Elastic-tether escape at th_bar = pi/2 (k_tilde = x vs Gaussian approx x) & continuous-path penalty E[sin^2 th] = 2L(x)/x:")
    for x in [5.0, 15.0, 45.0]:
        val_eq = tethered_quad(x, x)
        val_unt = 1.0 - (x / np.sinh(x))**2
        L_x = 1.0 / np.tanh(x) - 1.0 / x
        path_gain = x / (2.0 * L_x)
        _, ith_chk = untethered_quad(x)
        assert abs(2.0 * ith_chk / x**2 - 2.0 * L_x / x) < 1e-13
        print(f"       x={x:4.1f}: B0^2 i_BB(tether, k=x) = {val_eq:.4f} (Gaussian: {x:.1f}), untethered = {val_unt:.6f}, snapshot gain = {val_eq/val_unt:.2f}x, path-rate gain = {path_gain:.2f}x")
        assert val_eq > 0.85 * x

    # 3(b). Inverse Chain-Length Hydrodynamic Tradeoff (Tirado-Martinez-Garcia de la Torre drag)
    def chain_metrics(N_c, d_m, eta_val, T_val):
        kT = k_B * T_val
        V1 = (np.pi / 6.0) * d_m**3
        m = N_c * Ms_mag * V1
        x = m * B0 / kT
        L = N_c * d_m
        if N_c == 1:
            gamma_r = np.pi * eta_val * d_m**3  # exact Stokes sphere 8 pi eta (d/2)^3
        else:
            p = float(N_c)
            delta_perp = -0.662 + 0.917 / p - 0.050 / p**2
            gamma_r = np.pi * eta_val * L**3 / (3.0 * (np.log(p) + delta_perp))
        I_BB_dot = m**2 / (2.0 * gamma_r * kT)
        I_ang_dot = B0**2 * I_BB_dot
        tau_r = gamma_r / (max(x, 1.0) * kT)  # relaxation time at matched tether stiffness k_tilde = x
        return m, x, L, gamma_r, I_BB_dot, I_ang_dot, tau_r

    print(f"\n[3b] Chain-Length Hydrodynamic Tradeoff (d=50 nm, cyto 5 mPa*s, T_turtle=25 C):")
    rates_N = []
    for N_c in [1, 3, 5, 10, 15, 20, 30, 50]:
        m, x, L, gr, ibb, iang, tr = chain_metrics(N_c, 50e-9, eta_cyto, T_turtle)
        rates_N.append((N_c, ibb))
        print(f"     N={N_c:2d}: m={m*1e15:5.3f} fAm^2, x={x:5.2f}, tau_r={tr*1e3:6.2f} ms, I_BB_dot={ibb:.3e} T^-2/s, I_BB_dot/N={ibb/N_c:.3e}")
    # Verify peak rate occurs at small N (around N=3-5) and decays monotonically for N >= 5!
    ibb_by_N = dict(rates_N)
    assert ibb_by_N[5] > ibb_by_N[10] > ibb_by_N[20] > ibb_by_N[50]

    # 3(c). All-Regime Nonlinear Mehler-Hermite Two-State Mechanosensitive Channel (Piezo1/TRP)
    # Transduction Efficiency eta_ch(zeta, r, n_ch) where r = tau_gate / tau_r and p_o(z) = 1 / (1 + exp(-zeta * z)).
    # Analytical formula from Mehler's kernel on OU Z(t) + Poisson jump resets of constant total rate k_tot = 1/tau_gate:
    #   eta_ch(zeta, r, n_ch) = c_1(zeta)^2 / [ r / (4 n_ch) + sum_{n odd >= 1} (c_n(zeta)^2 / n) * (1 - (1/n_ch) * n r / (1 + n r)) ]
    # where c_n(zeta) = E[ p_o(Z) * He_n(Z) / sqrt(n!) ] for Z ~ N(0, 1).
    from numpy.polynomial.hermite_e import hermeval
    # Gauss-Hermite quadrature on standard normal Z ~ N(0,1):
    gh_x, gh_w = np.polynomial.hermite.hermgauss(80)
    z_nodes = np.sqrt(2.0) * gh_x
    z_weights = gh_w / np.sqrt(np.pi)

    def hermite_c_coeffs(zeta_val, n_max=25):
        po_z = 1.0 / (1.0 + np.exp(-np.clip(zeta_val * z_nodes, -500, 500)))
        coeffs = {}
        for n in range(1, n_max + 1, 2):
            vec = np.zeros(n + 1)
            vec[n] = 1.0
            He_n = hermeval(z_nodes, vec)
            coeffs[n] = np.sum(z_weights * po_z * He_n) * math.exp(-0.5 * math.lgamma(n + 1))
        return coeffs

    def eta_ch_mehler(zeta_val, r_val, n_ch=1, n_max=25):
        coeffs = hermite_c_coeffs(zeta_val, n_max=n_max)
        c1 = coeffs[1]
        # Exact all-n_ch Mehler-Hermite formula combining diagonal (1/n_ch) and off-diagonal ((n_ch-1)/n_ch):
        #   denom = r/(4 n_ch) + sum_{n odd} (c_n^2 / n) * (1 - (1/n_ch) * n r / (1 + n r))
        # Guaranteed <= 1 for all (zeta, r, n_ch) by Data Processing Inequality!
        mech_sum = sum(
            (cn**2 / n) * (1.0 - (1.0 / n_ch) * (n * r_val) / (1.0 + n * r_val))
            for n, cn in coeffs.items()
        )
        return c1**2 / (r_val / (4.0 * n_ch) + mech_sum)

    # Hard-threshold (1-bit quantization) limit zeta -> inf, r -> 0, n_ch = 1:
    # For g(z) = Theta(z), Cov(Theta(Z(u)), Theta(Z(0))) = (1/(2 pi)) arcsin(e^{-u}) (Grothendieck's identity),
    # and int_0^inf arcsin(e^{-u}) du = (pi/2) ln 2, so sum_{n odd} c_n^2 / n = (ln 2)/4.
    # With c_1^2 = 1/(2 pi), the 1-bit OU time-average ceiling is eta_ch(inf, 0, 1) = 2 / (pi ln 2) = 0.91844811...
    eta_1bit_exact = 2.0 / (np.pi * np.log(2.0))
    # Verify via direct quadrature of int_0^inf arcsin(e^{-u}) du = (pi/2) ln 2:
    arcsin_int, _ = integrate.quad(lambda u: np.arcsin(np.exp(-u)), 0.0, np.inf)
    assert abs(arcsin_int - 0.5 * np.pi * np.log(2.0)) < 1e-10
    # Verify Mehler sum converges to 2 / (pi ln 2) at large zeta (exact step coeffs via lgamma):
    def check_step_eta():
        # Exact c_{2k+1} = (-1)^k * (2k-1)!! / sqrt(2 pi (2k+1)!)
        # => c_{2k+1}^2 = ((2k-1)!!)^2 / (2 pi (2k+1)!)
        s = 0.0
        for k in range(3000):
            # log((2k-1)!!) = lgamma(2k+1) - k ln 2 - lgamma(k+1)
            log_df = math.lgamma(2*k + 1) - k * math.log(2.0) - math.lgamma(k + 1)
            c2 = math.exp(2.0 * log_df - math.lgamma(2*k + 2)) / (2.0 * np.pi)
            s += c2 / (2*k + 1)
        return (1.0 / (2.0 * np.pi)) / s
    eta_1bit_series = check_step_eta()
    assert abs(eta_1bit_series - eta_1bit_exact) < 1e-5

    tau_r_sim = 0.050      # s
    tau_gate_sim = 0.0025  # s (r = tau_gate / tau_r = 0.05)
    r_sim = tau_gate_sim / tau_r_sim

    def simulate_channel_efficiency(zeta_val, tau_r_val, tau_gate_val, n_ch=1, T_tot=8.0, dt_s=4e-4, n_runs=3000):
        k_tot = 1.0 / tau_gate_val
        n_s = int(T_tot / dt_s)
        alpha = np.exp(-dt_s / tau_r_val)
        sd_step = np.sqrt(1.0 - alpha**2)
        x = rng.normal(0.0, 1.0, size=n_runs)
        p_init = 1.0 / (1.0 + np.exp(-np.clip(zeta_val * x, -500, 500)))
        s = (rng.random((n_ch, n_runs)) < p_init[None, :]).astype(np.float64)
        s_sum = np.zeros(n_runs)
        p_jump = 1.0 - np.exp(-k_tot * dt_s)
        for _ in range(n_s):
            x = alpha * x + sd_step * rng.normal(size=n_runs)
            po = 1.0 / (1.0 + np.exp(-np.clip(zeta_val * x, -500, 500)))
            jump = rng.random((n_ch, n_runs)) < p_jump
            s = np.where(jump, (rng.random((n_ch, n_runs)) < po[None, :]).astype(np.float64), s)
            s_sum += s.mean(axis=0)
        s_bar = s_sum / n_s
        var_sbar = np.var(s_bar, ddof=1)
        c1_exact = hermite_c_coeffs(zeta_val, n_max=3)[1]
        I_ch_mc = c1_exact**2 / var_sbar
        I_mech_timeavg = T_tot / (2.0 * tau_r_val)
        return I_ch_mc / I_mech_timeavg

    eta_04_ex = eta_ch_mehler(0.4, r_sim, n_ch=1)
    eta_04_mc = simulate_channel_efficiency(0.4, tau_r_sim, tau_gate_sim, n_ch=1, T_tot=8.0, dt_s=5e-4, n_runs=3000)
    eta_10_ex = eta_ch_mehler(1.0, r_sim, n_ch=1)
    eta_10_mc = simulate_channel_efficiency(1.0, tau_r_sim, tau_gate_sim, n_ch=1, T_tot=8.0, dt_s=5e-4, n_runs=3000)
    eta_10_n4 = eta_ch_mehler(1.0, r_sim, n_ch=4)
    eta_10_n4_mc = simulate_channel_efficiency(1.0, tau_r_sim, tau_gate_sim, n_ch=4, T_tot=8.0, dt_s=5e-4, n_runs=2000)
    # Check DPI compliance (eta <= 1) and multi-channel soft-coupling convergence -> 1.0 (surpassing 2/(pi ln 2))!
    eta_many_soft = eta_ch_mehler(0.05, r_sim, n_ch=10**6)
    assert 0.99 < eta_many_soft <= 1.0

    # Adversarial check: state-dependent Eyring-Bell kinetics k_open(z)=k0*exp(+zeta*z/2), k_close(z)=k0*exp(-zeta*z/2)
    def simulate_eyring_bell(zeta_val, tau_r_val, tau_gate_val, T_tot=8.0, dt_s=5e-4, n_runs=2000):
        k0 = 1.0 / (2.0 * tau_gate_val)
        n_s = int(T_tot / dt_s)
        alpha = np.exp(-dt_s / tau_r_val)
        sd_step = np.sqrt(1.0 - alpha**2)
        x = rng.normal(0.0, 1.0, size=n_runs)
        po0 = 1.0 / (1.0 + np.exp(-np.clip(zeta_val * x, -500, 500)))
        s = (rng.random(n_runs) < po0).astype(np.float64)
        s_sum = np.zeros(n_runs)
        for _ in range(n_s):
            x = alpha * x + sd_step * rng.normal(size=n_runs)
            half_zx = np.clip(0.5 * zeta_val * x, -20.0, 20.0)
            k_op = k0 * np.exp(half_zx)
            k_cl = k0 * np.exp(-half_zx)
            k_tot_z = k_op + k_cl
            po = k_op / k_tot_z
            jump = rng.random(n_runs) < (1.0 - np.exp(-k_tot_z * dt_s))
            s = np.where(jump, (rng.random(n_runs) < po).astype(np.float64), s)
            s_sum += s
        var_sbar = np.var(s_sum / n_s, ddof=1)
        c1_val = hermite_c_coeffs(zeta_val, n_max=3)[1]
        return (c1_val**2 / var_sbar) / (T_tot / (2.0 * tau_r_val))

    eta_bell_mc = simulate_eyring_bell(1.0, tau_r_sim, tau_gate_sim)
    # Find optimal coupling zeta* maximizing eta_ch(zeta, r_sim, n_ch=1)
    res_opt = optimize.minimize_scalar(lambda z: -eta_ch_mehler(z, r_sim, n_ch=1), bounds=(0.5, 10.0), method="bounded")
    zeta_opt = res_opt.x
    eta_opt = -res_opt.fun
    eta_1bit_r = eta_ch_mehler(40.0, r_sim, n_ch=1, n_max=35)
    print(f"\n[3c] Mehler-Hermite two-state Piezo1/TRP channel efficiency (r = tau_gate/tau_r = {r_sim:.3f}):")
    print(f"     1-bit hard-threshold time-average ceiling (zeta->inf, r->0, n_ch=1): 2/(pi ln 2) = {eta_1bit_exact:.6f} (series: {eta_1bit_series:.6f})")
    print(f"     Multi-channel soft limit (zeta=0.05, n_ch=10^6): eta = {eta_many_soft:.6f} -> 1.0 (DPI compliant)")
    print(f"     zeta=0.4, n_ch=1: Mehler = {eta_04_ex:.4f}, MC = {eta_04_mc:.4f} (rel err = {abs(eta_04_mc-eta_04_ex)/eta_04_ex:.2%})")
    print(f"     zeta=1.0, n_ch=1: Mehler = {eta_10_ex:.4f}, MC = {eta_10_mc:.4f} (rel err = {abs(eta_10_mc-eta_10_ex)/eta_10_ex:.2%}); Eyring-Bell MC = {eta_bell_mc:.4f}")
    print(f"     zeta=1.0, n_ch=4: Mehler = {eta_10_n4:.4f}, MC = {eta_10_n4_mc:.4f} (rel err = {abs(eta_10_n4_mc-eta_10_n4)/eta_10_n4:.2%})")
    print(f"     Optimal soft coupling at r=0.05 (n_ch=1): zeta* = {zeta_opt:.3f} => eta* = {eta_opt:.4f} (vs hard-threshold at r=0.05: {eta_1bit_r:.4f})")
    assert abs(eta_04_mc - eta_04_ex) / eta_04_ex < 0.06
    assert abs(eta_10_mc - eta_10_ex) / eta_10_ex < 0.06
    assert abs(eta_10_n4_mc - eta_10_n4) / eta_10_n4 < 0.06
    assert abs(eta_bell_mc - eta_10_ex) / eta_10_ex < 0.08
    assert eta_opt > eta_1bit_r  # Soft optimal Boltzmann coupling beats hard thresholding at finite r!

    return {
        "eta_ch_1": eta_10_ex, "eta_ch_opt": eta_opt, "zeta_opt": zeta_opt,
        "eta_ch_4": eta_10_n4, "eta_1bit_exact": eta_1bit_exact,
        "chain_metrics": chain_metrics,
    }


# =============================================================================
# 4. THEOREM 4: JOINT BICOORDINATE MAGNETIC MAP (B0, I) & VESTIBULAR COUPLING
# =============================================================================
def verify_theorem_4(t3_out):
    banner("THEOREM 4: JOINT BICOORDINATE MAP (B0, I), VESTIBULAR COUPLING & SPECIES BUDGETS")
    rng = np.random.default_rng(20260897)
    chain_metrics = t3_out["chain_metrics"]
    eta_ch = t3_out["eta_ch_1"]  # exact deterministic Mehler-Hermite nonlinear 1-channel efficiency (zeta=1, r=0.05)

    # 4(a). Asymptotic 2x2 Cramér-Rao covariance of (B0, I) from noisy 3-axis head-frame B + noisy downward otolith gravity g!
    # Standard IGRF sign convention: +z downward so in Northern Hemisphere B_z = +B0 sin(I) and +B . g / |B| = sin(I).
    I_true_deg = 57.0  # North Atlantic / Florida-Carolina loggerhead habitat
    I_true = np.deg2rad(I_true_deg)
    B_true = np.array([B0 * np.cos(I_true), 0.0, B0 * np.sin(I_true)])
    g_true = np.array([0.0, 0.0, 1.0])  # local downward unit vector so +B . g / |B| = sin(I)

    sigma_B_comp = 150e-9              # 150 nT per head-frame magnetic axis
    sigma_g_deg = 0.5                  # 0.5 deg vestibular otolith tilt noise per axis
    sigma_g = np.deg2rad(sigma_g_deg)

    n_mc = 100000
    B_hat = B_true + rng.normal(0.0, sigma_B_comp, size=(n_mc, 3))
    # Perturb unit gravity vector isotropically in tangent plane (x, y) by N(0, sigma_g^2) and normalize
    dg_xy = rng.normal(0.0, sigma_g, size=(n_mc, 2))
    g_hat = np.column_stack([dg_xy[:, 0], dg_xy[:, 1], np.ones(n_mc)])
    g_hat /= np.linalg.norm(g_hat, axis=1, keepdims=True)

    B0_est = np.linalg.norm(B_hat, axis=1)
    sin_I_est = np.clip(np.sum(B_hat * g_hat, axis=1) / B0_est, -1.0, 1.0)
    I_est = np.arcsin(sin_I_est)

    var_B0_mc = np.var(B0_est, ddof=1)
    var_I_mc = np.var(I_est, ddof=1)
    cov_BI_mc = np.cov(B0_est, I_est, ddof=1)[0, 1]
    corr_BI_mc = cov_BI_mc / np.sqrt(var_B0_mc * var_I_mc)

    var_B0_exact = sigma_B_comp**2
    var_I_exact = (sigma_B_comp / B0)**2 + sigma_g**2
    print(f"[4a] Joint (B0, I) map Monte Carlo (I={I_true_deg} deg, sigma_B={sigma_B_comp*1e9:.0f} nT, sigma_g={sigma_g_deg} deg, N={n_mc}):")
    print(f"     sigma_B0: MC = {np.sqrt(var_B0_mc)*1e9:.3f} nT vs analytical = {np.sqrt(var_B0_exact)*1e9:.3f} nT (SO(3) immune to sigma_g!)")
    print(f"     sigma_I:  MC = {np.rad2deg(np.sqrt(var_I_mc)):.4f} deg vs analytical = {np.rad2deg(np.sqrt(var_I_exact)):.4f} deg")
    print(f"     Corr(B0, I): MC = {corr_BI_mc:+.4f} vs analytical = 0.0000")
    assert abs(np.sqrt(var_B0_mc) - np.sqrt(var_B0_exact)) / np.sqrt(var_B0_exact) < 0.015
    assert abs(np.sqrt(var_I_mc) - np.sqrt(var_I_exact)) / np.sqrt(var_I_exact) < 0.015
    assert abs(corr_BI_mc) < 0.015

    # 4(b). Species-by-cue resource budgets (Loggerhead Sea Turtle & Homing Pigeon, T_int = 10 s, 3-axis 1D-hinge SD chains)
    # Chain baseline: d = 50 nm, N_c = 20 crystals (m = 0.628 fA*m^2, x = 7.63 at 25 C / 7.27 at 40 C), cyto 5 mPa*s,
    # 1D-hinge 3-axis factor = 1/3, single-channel nonlinear Piezo1 efficiency eta_ch (0.8002)
    _, x_t, _, _, I_BB_1c_t, _, _ = chain_metrics(20, 50e-9, eta_cyto, T_turtle)
    _, x_p, _, _, I_BB_1c_p, _, _ = chain_metrics(20, 50e-9, eta_cyto, T_bird)
    T_int = 10.0
    m_chain_mag = 20 * (np.pi / 6.0) * (50e-9)**3 * rho_mag  # kg magnetite per chain

    print(f"\n[4b] Cephalic SD Magnetite Receptor Budgets (50 nm x 20 chain, 3-axis 1D-hinge, eta_ch={eta_ch:.3f}, T=10 s):")
    tasks = [
        ("Turtle regional map (sigma_B = 1000 nT, ~250 km)", I_BB_1c_t, 1000e-9),
        ("Turtle/Pigeon conservative map (sigma_B = 200 nT, ~50 km)", I_BB_1c_t, 200e-9),
        ("Turtle/Pigeon fine natal map (sigma_B = 50 nT, ~12 km)", I_BB_1c_t, 50e-9),
        ("Pigeon high-precision map (sigma_B = 20 nT, ~5 km, 40C)", I_BB_1c_p, 20e-9),
        ("Pigeon overcast 5 deg compass (I=67 deg, 40C)", I_BB_1c_p, None),
    ]
    for label, I_BB_1c, sig_B in tasks:
        if sig_B is not None:
            J_1chain = (1.0 / 3.0) * eta_ch * I_BB_1c * T_int
            N_rec = int(np.ceil((1.0 / sig_B**2) / J_1chain))
            mass_pg = N_rec * m_chain_mag * 1e15
            sig_I_mag_deg = np.rad2deg(sig_B / B0)
            print(f"     {label}:")
            print(f"       N_rec = {N_rec:6d} chains ({20*N_rec:7d} crystals, {mass_pg:8.2f} pg = {mass_pg*1e-3:7.4f} ng Fe3O4), mag-only sigma_I = {sig_I_mag_deg:.3f} deg")
        else:
            cos2_67 = np.cos(np.deg2rad(67.0))**2
            J_ang_1chain = (1.0 / 3.0) * eta_ch * (B0**2 * I_BB_1c) * cos2_67 * T_int
            N_rec = int(np.ceil(I_req_5deg / J_ang_1chain))
            mass_pg = N_rec * m_chain_mag * 1e15
            print(f"     {label}:")
            print(f"       N_rec = {N_rec:6d} chains ({20*N_rec:7d} crystals, {mass_pg:6.2f} pg Fe3O4)")

    # 4(c). Check Eder et al. (2012 PNAS) isolated vertebrate candidate magnetoreceptor cell (m = 4 fA*m^2, compact 1 um)
    m_eder = 4.0e-15  # A*m^2
    R_eder = 0.5e-6   # m (1 um compact intracellular cluster)
    gamma_r_eder = 8.0 * np.pi * eta_cyto * R_eder**3
    I_BB_eder = m_eder**2 / (2.0 * gamma_r_eder * kT_turtle)
    print(f"\n[4c] Eder et al. (2012) candidate cell (m=4 fA*m^2, R=0.5 um, cyto 5 mPa*s):")
    print(f"     x = mB0/kT = {m_eder*B0/kT_turtle:.1f}, I_BB_dot = {I_BB_eder:.3e} T^-2/s, 1-cell sigma_B(10s) = {1/np.sqrt(10*I_BB_eder)*1e9:.1f} nT!")
    assert 1.0 / np.sqrt(10.0 * I_BB_eder) < 1e-6

    # 4(d). Axial geomagnetic dipole gradients (R_E = 6371 km, B_eq = 30.5 uT) verifying spatial map scales
    R_E_km = 6371.0
    B_eq_nT = 30500.0
    print(f"\n[4d] Axial Geomagnetic Dipole Gradients (R_E={R_E_km:.0f} km, B_eq={B_eq_nT/1e3:.1f} uT):")
    for I_deg, tag in [(57.0, "North Atlantic loggerhead"), (67.0, "European homing pigeon")]:
        lam = np.arctan(0.5 * np.tan(np.deg2rad(I_deg)))
        dB_ds = (B_eq_nT * 3.0 * np.sin(lam) * np.cos(lam) / np.sqrt(1.0 + 3.0 * np.sin(lam)**2)) / R_E_km
        dI_ds_deg = np.rad2deg((2.0 / (np.cos(lam)**2 * (1.0 + 4.0 * np.tan(lam)**2))) / R_E_km)
        lat_floor_km = sigma_g_deg / dI_ds_deg
        print(f"     I={I_deg:.0f} deg ({tag}): |dB0/ds| = {dB_ds:.2f} nT/km, |dI/ds| = {dI_ds_deg:.4f} deg/km, sigma_g=0.5 deg floor = {lat_floor_km:.1f} km")
        assert 3.0 < dB_ds < 6.0 and 0.005 < dI_ds_deg < 0.015


if __name__ == "__main__":
    t0 = time.perf_counter()
    print(f"PC-000894 Verification Suite | Circular CRB: 5 deg => I >= {I_req_5deg:.4f}, 1 deg => I >= {I_req_1deg:.2f}")
    t1 = verify_theorem_1()
    t2 = verify_theorem_2()
    t3 = verify_theorem_3()
    verify_theorem_4(t3)
    dt_all = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {dt_all:.2f} s.")
    print("=" * 78)
