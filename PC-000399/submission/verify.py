#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000399:
"Thermo-optic shift of collective modes in a dye-cavity photon condensate"

Self-contained first-principles numerical verification (stdlib + numpy + scipy only):
  1. Exact conservative 2D GPE symmetries (Kohn's theorem w1 = Omega, 2D SO(2,1)
     Pitaevskii-Rosch breathing w0 = 2*Omega, quadrupole dispersion, Goldstone mode).
  2. Exact 3D layered mirror-DBR-solvent-DBR-mirror thermal Green's function identities,
     passivity/spectral positivity, solvent thermal floor L_z/(12 K_s), and DBR bottleneck.
  3. Diagnosis of the conservative thermo-optic GPE anti-damping pathology (Im w_m > 0
     for m = 0, 1, 2), universal high-frequency 4:2:1 anti-damping ratio, full dimensionless
     retardation curve D_tilde in [1e-6, 1e2], and Gaussian variational error quantification.
  4. Microscopic open-dissipative dye-cavity + 3D heat-diffusion solver (exact Laguerre-Gauss
     nonlinear steady state + exact 3*Nr x 3*Nr nonlinear oBdG eigenproblem), verified via:
       - Zero-projection finite-difference Jacobian check (< 1e-7 across all blocks)
       - Exact U(1) Goldstone zero mode (< 1e-11)
       - Exact particle-hole symmetry w <-> -w* (< 1e-12)
       - Exact dye balance & First-Law energy conservation (< 1e-12)
       - Exponential spectral convergence with basis cutoff Nr = 16, 20, 24, 30
       - Thermodynamic insensitivity to Kennard-Stepanov partition theta_KS in [0, 1]
  5. Complete physical collective-mode spectra (m = 1, 0, 2), damping decomposition,
     mirror/DBR/solvent/N/thermalization/trap-curvature/bare-Kerr sweeps, First-Law
     radiative-cooling sign reversal, and both exact dynamical stability boundaries
     (spatial-hole-burning N_SHB(w_p) and thermo-optic Hopf threshold g_th_crit(D_tilde)).
  6. Driven linear-response susceptibility chi_m(omega) vs complex oBdG poles, independent
     2D Cartesian FFT nonlinear coupled PDE ringdown (intermediate retardation + physical
     GHz cavity, including conservative growth, open damping, and above-Hopf growth),
     Talbot inverse-Laplace pulsed thermal buildup, and Cramér-Rao experimental resolvability.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import eval_genlaguerre, gammaln, j0
from scipy.linalg import eig, solve
from scipy.sparse.linalg import LinearOperator, eigsh
from scipy.optimize import root, brentq, curve_fit
from scipy.interpolate import CubicSpline

# Exact SI physical constants
HBAR = 1.054571817e-34
C_LIGHT = 2.99792458e8
KB = 1.380649e-23
NA = 6.02214076e23
EV_J = 1.602176634e-19


# ==============================================================================
# Core Spectral Basis & Exact 3D Layered Thermal Green's Function
# ==============================================================================
def build_lg_basis(m, Nr, Nq=160, rmax=16.0):
    """Orthonormal 2D radial Laguerre-Gauss basis phi_{n,m}(r) on composite Gauss-Legendre grid."""
    n1 = Nq // 2
    n2 = Nq - n1
    rmid = 6.0
    t1, wt1 = leggauss(n1)
    r1 = 0.5 * rmid * (t1 + 1.0)
    wr1 = 0.5 * rmid * wt1
    t2, wt2 = leggauss(n2)
    r2 = rmid + 0.5 * (rmax - rmid) * (t2 + 1.0)
    wr2 = 0.5 * (rmax - rmid) * wt2
    r = np.concatenate([r1, r2])
    w_r = np.concatenate([wr1, wr2]) * r

    u = r**2
    phi = np.zeros((Nr, Nq), dtype=np.float64)
    for n in range(Nr):
        log_norm = 0.5 * (np.log(2.0) + gammaln(n + 1) - gammaln(n + m + 1))
        phi[n, :] = np.exp(log_norm + 0.5 * m * np.log(u) - 0.5 * u) * eval_genlaguerre(n, m, u)

    gram_err = np.max(np.abs((phi * w_r[None, :]) @ phi.T - np.eye(Nr)))
    assert gram_err < 1e-13, f"LG basis orthonormality error {gram_err}"

    return dict(m=m, Nr=Nr, Nq=Nq, r=r, w_r=w_r, phi=phi, S=phi.T, A=phi * w_r[None, :],
                E0=2.0 * np.arange(Nr) + m + 1.0)


def G_th_3d_phys(k_phys, omega_phys, Km, Dm, Ks, Ds, Lz, d_dbr=0.0, Kb=1.3, Db=7.5e-7, Hm=np.inf):
    """
    Exact 3D layered mirror-DBR-solvent-DBR-mirror thermal Green's function:
      G_th(k_perp, omega) = T_bar(k_perp, omega) / Q_2D(k_perp, omega)  [K / (W/m^2)].
    """
    k = np.asarray(k_phys, dtype=np.complex128)
    h = 0.5 * Lz
    qs = np.sqrt(k**2 - 1j * omega_phys / Ds)
    qm = np.sqrt(k**2 - 1j * omega_phys / Dm)

    if np.isfinite(Hm):
        zm = qm * Hm
        coth_m = np.where(np.real(zm) > 25.0, 1.0, 1.0 / np.tanh(zm))
        Ysub = Km * qm * coth_m
    else:
        Ysub = Km * qm

    if d_dbr > 0.0:
        qb = np.sqrt(k**2 - 1j * omega_phys / Db)
        thb = np.tanh(qb * d_dbr)
        Ym = Kb * qb * (Ysub + Kb * qb * thb) / (Kb * qb + Ysub * thb)
    else:
        Ym = Ysub

    x = qs * h
    ths = np.tanh(x)
    small = np.abs(x) < 1e-4
    sinc_x = np.where(small, 1.0 - x**2 / 3.0 + 2.0 * x**4 / 15.0, ths / x)
    oms_over_x2 = np.where(small, 1.0 / 3.0 - 2.0 * x**2 / 15.0 + 17.0 * x**4 / 315.0,
                           (1.0 - ths / x) / (x**2))
    den = Ym + Ks * qs * ths
    return (0.5 * sinc_x + (Ym * h / (2.0 * Ks)) * oms_over_x2) / den


_K_QUAD_CACHE = {}


def build_K_th_matrix(basis, K_func_dimless, Nk=180):
    """
    Exact Laguerre-Gauss matrix of nonlocal thermal kernel via Hankel eigenfunction property:
      K^{(m)}_{n,n'} = (-1)^{n+n'} int_0^inf k dk phi_{n,m}(k) K_dimless(k) phi_{n',m}(k).
    """
    m, Nr = basis["m"], basis["Nr"]
    key = (m, Nr, Nk)
    if key not in _K_QUAD_CACHE:
        t1, wt1 = leggauss(Nk // 2)
        k1 = 0.5 * 2.0 * (t1 + 1.0)
        wk1 = 0.5 * 2.0 * wt1
        t2, wt2 = leggauss(Nk // 2)
        k2 = 2.0 + 0.5 * 14.0 * (t2 + 1.0)
        wk2 = 0.5 * 14.0 * wt2
        k = np.concatenate([k1, k2])
        wk = np.concatenate([wk1, wk2])
        u = k**2
        phi_k = np.zeros((Nr, len(k)), dtype=np.float64)
        for n in range(Nr):
            log_norm = 0.5 * (np.log(2.0) + gammaln(n + 1) - gammaln(n + m + 1))
            phi_k[n, :] = np.exp(log_norm + 0.5 * m * np.log(u) - 0.5 * u) * eval_genlaguerre(n, m, u)
        signs = np.outer((-1.0) ** np.arange(Nr), (-1.0) ** np.arange(Nr))
        _K_QUAD_CACHE[key] = (k, wk, phi_k, signs)
    k, wk, phi_k, signs = _K_QUAD_CACHE[key]
    Kv = K_func_dimless(k)
    weight = wk * k * Kv
    return ((phi_k * weight[None, :]) @ phi_k.T) * signs


def make_cavity_params(
    mirror="fused_silica",
    solvent="ethylene_glycol",
    N_phot=1e5,
    Gamma_abs=1.0e11,
    kappa_c=1.0e9,
    Gamma_par=2.5e8,
    wp_over_lho=2.5,
    Rc=1.0,
    Lz=1.5e-6,
    c_dye_mM=1.5,
    d_dbr=0.0,
    g0_tilde=0.0,
    theta_KS=0.2,
    Phi_F=0.95,
    eta_out=0.70,
    include_bg_heat=True,
    thermo_scale=1.0,
    lam0=585e-9,
):
    """Construct complete physical & dimensionless parameter dictionary for a dye microcavity."""
    mirrors = {
        "bk7":          (1.11, 5.2e-7),
        "fused_silica": (1.38, 8.3e-7),
        "sapphire":     (35.0, 1.1e-5),
        "sic":          (370.0, 1.6e-4),
        "diamond":      (2000.0, 1.1e-3),
    }
    solvents = {
        "ethylene_glycol": dict(n0=1.43, dndT=-2.6e-4, Ks=0.258, cs=2.705e6),
        "methanol":        dict(n0=1.33, dndT=-4.0e-4, Ks=0.202, cs=2.004e6),
    }
    Km, Dm = mirrors[mirror] if isinstance(mirror, str) else mirror
    sv = solvents[solvent] if isinstance(solvent, str) else solvent
    n0, dndT, Ks, cs = sv["n0"], sv["dndT"], sv["Ks"], sv["cs"]
    Ds = Ks / cs

    lam_p, lam_zpl, lam_fl = 532e-9, 545e-9, 570e-9
    T0 = 300.0

    omega0 = 2.0 * np.pi * C_LIGHT / lam0
    omega_p = 2.0 * np.pi * C_LIGHT / lam_p
    omega_zpl = 2.0 * np.pi * C_LIGHT / lam_zpl
    omega_fl = 2.0 * np.pi * C_LIGHT / lam_fl

    m_ph = HBAR * omega0 * n0**2 / C_LIGHT**2
    Omega = (C_LIGHT / n0) * np.sqrt(2.0 / (Rc * Lz))
    l_ho = np.sqrt(HBAR / (m_ph * Omega))
    alpha_th = -HBAR * omega0 * (dndT / n0) * thermo_scale

    beta = 1.0 / (KB * T0)
    dE_p = HBAR * (omega_p - omega_zpl)
    dE_cav = HBAR * (omega_zpl - omega0)
    E_nr = HBAR * omega_zpl - Phi_F * HBAR * omega_fl
    kappa_nr_cav = (1.0 - eta_out) * kappa_c

    KS_ratio = np.exp(beta * dE_cav)
    rho_M_phys = c_dye_mM * NA * Lz

    p = dict(
        mirror=mirror, solvent=solvent,
        Km=Km, Dm=Dm, Ks=Ks, Ds=Ds, cs=cs, Lz=Lz, d_dbr=d_dbr,
        n0=n0, dndT=dndT, Rc=Rc, T0=T0, eta_out=eta_out, Phi_F=Phi_F,
        omega0=omega0, omega_p=omega_p, omega_fl=omega_fl,
        m_ph=m_ph, Omega=Omega, l_ho=l_ho, alpha_th=alpha_th,
        N_phot=N_phot,
        rho_M=rho_M_phys * l_ho**2,
        G_down=Gamma_abs / Omega,
        G_up=(Gamma_abs * KS_ratio) / Omega,
        kappa_c=kappa_c / Omega,
        G_par=Gamma_par / Omega,
        beta_t=beta * HBAR * Omega,
        beta_up=theta_KS * beta * HBAR * Omega,
        beta_down=(1.0 - theta_KS) * beta * HBAR * Omega,
        E_p=dE_p / (HBAR * Omega),
        E_nr=E_nr / (HBAR * Omega),
        E_cav=dE_cav / (HBAR * Omega),
        E_solv=omega0 / Omega,
        kappa_solv=kappa_nr_cav / Omega,
        wp=wp_over_lho,
        g0=g0_tilde,
        include_bg_heat=include_bg_heat,
    )
    p["eta_prime"] = 0.5 * (p["G_up"] * p["beta_up"] - p["G_down"] * p["beta_down"])

    def K_dimless(k_tilde, w_tilde):
        if p["alpha_th"] == 0.0:
            return np.zeros_like(k_tilde, dtype=np.complex128)
        G = G_th_3d_phys(k_tilde / l_ho, w_tilde * Omega, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)
        return (alpha_th * Omega / l_ho**2) * G

    p["K_dimless"] = K_dimless
    return p


def pump_profile(r, wp):
    return np.ones_like(r) if np.isinf(wp) else np.exp(-(r**2) / (wp**2))


# ==============================================================================
# Exact Open-Dissipative Steady State & Linearized oBdG Eigenproblem
# ==============================================================================
def compute_steady_state(p, b0, init_guess=None):
    """Exact zero-projection Galerkin axisymmetric steady state (psi_0, f_0, V_th0, mu, P0)."""
    Nr = b0["Nr"]; r = b0["r"]; S = b0["S"]; A = b0["A"]; E0 = b0["E0"]
    prof = pump_profile(r, p["wp"])
    K0_mat = np.real(build_K_th_matrix(b0, lambda k: p["K_dimless"](k, 0.0)))

    if p["include_bg_heat"] and np.isfinite(p["wp"]) and p["alpha_th"] != 0.0:
        rmax_bg = max(6.0 * p["wp"], 20.0)
        Nr_bg, Nk_bg = 180, 200
        t, wt = leggauss(Nr_bg)
        rp = 0.5 * rmax_bg * (t + 1.0)
        wrp = 0.5 * rmax_bg * wt * rp
        prof_bg = pump_profile(rp, p["wp"])
        tk1, wtk1 = leggauss(Nk_bg // 2)
        k1 = 0.5 * (4.0 / p["wp"]) * (tk1 + 1.0)
        wk1 = 0.5 * (4.0 / p["wp"]) * wtk1
        tk2, wtk2 = leggauss(Nk_bg // 2)
        k2 = (4.0 / p["wp"]) + 0.5 * (12.0 - 4.0 / p["wp"]) * (tk2 + 1.0)
        wk2 = 0.5 * (12.0 - 4.0 / p["wp"]) * wtk2
        k_bg = np.concatenate([k1, k2]); wk_bg = np.concatenate([wk1, wk2])
        K_k = np.real(p["K_dimless"](k_bg, 0.0))
        M_bg = (j0(np.outer(r, k_bg)) * (wk_bg * k_bg * K_k)[None, :]) @ (j0(np.outer(k_bg, rp)) * wrp[None, :])
    else:
        M_bg, prof_bg = None, None

    def eval_fields(c_vec, P0):
        psi_rad = S @ c_vec
        n0 = (p["N_phot"] / (2.0 * np.pi)) * (np.abs(psi_rad)**2)
        P_r = P0 * prof
        f_th = P_r / (P_r + p["G_par"])
        denom_base = P_r + p["G_par"] + ((p["G_up"] + p["G_down"]) / p["rho_M"]) * n0
        f0 = (P_r + (p["G_down"] / p["rho_M"]) * n0) / denom_base

        if M_bg is not None:
            P_bg = P0 * prof_bg
            f_th_bg = P_bg / (P_bg + p["G_par"])
            Q_bg_rp = p["E_p"]*p["rho_M"]*P_bg*(1.0 - f_th_bg) + p["E_nr"]*p["rho_M"]*p["G_par"]*f_th_bg
            V_bg = M_bg @ Q_bg_rp
        else:
            V_bg = np.zeros_like(r)
        Q_bg_r = p["E_p"]*p["rho_M"]*P_r*(1.0 - f_th) + p["E_nr"]*p["rho_M"]*p["G_par"]*f_th

        V_th0 = V_bg.copy()
        Hpsi_rad = S @ (E0 * c_vec) + (V_th0 + p["g0"]*n0) * psi_rad
        for _ in range(15):
            E_dens = (p["N_phot"] / (2.0 * np.pi)) * np.real(np.conj(psi_rad) * Hpsi_rad)
            denom = denom_base - (2.0 * p["eta_prime"] / p["rho_M"]) * E_dens
            f0_new = (P_r + (p["G_down"]/p["rho_M"])*n0 + (p["G_down"]*p["beta_down"]/p["rho_M"])*E_dens) / denom
            eta0 = 0.5 * (p["G_up"]*p["beta_up"]*f0_new + p["G_down"]*p["beta_down"]*(1.0 - f0_new))
            kappa_loc = p["G_up"]*f0_new - p["G_down"]*(1.0 - f0_new)
            Q_tot = (
                p["E_p"]*p["rho_M"]*P_r*(1.0 - f0_new)
                + p["E_nr"]*p["rho_M"]*p["G_par"]*f0_new
                + p["E_cav"]*(kappa_loc*n0 - 2.0*eta0*E_dens)
                + p["E_solv"]*p["kappa_solv"]*n0
            )
            V_th_new = V_bg + S @ (K0_mat @ (A @ (Q_tot - Q_bg_r)))
            Hpsi_rad = S @ (E0 * c_vec) + (V_th_new + p["g0"]*n0) * psi_rad
            if np.max(np.abs(V_th_new - V_th0)) < 1e-15 and np.max(np.abs(f0_new - f0)) < 1e-15:
                f0, V_th0 = f0_new, V_th_new
                break
            f0, V_th0 = f0_new, V_th_new

        eta0 = 0.5 * (p["G_up"]*p["beta_up"]*f0 + p["G_down"]*p["beta_down"]*(1.0 - f0))
        kappa_loc = p["G_up"]*f0 - p["G_down"]*(1.0 - f0)
        E_dens = (p["N_phot"] / (2.0 * np.pi)) * np.real(np.conj(psi_rad) * Hpsi_rad)
        Q_tot = (
            p["E_p"]*p["rho_M"]*P_r*(1.0 - f0)
            + p["E_nr"]*p["rho_M"]*p["G_par"]*f0
            + p["E_cav"]*(kappa_loc*n0 - 2.0*eta0*E_dens)
            + p["E_solv"]*p["kappa_solv"]*n0
        )
        return dict(psi_rad=psi_rad, n0=n0, P_r=P_r, f0=f0, V_th0=V_th0, V_bg=V_bg,
                    eta0=eta0, kappa_loc=kappa_loc, Hpsi_rad=Hpsi_rad, E_dens=E_dens, Q_tot=Q_tot, Q_bg_r=Q_bg_r)

    def unpack(x):
        c_re = x[:Nr]
        c_im = np.concatenate([[0.0], x[Nr:2*Nr-1]])
        return c_re + 1j*c_im, x[2*Nr-1], x[2*Nr]

    def residual(x):
        c_vec, mu, P0 = unpack(x)
        st = eval_fields(c_vec, P0)
        V_tot = st["V_th0"] + p["g0"]*st["n0"]
        Hc = E0*c_vec + A @ (V_tot * st["psi_rad"])
        eta_H_psi_c = A @ (st["eta0"] * st["Hpsi_rad"])
        H_eta_psi_c = E0 * (A @ (st["eta0"] * st["psi_rad"])) + A @ (V_tot * st["eta0"] * st["psi_rad"])
        diss_KS = -0.5j * (eta_H_psi_c + H_eta_psi_c)
        gain_c = 0.5j * (A @ ((st["kappa_loc"] - p["kappa_c"]) * st["psi_rad"]))
        res_c = Hc + gain_c + diss_KS - mu * c_vec
        norm_eq = np.real(np.vdot(c_vec, c_vec)) - 1.0
        return np.concatenate([np.real(res_c), np.imag(res_c), [norm_eq]])

    if init_guess is None:
        f_th_est = (p["G_down"] + p["kappa_c"]) / (p["G_up"] + p["G_down"])
        P0_est = p["G_par"] * f_th_est / (1.0 - f_th_est) * 1.05
        if np.isfinite(p["wp"]):
            P0_est += (p["N_phot"] * p["kappa_c"]) / (p["rho_M"] * np.pi * min(p["wp"], 4.0)**2 * 0.5)
        x0 = np.zeros(2*Nr + 1)
        x0[0] = 1.0; x0[2*Nr-1] = 1.2; x0[2*Nr] = P0_est
    else:
        x0 = init_guess

    sol = root(residual, x0, method="hybr", tol=1e-13)
    assert sol.success and np.linalg.norm(sol.fun) < 1e-11, f"SS failed: {sol.message}, res={np.linalg.norm(sol.fun)}"
    c_vec, mu, P0 = unpack(sol.x)
    if np.real(c_vec[0]) < 0:
        c_vec = -c_vec
    st = eval_fields(c_vec, P0)
    st.update(c_vec=c_vec, mu=mu, P0=P0, x_sol=sol.x)
    return st


def build_obdg_matrix(p, st, bm, omega_th):
    """Exact zero-projection Galerkin 3*Nr x 3*Nr oBdG matrix L^{(m)}(omega_th)."""
    Nr = bm["Nr"]; S = bm["S"]; A = bm["A"]; E0 = bm["E0"]
    scale_psi = np.sqrt(p["N_phot"] / (2.0 * np.pi))
    psi0 = scale_psi * st["psi_rad"]; psi0_c = np.conj(psi0)
    Hpsi0 = scale_psi * st["Hpsi_rad"]; Hpsi0_c = np.conj(Hpsi0)

    n0 = st["n0"]; V_tot0 = st["V_th0"] + p["g0"]*n0
    eta0 = st["eta0"]; kappa_loc = st["kappa_loc"]; gamma_net0 = kappa_loc - p["kappa_c"]
    P_r = st["P_r"]; E_dens = st["E_dens"]; eta_p = p["eta_prime"]

    def mul(g):
        return A @ (g[:, None] * S)

    HS = S * E0[None, :] + V_tot0[:, None] * S
    Hm = np.diag(E0) + mul(V_tot0)
    Anti_eta_H = A @ (eta0[:, None] * HS) + np.diag(E0) @ mul(eta0) + mul(V_tot0 * eta0)

    L0 = (Hm - st["mu"]*np.eye(Nr)) + 0.5j*mul(gamma_net0) - 0.5j*Anti_eta_H
    neg_L0_conj = -(Hm - st["mu"]*np.eye(Nr)) + 0.5j*mul(gamma_net0) - 0.5j*Anti_eta_H

    Km = build_K_th_matrix(bm, lambda k: p["K_dimless"](k, omega_th))

    q_df_func = (
        p["E_nr"]*p["rho_M"]*p["G_par"] - p["E_p"]*p["rho_M"]*P_r
        + p["E_cav"]*(p["G_up"] + p["G_down"])*n0 - 2.0*p["E_cav"]*eta_p*E_dens
    )
    q_dn_func = p["E_cav"]*kappa_loc + p["E_solv"]*p["kappa_solv"] - 2.0*p["E_cav"]*p["g0"]*eta0*n0

    RHS_u = mul(q_dn_func * psi0_c) - p["E_cav"]*(A @ ((eta0*Hpsi0_c)[:, None]*S + (eta0*psi0_c)[:, None]*HS))
    RHS_v = mul(q_dn_func * psi0)   - p["E_cav"]*(A @ ((eta0*Hpsi0)[:, None]*S   + (eta0*psi0)[:, None]*HS))
    RHS_df = mul(q_df_func)

    lhs_th = np.eye(Nr) + 2.0*p["E_cav"]*(Km @ mul(eta0 * n0))
    K_eff = solve(lhs_th, Km)
    Vth_u, Vth_v, Vth_df = K_eff @ RHS_u, K_eff @ RHS_v, K_eff @ RHS_df

    M_1m = mul((1.0 - 1j*eta0) * psi0)
    L_uu = L0 + mul((1.0 - 1j*eta0)*p["g0"]*n0) + M_1m @ Vth_u
    L_uv = mul((1.0 - 1j*eta0)*p["g0"]*(psi0**2)) + M_1m @ Vth_v
    L_uf = (
        M_1m @ Vth_df + 0.5j*(p["G_up"] + p["G_down"])*mul(psi0)
        - 0.5j*eta_p*(mul(Hpsi0) + np.diag(E0)@mul(psi0) + mul(V_tot0*psi0))
    )

    M_1p = mul((1.0 + 1j*eta0) * psi0_c)
    L_vu = -mul((1.0 + 1j*eta0)*p["g0"]*(psi0_c**2)) - M_1p @ Vth_u
    L_vv = neg_L0_conj - mul((1.0 + 1j*eta0)*p["g0"]*n0) - M_1p @ Vth_v
    L_vf = (
        -M_1p @ Vth_df + 0.5j*(p["G_up"] + p["G_down"])*mul(psi0_c)
        - 0.5j*eta_p*(mul(Hpsi0_c) + np.diag(E0)@mul(psi0_c) + mul(V_tot0*psi0_c))
    )

    Gamma_M0 = P_r + p["G_par"] + ((p["G_up"]+p["G_down"])/p["rho_M"])*n0 - (2.0*eta_p/p["rho_M"])*E_dens
    L_fu = (
        -1j*mul((kappa_loc/p["rho_M"])*psi0_c)
        + (1j/p["rho_M"])*(A @ ((eta0*Hpsi0_c)[:, None]*S + (eta0*psi0_c)[:, None]*HS))
        + (2j/p["rho_M"])*(mul(eta0*n0*p["g0"]*psi0_c) + mul(eta0*n0)@Vth_u)
    )
    L_fv = (
        -1j*mul((kappa_loc/p["rho_M"])*psi0)
        + (1j/p["rho_M"])*(A @ ((eta0*Hpsi0)[:, None]*S + (eta0*psi0)[:, None]*HS))
        + (2j/p["rho_M"])*(mul(eta0*n0*p["g0"]*psi0) + mul(eta0*n0)@Vth_v)
    )
    L_ff = -1j*mul(Gamma_M0) + (2j/p["rho_M"])*(mul(eta0*n0)@Vth_df)

    return np.block([[L_uu, L_uv, L_uf], [L_vu, L_vv, L_vf], [L_fu, L_fv, L_ff]])


def solve_mode(p, st, bm, w_guess, max_iter=12, tol=1e-13):
    """Solve exact nonlinear eigenvalue equation det[L^{(m)}(w) - w I] = 0."""
    w = complex(w_guess)
    for _ in range(max_iter):
        L = build_obdg_matrix(p, st, bm, w)
        evals = eig(L, right=False)
        idx = np.argmin(np.abs(evals - w))
        w_new = evals[idx]
        if abs(w_new - w) < tol:
            return w_new, evals
        w = w_new
    return w, evals


# ==============================================================================
# SECTION 1: Conservative Symmetries, 3D Green's Function & Anti-Damping Diagnosis
# ==============================================================================
def section1_conservative_and_3d_kernel():
    print("=" * 80)
    print("SECTION 1: CONSERVATIVE LIMITS, 3D THERMAL GREEN'S FUNCTION & ANTI-DAMPING")
    print("=" * 80)

    # 1A. Conservative 2D GPE exact symmetries (Kohn, 2D SO(2,1) Pitaevskii-Rosch, Quadrupole)
    print("\n[1A] Conservative 2D GPE exact symmetries (alpha_th = 0, Nr = 32):")
    Nr_c = 32
    b0c = build_lg_basis(0, Nr_c, Nq=180, rmax=18.0)
    b1c = build_lg_basis(1, Nr_c, Nq=180, rmax=18.0)
    b2c = build_lg_basis(2, Nr_c, Nq=180, rmax=18.0)
    c_prev = np.zeros(Nr_c); c_prev[0] = 1.0; mu_prev = 1.0
    for gN in [0.0, 2.0, 10.0, 40.0]:
        def res_gpe(x):
            cc = x[:Nr_c]; mu_ = x[Nr_c]
            psi = b0c["S"] @ cc
            V = gN * (psi**2) / (2.0 * np.pi)
            return np.concatenate([b0c["E0"]*cc + b0c["A"] @ (V*psi) - mu_*cc, [np.dot(cc, cc) - 1.0]])
        sol = root(res_gpe, np.concatenate([c_prev, [mu_prev]]), method="hybr", tol=1e-13)
        assert sol.success
        c0 = sol.x[:Nr_c]; mu0 = sol.x[Nr_c]
        if (b0c["S"][0] @ c0) < 0:
            c0 = -c0
        c_prev, mu_prev = c0.copy(), mu0
        psi_rad = b0c["S"] @ c0
        n0 = (psi_rad**2) / (2.0 * np.pi)
        w_out = {}
        for m, bm in [(0, b0c), (1, b1c), (2, b2c)]:
            H_lin = np.diag(bm["E0"] - mu0) + bm["A"] @ ((2.0 * gN * n0)[:, None] * bm["S"])
            Delta = bm["A"] @ ((gN * n0)[:, None] * bm["S"])
            B = np.block([[H_lin, Delta], [-Delta, -H_lin]])
            if m == 0:
                vG = np.concatenate([c0, -c0])
                assert np.linalg.norm(B @ vG) / np.linalg.norm(vG) < 1e-13
            ev = eig(B, right=False)
            pos = np.sort(np.real(ev[np.real(ev) > 1e-5]))
            w_out[m] = pos[0]
        print(f"  g0*N = {gN:4.1f}: mu/W = {mu0:7.4f} | w1/W = {w_out[1]:.12f} | w0/W = {w_out[0]:.12f} | w2/W = {w_out[2]:.12f}")
        assert abs(w_out[1] - 1.0) < 1e-11
        assert abs(w_out[0] - 2.0) < 1e-11

    # 1B. Exact 3D layered Green's function identities & spectral passivity
    print("\n[1B] Exact 3D layered heat-diffusion Green's function identities:")
    Ks, cs = 0.258, 2.705e6
    Ds = Ks / cs
    Lz = 1.5e-6; h = 0.5 * Lz
    k_test = np.logspace(3, 7, 40)
    w_test = np.logspace(2, 12, 40)
    # Homogeneous limit: Km = Ks, Dm = Ds -> (1/(2 h Ks q^2)) * (1 - (1 - exp(-2 q h))/(2 q h))
    q_hom = np.sqrt(k_test**2 - 1j * 1e6 / Ds)
    G_hom_num = G_th_3d_phys(k_test, 1e6, Ks, Ds, Ks, Ds, Lz)
    G_hom_ana = (1.0 / (2.0 * h * Ks * q_hom**2)) * (1.0 - (1.0 - np.exp(-2.0 * q_hom * h)) / (2.0 * q_hom * h))
    hom_err = np.max(np.abs(G_hom_num - G_hom_ana) / np.abs(G_hom_ana))
    assert hom_err < 1e-13
    # Thin-layer high-Km limit: G -> 1/(2 Km k) + Lz/(12 Ks)
    k_thin = 1e4
    G_diam = np.real(G_th_3d_phys(k_thin, 0.0, 2000.0, 1.1e-3, Ks, Ds, Lz))
    G_floor = 1.0 / (2.0 * 2000.0 * k_thin) + Lz / (12.0 * Ks)
    floor_err = abs(G_diam - G_floor) / G_floor
    assert floor_err < 1e-4
    # High-frequency limit: G -> i / (Lz * cs * omega) * [1 - (e_m/(e_m + e_s))/(q_s h)]
    w_hi = 2.421e11
    Km_fs, Dm_fs = 1.38, 8.3e-7
    G_hi = G_th_3d_phys(1e5, w_hi, Km_fs, Dm_fs, Ks, Ds, Lz)
    G_hi_lead = 1j / (Lz * cs * w_hi)
    hi_err = abs(G_hi - G_hi_lead) / abs(G_hi_lead)
    em_eff = Km_fs / np.sqrt(Dm_fs); es_eff = Ks / np.sqrt(Ds)
    qs_hi = np.sqrt(1e5**2 - 1j * w_hi / Ds)
    G_hi_nlo = (1.0 / (Lz * (Ks * 1e5**2 - 1j * w_hi * cs))) * (1.0 - (em_eff / (em_eff + es_eff)) / (qs_hi * h))
    hi_nlo_err = abs(G_hi - G_hi_nlo) / abs(G_hi_nlo)
    assert hi_err < 1e-3 and hi_nlo_err < 1e-6
    # Spectral positivity across all k, omega, and mirrors (bare & 2 um DBR)
    for Km, Dm in [(1.11, 5.2e-7), (1.38, 8.3e-7), (35.0, 1.1e-5), (2000.0, 1.1e-3)]:
        for d_dbr in [0.0, 2e-6]:
            G0 = np.real(G_th_3d_phys(k_test, 0.0, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr))
            for ww in [1e3, 1e5, 1e7, 1e9, 2.42e11]:
                Gw = G_th_3d_phys(k_test, ww, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)
                assert np.all(np.imag(Gw) > 0.0), "Im G_th must be strictly > 0!"
                assert np.all(G0 > np.real(Gw)), "G_th(k,0) > Re G_th(k,w) violated!"
    print(f"  Homogeneous 3D identity max rel err : {hom_err:.2e}")
    print(f"  High-Km solvent floor Lz/(12 Ks) err: {floor_err:.2e} (Lz/(12 Ks) = {Lz/(12*Ks):.4e} K m^2/W)")
    print(f"  High-freq i/(Lz cs Omega) rel err   : {hi_err:.2e} (with effusivity NLO: {hi_nlo_err:.2e})")
    print("  Spectral passivity Im G(k,w) > 0 and G(k,0) > Re G(k,w) verified for all mirrors/DBRs.")

    # 1C. Conservative GPE + 3D heat diffusion: downward shifts + nonphysical Im(w_m) > 0 + 4:2:1 ratio
    print("\n[1C] Conservative thermo-optic GPE + 3D heat diffusion (N=1e5, Q = kappa_c * dE_stokes * |psi|^2):")
    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)
    p_ref = make_cavity_params(mirror="fused_silica", N_phot=1e5, kappa_c=2.0e9, eta_out=1.0)
    Omega = p_ref["Omega"]; l_ho = p_ref["l_ho"]; alpha_th = p_ref["alpha_th"]
    dE_stokes = HBAR * (p_ref["omega_p"] - p_ref["omega0"])
    q_per_phot = (2.0e9 / Omega) * (dE_stokes / (HBAR * Omega))

    # Analytic high-frequency Gaussian prediction for Im(w_1):
    # Im(w1)_Gauss / Omega = (alpha_th * kappa_0 * N) / (4*pi * m_ph * Lz * cs * Omega^3 * l_ho^4)
    kappa_0 = 2.0e9 * dE_stokes
    im_w1_gauss = (alpha_th * kappa_0 * 1e5) / (4.0 * np.pi * p_ref["m_ph"] * Lz * cs * Omega**2 * l_ho**4)
    print(f"  Analytic high-freq Gaussian Im(w1) = +{im_w1_gauss:.4e} s^-1 (4:2:1 -> w0: +{0.5*im_w1_gauss:.4e}, w2: +{0.25*im_w1_gauss:.4e})")

    mirrors_list = [("bk7", 1.11, 5.2e-7), ("fused_silica", 1.38, 8.3e-7),
                    ("sapphire", 35.0, 1.1e-5), ("sic", 370.0, 1.6e-4), ("diamond", 2000.0, 1.1e-3)]
    for mname, Km, Dm in mirrors_list:
        def K_d(k_t, w_t):
            return (alpha_th * Omega / l_ho**2) * G_th_3d_phys(k_t / l_ho, w_t * Omega, Km, Dm, Ks, Ds, Lz)
        K0_m = np.real(build_K_th_matrix(b0, lambda k: K_d(k, 0.0)))
        c_g = np.zeros(Nr); c_g[0] = 1.0
        def res_cs(x):
            cc = x[:Nr]; mu_ = x[Nr]
            pr = b0["S"] @ cc
            n0_ = (1e5 / (2.0 * np.pi)) * pr**2
            Vt = b0["S"] @ (K0_m @ (b0["A"] @ (q_per_phot * n0_)))
            return np.concatenate([b0["E0"]*cc + b0["A"] @ (Vt*pr) - mu_*cc, [np.dot(cc, cc) - 1.0]])
        sol = root(res_cs, np.concatenate([c_g, [1.15]]), method="hybr", tol=1e-13)
        assert sol.success
        c0 = sol.x[:Nr]; mu0 = sol.x[Nr]
        pr = b0["S"] @ c0
        n0_ = (1e5 / (2.0 * np.pi)) * pr**2
        Vt0 = b0["S"] @ (K0_m @ (b0["A"] @ (q_per_phot * n0_)))
        w_m = {}
        for m, bm, wg in [(1, b1, 0.95), (0, b0, 1.95), (2, b2, 1.93)]:
            w = complex(wg)
            M_psi = bm["A"] @ (pr[:, None] * bm["S"])
            H_st = np.diag(bm["E0"] - mu0) + bm["A"] @ (Vt0[:, None] * bm["S"])
            for _ in range(8):
                Km_m = build_K_th_matrix(bm, lambda k, ww=w: K_d(k, ww))
                W_th = (1e5 / (2.0 * np.pi)) * q_per_phot * (M_psi.T @ Km_m @ M_psi)
                B = np.block([[H_st + W_th, W_th], [-W_th, -(H_st + W_th)]])
                ev = eig(B, right=False)
                w_n = ev[np.argmin(np.abs(ev - w))]
                if abs(w_n - w) < 1e-14:
                    w = w_n; break
                w = w_n
            w_m[m] = w
            assert w.real < (1.0 if m == 1 else 2.0) and w.imag > 0.0
        r10 = w_m[1].imag / w_m[0].imag
        r12 = w_m[1].imag / w_m[2].imag
        print(f"  {mname:13s}: dw1/W={w_m[1].real-1:+.5f}, Im(w1)={w_m[1].imag*Omega:+.3e} s^-1 | "
              f"dw0/2W={(w_m[0].real-2)/2:+.5f}, dw2/2W={(w_m[2].real-2)/2:+.5f} | Im ratio 1:0:2 = {r12:.3f}:{r12/r10:.3f}:1")

    # 1D. Dimensionless retardation curve D_tilde in [1e-6, 1e2] + Gaussian variational comparison
    print("\n[1D] Dimensionless retardation curve (2D heat eq, g_th/D = 0.8 fixed, gamma_th = 0.2*D):")
    print("     Compares exact full-basis BdG vs analytic Gaussian Ehrenfest formula (Kohn mode m=1):")
    t_k, w_k = leggauss(120)
    k_q = 0.5 * 14.0 * (t_k + 1.0); wk_q = 0.5 * 14.0 * w_k
    for D_t in [1e-6, 1e-4, 1e-2, 0.1, 0.3, 0.5, 1.0, 3.0, 10.0, 100.0]:
        gam_t = 0.2 * D_t
        g_t = 0.8 * D_t  # keeps static lens strength g_th / D_tilde fixed!
        # Analytic Gaussian Ehrenfest formula: w1^2 = 1 - (g_t/2) int (k dk/2pi) k^2 e^{-k^2/2} [G(k,0) - G(k,w1)]
        w_g = 1.0 + 0j
        for _ in range(10):
            G0_k = 1.0 / (D_t * k_q**2 + gam_t)
            Gw_k = 1.0 / (D_t * k_q**2 + gam_t - 1j * w_g)
            val = np.dot(wk_q, (k_q / (2.0 * np.pi)) * (k_q**2) * np.exp(-0.5 * k_q**2) * (G0_k - Gw_k))
            w_g = np.sqrt(1.0 - 0.5 * g_t * val)
        # Exact full-basis Laguerre-Gauss BdG
        w_ex = solve_2d_model_bdg(1, D_t, gam_t, g_t, eta_KS_val=0.0, kappa_hb_2d=0.0, Nr=22)
        var_err = abs((w_g.real - 1.0) - (w_ex.real - 1.0)) / max(abs(w_ex.real - 1.0), 1e-12)
        print(f"  D={D_t:8.1e}: exact dw1={w_ex.real-1:+.6f}, Im(w1)={w_ex.imag:+.4e} | "
              f"Gauss dw1={w_g.real-1:+.6f}, Im(w1)={w_g.imag:+.4e} | shift_var_err={100*var_err:5.2f}%")
        assert w_ex.real < 1.0 and w_ex.imag > 0.0


def solve_2d_model_bdg(m, D_2d, gamma_th_2d, g_th_2d, eta_KS_val, kappa_hb_2d=0.0, Gamma_M_2d=2.0, Nr=24):
    """Exact Laguerre-Gauss spectral oBdG for the 2D heat-diffusion model."""
    b0 = build_lg_basis(0, Nr)
    bm = build_lg_basis(m, Nr)
    K_func = lambda k, w: g_th_2d / (-1j * w + D_2d * k**2 + gamma_th_2d)
    K0 = np.real(build_K_th_matrix(b0, lambda k: K_func(k, 0.0)))

    c = np.zeros(Nr); c[0] = 1.0
    def res_ss(x):
        cc = x[:Nr]; mu_ = x[Nr]
        pr = b0["S"] @ cc
        n0 = (pr**2) / (2.0 * np.pi)
        Vt = b0["S"] @ (K0 @ (b0["A"] @ n0))
        return np.concatenate([b0["E0"]*cc + b0["A"] @ (Vt*pr) - mu_*cc, [np.dot(cc, cc) - 1.0]])
    sol = root(res_ss, np.concatenate([c, [1.1]]), method="hybr", tol=1e-13)
    assert sol.success
    c0 = sol.x[:Nr]; mu0 = sol.x[Nr]
    pr = b0["S"] @ c0
    n0 = (pr**2) / (2.0 * np.pi)
    Vt0 = b0["S"] @ (K0 @ (b0["A"] @ n0))

    S, A, E0 = bm["S"], bm["A"], bm["E0"]
    def mul(g): return A @ (g[:, None] * S)
    Hm = np.diag(E0 - mu0) + mul(Vt0)
    M_psi = mul(pr)

    w = complex(0.95 if m == 1 else 1.9, -eta_KS_val)
    for _ in range(15):
        Km = build_K_th_matrix(bm, lambda k, ww=w: K_func(k, ww))
        W_th = (1.0 / (2.0 * np.pi)) * (M_psi.T @ Km @ M_psi)
        W_hb = -0.5j * (kappa_hb_2d / (Gamma_M_2d - 1j * w)) * mul(n0)
        L_uu = (1.0 - 1j * eta_KS_val) * (Hm + W_th) + W_hb
        L_uv = (1.0 - 1j * eta_KS_val) * W_th + W_hb
        L_vu = -(1.0 + 1j * eta_KS_val) * W_th + W_hb
        L_vv = -(1.0 + 1j * eta_KS_val) * (Hm + W_th) + W_hb
        B = np.block([[L_uu, L_uv], [L_vu, L_vv]])
        ev = eig(B, right=False)
        w_new = ev[np.argmin(np.abs(ev - w))]
        if abs(w_new - w) < 1e-13:
            return w_new
        w = w_new
    return w


# ==============================================================================
# SECTION 2: Open-Dissipative Mathematical Integrity & Convergence Checks
# ==============================================================================
def section2_open_dissipative_integrity():
    print("\n" + "=" * 80)
    print("SECTION 2: MICROSCOPIC OPEN-DISSIPATIVE INTEGRITY & CONVERGENCE CHECKS")
    print("=" * 80)

    # 2A. Finite-difference Jacobian verification (all terms ON: g0, kappa_solv, V_th, KS, SHB)
    p_fd = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=2e11, kappa_c=1e9,
                              c_dye_mM=1.5, wp_over_lho=2.5, g0_tilde=1e-4, eta_out=0.70)
    b0 = build_lg_basis(0, 24)
    st_fd = compute_steady_state(p_fd, b0)
    Nr = b0["Nr"]; S, A, E0 = b0["S"], b0["A"], b0["E0"]
    K0 = np.real(build_K_th_matrix(b0, lambda k: p_fd["K_dimless"](k, 0.0)))
    P_r = st_fd["P_r"]; Q_bg_r = st_fd["Q_bg_r"]; V_bg = st_fd["V_bg"]
    scale_psi = np.sqrt(p_fd["N_phot"] / (2.0 * np.pi))
    c_psi0 = scale_psi * st_fd["c_vec"]
    f0 = st_fd["f0"]

    def nl_rhs(c_psi, df_c):
        psi = S @ c_psi
        n = np.abs(psi)**2
        f = f0 + S @ df_c
        eta = 0.5 * (p_fd["G_up"]*p_fd["beta_up"]*f + p_fd["G_down"]*p_fd["beta_down"]*(1.0 - f))
        kloc = p_fd["G_up"]*f - p_fd["G_down"]*(1.0 - f)
        V_th = st_fd["V_th0"].copy()
        for _ in range(15):
            V_tot = V_th + p_fd["g0"]*n
            Hpsi = S @ (E0*c_psi) + V_tot*psi
            Ed = np.real(np.conj(psi)*Hpsi)
            Q_tot = (p_fd["E_p"]*p_fd["rho_M"]*P_r*(1-f) + p_fd["E_nr"]*p_fd["rho_M"]*p_fd["G_par"]*f
                     + p_fd["E_cav"]*(kloc*n - 2.0*eta*Ed) + p_fd["E_solv"]*p_fd["kappa_solv"]*n)
            V_th_n = V_bg + S @ (K0 @ (A @ (Q_tot - Q_bg_r)))
            if np.max(np.abs(V_th_n - V_th)) < 1e-15:
                V_th = V_th_n; break
            V_th = V_th_n
        V_tot = V_th + p_fd["g0"]*n
        Hc = E0*c_psi + A @ (V_tot*psi)
        Hpsi = S @ (E0*c_psi) + V_tot*psi
        Ed = np.real(np.conj(psi)*Hpsi)
        eta_H = A @ (eta * Hpsi)
        H_eta = E0*(A @ (eta*psi)) + A @ (V_tot*eta*psi)
        F_psi = (Hc - st_fd["mu"]*c_psi) + 0.5j*(A @ ((kloc - p_fd["kappa_c"])*psi)) - 0.5j*(eta_H + H_eta)
        F_f = P_r*(1-f) - p_fd["G_par"]*f - (kloc/p_fd["rho_M"])*n + (2.0/p_fd["rho_M"])*eta*Ed
        return F_psi, -np.conj(F_psi), 1j * (A @ F_f)

    L0 = build_obdg_matrix(p_fd, st_fd, b0, 0.0)
    z = np.zeros(Nr, dtype=np.complex128)
    max_fd_err = 0.0
    for j in [0, 1, 2]:
        ej = np.zeros(Nr, dtype=np.complex128); ej[j] = 1.0
        for eps, cp, cm, dp, dm, vec in [
            (1e-4, c_psi0 + 1e-4*ej, c_psi0 - 1e-4*ej, z, z, np.concatenate([ej, ej, z])),
            (1e-4, c_psi0 + 1j*1e-4*ej, c_psi0 - 1j*1e-4*ej, z, z, np.concatenate([1j*ej, -1j*ej, z])),
            (1e-8, c_psi0, c_psi0, 1e-8*ej, -1e-8*ej, np.concatenate([z, z, ej])),
        ]:
            p1, p2, p3 = nl_rhs(cp, dp)
            m1, m2, m3 = nl_rhs(cm, dm)
            fd = np.concatenate([(p1-m1)/(2*eps), (p2-m2)/(2*eps), (p3-m3)/(2*eps)])
            an = L0 @ vec
            for sl in [slice(0, Nr), slice(Nr, 2*Nr), slice(2*Nr, 3*Nr)]:
                rel = np.linalg.norm(fd[sl] - an[sl]) / max(np.linalg.norm(an[sl]), 1e-30)
                max_fd_err = max(max_fd_err, rel)
    print(f"\n[2A] Zero-projection Galerkin FD Jacobian max rel err (all terms ON): {max_fd_err:.3e}")
    assert max_fd_err < 1e-7

    # 2B. Steady-state dye balance & First-Law global energy conservation check
    dye_res = np.max(np.abs(
        st_fd["P_r"]*(1 - st_fd["f0"]) - p_fd["G_par"]*st_fd["f0"]
        - (st_fd["kappa_loc"]/p_fd["rho_M"])*st_fd["n0"] + (2.0/p_fd["rho_M"])*st_fd["eta0"]*st_fd["E_dens"]
    ))
    # First Law integrated over r (within quadrature domain):
    # int 2pi r dr Q_tot == int 2pi r dr (W_in - W_fl - W_out)
    # where W_in = (omega_p/Omega)*rho_M*P*(1-f), W_fl = Phi_F*(omega_fl/Omega)*rho_M*G_par*f,
    # W_out = eta_out*(omega0/Omega)*kappa_c*n0 (modulo tiny KS energy shift ~ beta*mu*E_cav/E_p)
    # Exact local identity: Q_tot + (omega0/Omega)*kappa_c*eta_out*n0 + Phi_F*(omega_fl/Omega)*rho_M*G_par*f
    #   - (omega_p/Omega)*rho_M*P*(1-f) = (omega0/Omega)*(kappa_loc*n0 - 2*eta0*E_dens - kappa_c*n0) = (omega0/Omega)*div(j0)!
    # Integrating 2pi r dr over space gives int div(j0) = 0 to machine precision!
    w2d = 2.0 * np.pi * b0["w_r"]
    W_in = (p_fd["omega_p"] / p_fd["Omega"]) * p_fd["rho_M"] * st_fd["P_r"] * (1.0 - st_fd["f0"])
    W_fl = p_fd["Phi_F"] * (p_fd["omega_fl"] / p_fd["Omega"]) * p_fd["rho_M"] * p_fd["G_par"] * st_fd["f0"]
    W_out = p_fd["eta_out"] * (p_fd["omega0"] / p_fd["Omega"]) * p_fd["kappa_c"] * st_fd["n0"]
    # Note: int 2pi r dr (W_in - W_fl - W_out - Q_tot) == 0!
    first_law_err = abs(np.dot(w2d, W_in - W_fl - W_out - st_fd["Q_tot"])) / np.dot(w2d, W_in)
    print(f"[2B] Pointwise dye steady-state residual : {dye_res:.3e}")
    print(f"     Exact First-Law global energy err  : {first_law_err:.3e}")
    assert dye_res < 1e-13 and first_law_err < 1e-11

    # 2C. Spectral convergence (Nr = 16, 20, 24, 30), Goldstone zero mode & particle-hole symmetry
    print("\n[2C] Spectral basis convergence, Goldstone zero mode & particle-hole symmetry (Benchmark I, Fused Silica):")
    p1 = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                            c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
    prev_w = None
    for Nr_t in [16, 20, 24, 30]:
        b0t = build_lg_basis(0, Nr_t); b1t = build_lg_basis(1, Nr_t); b2t = build_lg_basis(2, Nr_t)
        st_t = compute_steady_state(p1, b0t)
        w1, _ = solve_mode(p1, st_t, b1t, 0.88)
        w0, _ = solve_mode(p1, st_t, b0t, 1.82)
        w2, _ = solve_mode(p1, st_t, b2t, 1.79)
        L0z = build_obdg_matrix(p1, st_t, b0t, 0.0)
        gold = np.min(np.abs(eig(L0z, right=False)))
        w1_neg, _ = solve_mode(p1, st_t, b1t, -np.conj(w1))
        ph_err = abs(w1_neg + np.conj(w1))
        print(f"  Nr={Nr_t:2d}: w1={w1.real:.10f}{w1.imag:+.8e}i | w0={w0.real:.10f}{w0.imag:+.8e}i | "
              f"w2={w2.real:.10f}{w2.imag:+.8e}i | Gold={gold:.2e} | PH={ph_err:.2e}")
        assert gold < 1e-10 and ph_err < 1e-12
        if Nr_t == 30:
            conv_err = max(abs(w1 - prev_w[0]), abs(w0 - prev_w[1]), abs(w2 - prev_w[2]))
            print(f"  Max convergence diff (Nr=24 vs Nr=30): {conv_err:.3e}")
            assert conv_err < 2e-7
        prev_w = (w1, w0, w2)

    # 2D. Insensitivity to Kennard-Stepanov slope partition theta_KS in [0, 1]
    print("\n[2D] Thermodynamic universality check: sensitivity to theta_KS = beta_up / beta (Benchmark I):")
    b0 = build_lg_basis(0, 24); b1 = build_lg_basis(1, 24)
    w_thetas = []
    for th in [0.0, 0.2, 0.5, 1.0]:
        pt = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, theta_KS=th)
        stt = compute_steady_state(pt, b0)
        w1t, _ = solve_mode(pt, stt, b1, 0.88)
        w_thetas.append(w1t)
        print(f"  theta_KS={th:.1f}: w1/W = {w1t.real:.7f}, gamma1/W = {-w1t.imag:.7f}")
    rel_spread_w = (max(w.real for w in w_thetas) - min(w.real for w in w_thetas)) / w_thetas[0].real
    rel_spread_g = (max(-w.imag for w in w_thetas) - min(-w.imag for w in w_thetas)) / (-w_thetas[0].imag)
    print(f"  Total spread across theta_KS in [0,1]: dw1/w1 = {rel_spread_w:.2e}, dg1/g1 = {rel_spread_g:.2e}")
    assert rel_spread_w < 1e-4 and rel_spread_g < 1e-2


# ==============================================================================
# SECTION 3: Full Spectra, Damping Decomposition, Sweeps & Stability Boundaries
# ==============================================================================
def section3_spectra_sweeps_and_boundaries():
    print("\n" + "=" * 80)
    print("SECTION 3: COLLECTIVE-MODE SPECTRA, DAMPING DECOMPOSITION & PHASE BOUNDARIES")
    print("=" * 80)

    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)
    mirrors = ["bk7", "fused_silica", "sapphire", "sic", "diamond"]

    # 3A. Benchmark I (Localized pump wp = 2.5 l_ho = 18.8 um, N=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye=1.5 mM)
    print("\n[3A] Benchmark I (Localized pump wp=2.5 l_ho, N=1e5, Gamma_abs=1e11 s^-1, kappa_c=1e9 s^-1, eta_out=0.70):")
    print("     Bare mirrors (d_DBR = 0) AND realistic 2.0 um dielectric DBR (K_b = 1.3 W/mK):")
    bench1_results = {}
    for d_dbr in [0.0, 2e-6]:
        print(f"\n  --- d_DBR = {d_dbr*1e6:.1f} um ---")
        for mname in mirrors:
            p = make_cavity_params(mirror=mname, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                   c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, d_dbr=d_dbr)
            p_th = make_cavity_params(mirror=mname, N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                      c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, d_dbr=d_dbr)
            st = compute_steady_state(p, b0)
            st_th = compute_steady_state(p_th, b0)
            w1, ev1 = solve_mode(p, st, b1, 0.90)
            w0, ev0 = solve_mode(p, st, b0, 1.85)
            w2, ev2 = solve_mode(p, st, b2, 1.85)
            w1_th, _ = solve_mode(p_th, st_th, b1, 0.96)
            w0_th, _ = solve_mode(p_th, st_th, b0, 1.94)
            w2_th, _ = solve_mode(p_th, st_th, b2, 1.94)
            max_im = max(np.max(np.imag(ev0)), np.max(np.imag(ev1)), np.max(np.imag(ev2)))
            assert w1.imag < 0 and w0.imag < 0 and w2.imag < 0 and max_im < 1e-10
            dw1_tot = w1.real - 1.0
            dw1_cond = w1.real - w1_th.real
            g1, g0, g2 = -w1.imag, -w0.imag, -w2.imag
            R1_tot = abs(dw1_tot) / g1
            R1_cond = abs(dw1_cond) / g1
            Q1 = w1.real / (2.0 * g1)
            bench1_results[(d_dbr, mname)] = dict(
                w1=w1, w0=w0, w2=w2, w1_th=w1_th, w0_th=w0_th, w2_th=w2_th,
                dw1_tot=dw1_tot, dw1_cond=dw1_cond, g1=g1, g0=g0, g2=g2,
                R1_tot=R1_tot, R1_cond=R1_cond, Q1=Q1, Omega=p["Omega"]
            )
            print(f"  {mname:13s}: dw1_tot={dw1_tot:+.5f}, dw1_cond={dw1_cond:+.5f}, g1={g1:.5f}, R1_tot={R1_tot:5.2f}, R1_cond={R1_cond:5.2f}, Q1={Q1:5.1f} | "
                  f"dw0_cond/2={(w0.real-w0_th.real)/2:+.5f}, g0={g0:.5f} | dw2_cond/2={(w2.real-w2_th.real)/2:+.5f}, g2={g2:.5f}")

    # Substrate contrast Fused Silica vs Sapphire
    for d_dbr, lbl in [(0.0, "Bare"), (2e-6, "2um DBR")]:
        fs = bench1_results[(d_dbr, "fused_silica")]
        sa = bench1_results[(d_dbr, "sapphire")]
        diff_cond = abs(fs["dw1_cond"] - sa["dw1_cond"])
        diff_GHz = diff_cond * fs["Omega"] / (2.0 * np.pi * 1e9)
        contrast_R = diff_cond / fs["g1"]
        print(f"  Substrate contrast ({lbl:7s}, Silica vs Sapphire): |delta dw1_cond|/W = {diff_cond:.5f} ({diff_GHz:.3f} GHz), ratio = {fs['dw1_cond']/sa['dw1_cond']:.2f}x, contrast/g1 = {contrast_R:.2f}")

    # 3B. Benchmark II (Uniform pump wp = inf, strictly stable, ZERO pump-spot background lens)
    print("\n[3B] Benchmark II (Uniform pump wp=inf, strictly stable, N=5e4, Gamma_abs=4e11, kappa_c=5e8, c_dye=2 mM):")
    for mname in mirrors:
        p = make_cavity_params(mirror=mname, N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8,
                               c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=0.70)
        st = compute_steady_state(p, b0)
        w1, ev1 = solve_mode(p, st, b1, 0.98)
        w0, ev0 = solve_mode(p, st, b0, 1.98)
        w2, ev2 = solve_mode(p, st, b2, 1.98)
        max_im = max(np.max(np.imag(ev0)), np.max(np.imag(ev1)), np.max(np.imag(ev2)))
        assert w1.imag < 0 and w0.imag < 0 and w2.imag < 0 and max_im < 1e-10
        R1 = abs(w1.real - 1.0) / (-w1.imag)
        print(f"  {mname:13s}: dw1/W={w1.real-1:+.5f}, g1/W={-w1.imag:.5f}, R1={R1:5.2f} | "
              f"dw0/2W={(w0.real-2)/2:+.5f}, g0/W={-w0.imag:.5f} | dw2/2W={(w2.real-2)/2:+.5f}, g2/W={-w2.imag:.5f}")

    # 3C. Mode-by-mode damping decomposition (Benchmark I & Benchmark II, Fused Silica)
    print("\n[3C] Mode-by-mode damping decomposition gamma_m = gamma_KS + gamma_prof + gamma_HB + gamma_th:")
    for label, p_d in [
        ("Benchmark I (localized wp=2.5, N=1e5)",
         make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)),
        ("Benchmark II (uniform wp=inf, N=5e4)",
         make_cavity_params(mirror="fused_silica", N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8, c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=0.70)),
    ]:
        print(f"  {label}:")
        st = compute_steady_state(p_d, b0)
        for m, bm, wg in [(1, b1, 0.92), (0, b0, 1.88), (2, b2, 1.88)]:
            wf, _ = solve_mode(p_d, st, bm, wg)
            p_nodth = dict(p_d); p_nodth["K_dimless"] = lambda k, w: np.zeros_like(k, dtype=np.complex128)
            L_nodth = build_obdg_matrix(p_nodth, st, bm, wf)
            ev_nt = eig(L_nodth, right=False); w_nt = ev_nt[np.argmin(np.abs(ev_nt - wf))]
            ev_ph = eig(L_nodth[:2*Nr, :2*Nr], right=False); w_ph = ev_ph[np.argmin(np.abs(ev_ph - wf))]
            S, A, E0 = bm["S"], bm["A"], bm["E0"]
            V_tot0 = st["V_th0"] + p_d["g0"]*st["n0"]; eta0 = st["eta0"]
            mul = lambda g: A @ (g[:, None] * S)
            HS = S * E0[None, :] + V_tot0[:, None] * S
            Hm = np.diag(E0) + mul(V_tot0)
            Anti = A @ (eta0[:, None] * HS) + np.diag(E0) @ mul(eta0) + mul(V_tot0 * eta0)
            _, evecs = np.linalg.eigh(Hm)
            vm = evecs[:, 1 if m == 0 else 0]
            g_KS = 0.5 * (vm @ Anti @ vm) - st["mu"] * (vm @ mul(eta0) @ vm)
            g_prof = -0.5 * (vm @ mul(st["kappa_loc"] - p_d["kappa_c"] - 2.0*eta0*st["mu"]) @ vm)
            g_tot = -wf.imag; g_th = -(wf.imag - w_nt.imag); g_hb = -(w_nt.imag - w_ph.imag)
            print(f"    m={m}: g_tot={g_tot:.6e} | g_KS={g_KS:.6e}, g_prof={g_prof:+.6e}, g_HB={g_hb:+.3e}, g_th={g_th:+.3e}")
            assert abs((g_KS + g_prof + g_hb + g_th) - g_tot) / g_tot < 2e-3

    # 3D. First-Law radiative-cooling sign reversal (Benchmark II, Fused Silica, sweep eta_out)
    print("\n[3D] First-Law radiative-cooling sign reversal (Benchmark II, wp=inf, Fused Silica):")
    dw_eta = []
    for eta_out in [0.50, 0.70, 0.90, 0.96, 0.985, 1.00]:
        pe = make_cavity_params(mirror="fused_silica", N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8,
                                c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=eta_out)
        ste = compute_steady_state(pe, b0)
        w1e, _ = solve_mode(pe, ste, b1, 1.0)
        dE_cond = (pe["Phi_F"]*HBAR*pe["omega_fl"] - eta_out*HBAR*pe["omega0"]) / EV_J
        dw_eta.append(w1e.real - 1.0)
        print(f"  eta_out={eta_out:.3f} (dE_cond={dE_cond:+.4f} eV): dw1/W = {w1e.real - 1.0:+.6f}, g1/W = {-w1e.imag:.6f}")
        assert w1e.imag < 0
    assert dw_eta[0] < 0 and dw_eta[-1] > 0, "Sign reversal from downward to upward Kohn shift failed!"

    # 3E. Solvent comparison (Ethylene Glycol vs Methanol) in Benchmark I
    print("\n[3E] Solvent comparison (Ethylene Glycol vs Methanol, Benchmark I, N=1e5, wp=2.5 l_ho):")
    for solv in ["ethylene_glycol", "methanol"]:
        for mname in ["fused_silica", "sapphire", "diamond"]:
            ps = make_cavity_params(mirror=mname, solvent=solv, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                    c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
            ps0 = make_cavity_params(mirror=mname, solvent=solv, N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                     c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
            sts = compute_steady_state(ps, b0); sts0 = compute_steady_state(ps0, b0)
            w1s, _ = solve_mode(ps, sts, b1, 0.85)
            w1s0, _ = solve_mode(ps0, sts0, b1, 0.95)
            dw_c = w1s.real - w1s0.real
            print(f"  {solv:16s} + {mname:13s}: W/2pi={ps['Omega']/(2*np.pi*1e9):.2f} GHz, "
                  f"dw1_tot={w1s.real-1:+.5f}, dw1_cond={dw_c:+.5f}, g1={-w1s.imag:.5f}, R1_cond={abs(dw_c)/(-w1s.imag):5.2f}")
            assert w1s.imag < 0

    # 3F. Photon-number sweep (nonlinear broadening) & bare Kerr contact interaction separator
    print("\n[3F] Photon-number sweep (Benchmark I, Fused Silica vs Sapphire, N in [1e3, 3e5]):")
    for Nv in [1e3, 1e4, 3e4, 1e5, 3e5]:
        row = []
        for mname in ["fused_silica", "sapphire"]:
            pn = make_cavity_params(mirror=mname, N_phot=Nv, Gamma_abs=1e11, kappa_c=1e9,
                                    c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
            stn = compute_steady_state(pn, b0)
            w1n, _ = solve_mode(pn, stn, b1, 0.90)
            w1th = bench1_results[(0.0, mname)]["w1_th"].real
            dw_c = w1n.real - w1th
            row.append(f"{mname[:3]}: dw_c={dw_c:+.5f}, g1={-w1n.imag:.5f}, R_c={abs(dw_c)/(-w1n.imag):5.2f}")
            assert w1n.imag < 0
        print(f"  N={Nv:7.0e}: " + " | ".join(row))

    print("\n[3G] Bare contact Kerr separator (g0_tilde = 0 vs 5e-5, i.e. g0*N = 5.0, Benchmark I Fused Silica):")
    for g0v in [0.0, 5e-5]:
        pg = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, g0_tilde=g0v)
        stg = compute_steady_state(pg, b0)
        w1g, _ = solve_mode(pg, stg, b1, 0.88)
        w0g, _ = solve_mode(pg, stg, b0, 1.82)
        w2g, _ = solve_mode(pg, stg, b2, 1.75)
        print(f"  g0={g0v:.1e} (g0*N={g0v*1e5:3.1f}): w1={w1g.real:.5f} (-{1-w1g.real:.5f}), "
              f"w0={w0g.real:.5f}, w2={w2g.real:.5f} | g1={-w1g.imag:.5f}")

    # 3H. Thermalization ratio sweep (Gamma_abs / kappa_c in [10, 1000] at fixed kappa_c = 1e9)
    print("\n[3H] Dye thermalization ratio sweep (Gamma_abs/kappa_c in [10, 1000], Benchmark I Fused Silica, N=1e5):")
    for ratio in [10, 50, 100, 300, 1000]:
        G_abs = ratio * 1e9
        pt = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=G_abs, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
        pt0 = make_cavity_params(mirror="fused_silica", N_phot=1.0, Gamma_abs=G_abs, kappa_c=1e9,
                                 c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
        stt = compute_steady_state(pt, b0); stt0 = compute_steady_state(pt0, b0)
        w1t, _ = solve_mode(pt, stt, b1, 0.88)
        w1t0, _ = solve_mode(pt0, stt0, b1, 0.95)
        dw_c = w1t.real - w1t0.real
        g1t = -w1t.imag
        print(f"  Gamma_abs/kappa_c={ratio:4d}: eta_KS={0.5*pt['G_down']*pt['beta_t']:.4e}, "
              f"dw1_cond={dw_c:+.5f}, g1={g1t:.5f}, R1_cond={abs(dw_c)/g1t:5.2f}, Q1={w1t.real/(2*g1t):5.1f}")
        assert w1t.imag < 0

    # 3I. Exact Dynamical Stability Boundaries: Boundary I (SHB) & Boundary II (Thermo-Optic Hopf)
    print("\n[3I] Dynamical Stability Boundary I — Spatial-Hole-Burning threshold N_SHB(wp) (Gamma_abs=1e11, kappa_c=1e9, c_dye=1.5 mM):")
    for wp in [4.5, 6.0, 10.0, np.inf]:
        def max_im_N(Nv):
            p_s = make_cavity_params(mirror="fused_silica", N_phot=Nv, Gamma_abs=1e11, kappa_c=1e9,
                                     c_dye_mM=1.5, wp_over_lho=wp, eta_out=0.70)
            st_s = compute_steady_state(p_s, b0)
            mx = -1.0
            for bm in [b0, b1, b2]:
                evs = eig(build_obdg_matrix(p_s, st_s, bm, 1.0), right=False)
                evs = evs[np.abs(evs) > 1e-4]
                mx = max(mx, np.max(np.imag(evs)))
            return mx
        N_shb = brentq(max_im_N, 1e3, 2.5e5, xtol=10.0)
        print(f"  wp = {wp:4.1f} l_ho: N_SHB = {N_shb:9.1f} photons")

    print("\n[3J] Dynamical Stability Boundary II — Thermo-Optic Hopf threshold g_th_crit(D_tilde, eta_KS=0.015, kappa_hb=0.02):")
    hopf_table = {}
    for D_t in [0.1, 0.3, 0.5, 1.0, 2.0, 5.0]:
        gam_t = 0.2 * D_t
        f_hopf = lambda g: solve_2d_model_bdg(1, D_t, gam_t, g, eta_KS_val=0.015, kappa_hb_2d=0.02, Nr=22).imag
        g_hi = 0.5
        while f_hopf(g_hi) < 0 and g_hi < 50.0:
            g_hi *= 2.0
        g_crit = brentq(f_hopf, 0.01, g_hi, xtol=1e-6)
        w_crit = solve_2d_model_bdg(1, D_t, gam_t, g_crit, eta_KS_val=0.015, kappa_hb_2d=0.02, Nr=22)
        hopf_table[D_t] = (g_crit, w_crit.real)
        print(f"  D_tilde={D_t:4.1f}, gamma_th={gam_t:4.2f}: g_th_crit = {g_crit:8.4f}, w1_crit/Omega = {w_crit.real:.6f}, Im(w1) = {w_crit.imag:+.2e}")
        assert abs(w_crit.imag) < 1e-7

    return bench1_results, hopf_table


# ==============================================================================
# SECTION 4: Linear Response, Independent 2D FFT PDE, Pulsed Buildup & Resolvability
# ==============================================================================
def compute_susceptibility(p, st, bm, omega_arr):
    m, Nr, r, A = bm["m"], bm["Nr"], bm["r"], bm["A"]
    O_r = r if m == 1 else 0.5 * r**2
    scale_psi = np.sqrt(p["N_phot"] / (2.0 * np.pi))
    psi0 = scale_psi * st["psi_rad"]; psi0_c = np.conj(psi0)
    eta0 = st["eta0"]; n0 = st["n0"]
    rhs = np.concatenate([
        A @ ((1.0 - 1j*eta0)*psi0*O_r),
        -A @ ((1.0 + 1j*eta0)*psi0_c*O_r),
        (2j / p["rho_M"]) * (A @ (eta0*n0*O_r)),
    ])
    bra_u = (A @ (O_r * psi0_c)) / p["N_phot"]
    bra_v = (A @ (O_r * psi0)) / p["N_phot"]
    chi = np.zeros(len(omega_arr), dtype=np.complex128)
    I3 = np.eye(3 * Nr, dtype=np.complex128)
    for i, w in enumerate(omega_arr):
        L = build_obdg_matrix(p, st, bm, w)
        x = solve(w * I3 - L, rhs)
        chi[i] = -(np.dot(bra_u, x[:Nr]) + np.dot(bra_v, x[Nr:2*Nr]))
    return chi


def run_2d_fft_pde_intermediate(mode_type, g_th_2d, D_2d=0.5, gamma_th_2d=0.1,
                                eta_KS_val=0.015, kappa_hb_2d=0.02, Gamma_M_2d=2.0,
                                N_grid=56, L_box=14.0, dt=0.005, T_max=45.0):
    """Independent 2D Cartesian FFT nonlinear PDE ringdown in intermediate-retardation regime."""
    dx = L_box / N_grid
    x = (np.arange(N_grid) - N_grid // 2) * dx
    X, Y = np.meshgrid(x, x, indexing="ij")
    R2 = X**2 + Y**2
    kx = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=dx)
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    K2 = KX**2 + KY**2
    T_kin_k = 0.5 * K2
    V_trap = 0.5 * R2
    G_k_static = 1.0 / (D_2d * K2 + gamma_th_2d)

    # Exact ground state on 2D FFT grid via Lanczos (eigsh)
    psi0 = np.exp(-0.5 * R2) / np.sqrt(np.pi)
    psi0 /= np.sqrt(np.sum(psi0**2) * dx**2)
    N2 = N_grid * N_grid
    for _ in range(25):
        n0 = psi0**2
        V_th0 = np.real(np.fft.ifft2(G_k_static * np.fft.fft2(g_th_2d * n0)))
        V_cur = V_trap + V_th0
        Hop = LinearOperator((N2, N2), matvec=lambda v, vc=V_cur: (
            np.real(np.fft.ifft2(T_kin_k * np.fft.fft2(v.reshape(N_grid, N_grid)))) + vc * v.reshape(N_grid, N_grid)
        ).ravel(), dtype=np.float64)
        _, evecs = eigsh(Hop, k=1, which="SA", v0=psi0.ravel(), tol=1e-13)
        pn = evecs[:, 0].reshape(N_grid, N_grid)
        if pn[N_grid // 2, N_grid // 2] < 0:
            pn = -pn
        pn /= np.sqrt(np.sum(pn**2) * dx**2)
        if np.max(np.abs(pn - psi0)) < 1e-13:
            psi0 = pn; break
        psi0 = 0.7 * pn + 0.3 * psi0
        psi0 /= np.sqrt(np.sum(psi0**2) * dx**2)

    n0 = psi0**2
    V_th0 = np.real(np.fft.ifft2(G_k_static * np.fft.fft2(g_th_2d * n0)))
    Hpsi0 = np.real(np.fft.ifft2(T_kin_k * np.fft.fft2(psi0))) + (V_trap + V_th0) * psi0
    mu0 = np.sum(psi0 * Hpsi0) * dx**2
    assert np.sqrt(np.sum((Hpsi0 - mu0 * psi0)**2) * dx**2) < 1e-10

    eta = eta_KS_val if mode_type == "open" else 0.0
    khb = kappa_hb_2d if mode_type == "open" else 0.0
    psi = psi0 * np.exp(1j * 0.015 * X)
    V_th = V_th0.copy()
    dM = np.zeros_like(V_th0)

    exp_psi_h = np.exp((-1j - eta) * 0.5 * dt * T_kin_k)
    exp_V_h = np.exp(-(D_2d * K2 + gamma_th_2d) * 0.5 * dt)
    exp_M_h = np.exp(-0.5 * dt * Gamma_M_2d)
    exp_M_f = np.exp(-dt * Gamma_M_2d)

    n_steps = int(round(T_max / dt))
    sample_every = int(round(0.1 / dt))
    t_l, x_l = [], []
    for step in range(n_steps + 1):
        if step % sample_every == 0:
            t_l.append(step * dt)
            dens = np.abs(psi)**2
            x_l.append(np.sum(X * dens) / np.sum(dens))
        if step == n_steps:
            break
        psi = np.fft.ifft2(exp_psi_h * np.fft.fft2(psi))
        V_th = np.real(np.fft.ifft2(exp_V_h * np.fft.fft2(V_th)))
        n_c = np.abs(psi)**2
        V_mid = V_th + 0.5 * dt * g_th_2d * n_c
        dM_mid = dM * exp_M_h - (n_c - n0) * (1.0 - exp_M_h) / Gamma_M_2d
        psi_mid = psi * np.exp(0.5 * dt * ((-1j - eta)*(V_trap + V_th - mu0) + 0.5*khb*dM))
        n_mid = np.abs(psi_mid)**2
        psi = psi * np.exp(dt * ((-1j - eta)*(V_trap + V_mid - mu0) + 0.5*khb*dM_mid))
        V_th = V_th + dt * g_th_2d * n_mid
        dM = dM * exp_M_f - (n_mid - n0) * (1.0 - exp_M_f) / Gamma_M_2d
        psi = np.fft.ifft2(exp_psi_h * np.fft.fft2(psi))
        V_th = np.real(np.fft.ifft2(exp_V_h * np.fft.fft2(V_th)))

    t_arr = np.array(t_l); x_arr = np.array(x_l)
    mask = t_arr >= 3.0
    model = lambda t, A, g, w, phi, c0: A * np.exp(-g * t) * np.sin(w * t + phi) + c0
    popt, _ = curve_fit(model, t_arr[mask], x_arr[mask],
                        p0=[0.015, 0.01 if mode_type == "open" else -0.01, 0.98, 0.0, 0.0], maxfev=20000)
    return abs(popt[2]), popt[1]


def run_2d_fft_pde_ghz(p, st, b0, m_kick, w_bdg, N_grid=52, L_box=14.0, dt=0.01, T_max=80.0):
    """Independent 2D Cartesian FFT nonlinear coupled PDE ringdown for the physical GHz cavity."""
    dx = L_box / N_grid
    x = (np.arange(N_grid) - N_grid // 2) * dx
    X, Y = np.meshgrid(x, x, indexing="ij")
    R = np.sqrt(X**2 + Y**2); R2 = X**2 + Y**2
    kx = 2.0 * np.pi * np.fft.fftfreq(N_grid, d=dx)
    KX, KY = np.meshgrid(kx, kx, indexing="ij")
    T_kin_k = 0.5 * (KX**2 + KY**2)
    V_trap = 0.5 * R2

    r_q = b0["r"]
    r_ext = np.concatenate([[0.0], r_q])
    V_th0_2d = CubicSpline(r_ext, np.concatenate([[st["V_th0"][0]], st["V_th0"]]), extrapolate=True)(R)
    f0_2d = np.clip(CubicSpline(r_ext, np.concatenate([[st["f0"][0]], st["f0"]]), extrapolate=True)(R), 0.0, 1.0)
    pr_re = CubicSpline(r_ext, np.concatenate([[np.real(st["psi_rad"][0])], np.real(st["psi_rad"])]), extrapolate=True)(R)
    pr_im = CubicSpline(r_ext, np.concatenate([[np.imag(st["psi_rad"][0])], np.imag(st["psi_rad"])]), extrapolate=True)(R)
    psi0_2d = np.sqrt(p["N_phot"] / (2.0 * np.pi)) * (pr_re + 1j * pr_im)
    psi0_2d[R > 11.0] = 0.0
    P_2d = st["P0"] * np.exp(-R2 / (p["wp"]**2))
    mu0 = st["mu"]
    c_th_dyn = p["alpha_th"] / (p["Lz"] * p["cs"] * p["l_ho"]**2)

    def eval_Q(psi, f, V_tot):
        n = np.abs(psi)**2
        eta = 0.5 * (p["G_up"]*p["beta_up"]*f + p["G_down"]*p["beta_down"]*(1.0 - f))
        kloc = p["G_up"]*f - p["G_down"]*(1.0 - f)
        Hpsi = np.fft.ifft2(T_kin_k * np.fft.fft2(psi)) + V_tot * psi
        Ed = np.real(np.conj(psi) * Hpsi)
        return (p["E_p"]*p["rho_M"]*P_2d*(1-f) + p["E_nr"]*p["rho_M"]*p["G_par"]*f
                + p["E_cav"]*(kloc*n - 2.0*eta*Ed) + p["E_solv"]*p["kappa_solv"]*n)

    Q0_2d = eval_Q(psi0_2d, f0_2d, V_trap + V_th0_2d)
    eta_mean = float(np.mean(st["eta0"]))
    exp_kin_h = np.exp((-1j - eta_mean) * 0.5 * dt * T_kin_k)

    if m_kick == 1:
        psi = psi0_2d * np.exp(1j * 0.015 * X)
    elif m_kick == 0:
        psi = psi0_2d * np.exp(1j * 0.008 * R2)
    else:
        psi = psi0_2d * np.exp(1j * 0.008 * (X**2 - Y**2))
    f = f0_2d.copy()
    dV = np.zeros_like(V_th0_2d)

    def local_derivs(psi_c, f_c, dV_c):
        V_tot = V_trap + V_th0_2d + dV_c
        n = np.abs(psi_c)**2
        eta = 0.5 * (p["G_up"]*p["beta_up"]*f_c + p["G_down"]*p["beta_down"]*(1.0 - f_c))
        d_eta = eta - eta_mean
        kloc = p["G_up"]*f_c - p["G_down"]*(1.0 - f_c)
        Tpsi = np.fft.ifft2(T_kin_k * np.fft.fft2(psi_c))
        Hpsi = Tpsi + V_tot * psi_c
        Ed = np.real(np.conj(psi_c) * Hpsi)
        T_deta = np.fft.ifft2(T_kin_k * np.fft.fft2(d_eta * psi_c))
        dpsi = (-1j - eta)*V_tot*psi_c + 1j*mu0*psi_c + 0.5*(kloc - p["kappa_c"])*psi_c - 0.5*(d_eta*Tpsi + T_deta)
        df = P_2d*(1.0 - f_c) - p["G_par"]*f_c - (kloc/p["rho_M"])*n + (2.0/p["rho_M"])*eta*Ed
        Q_c = (p["E_p"]*p["rho_M"]*P_2d*(1-f_c) + p["E_nr"]*p["rho_M"]*p["G_par"]*f_c
               + p["E_cav"]*(kloc*n - 2.0*eta*Ed) + p["E_solv"]*p["kappa_solv"]*n)
        return dpsi, df, c_th_dyn * (Q_c - Q0_2d)

    n_steps = int(round(T_max / dt))
    sample_every = 10
    t_l, o_l = [], []
    for step in range(n_steps + 1):
        if step % sample_every == 0:
            t_l.append(step * dt)
            dens = np.abs(psi)**2
            norm = np.sum(dens)
            if m_kick == 1:
                o_l.append(np.sum(X * dens) / norm)
            elif m_kick == 0:
                o_l.append(np.sum(R2 * dens) / norm)
            else:
                o_l.append(np.sum((X**2 - Y**2) * dens) / norm)
        if step == n_steps:
            break
        psi = np.fft.ifft2(exp_kin_h * np.fft.fft2(psi))
        k1p, k1f, k1v = local_derivs(psi, f, dV)
        k2p, k2f, k2v = local_derivs(psi + 0.5*dt*k1p, f + 0.5*dt*k1f, dV + 0.5*dt*k1v)
        psi = psi + dt * k2p
        f = f + dt * k2f
        dV = dV + dt * k2v
        psi = np.fft.ifft2(exp_kin_h * np.fft.fft2(psi))

    t_arr = np.array(t_l); o_arr = np.array(o_l)
    sig = o_arr - (o_arr[-1] if m_kick == 0 else 0.0)
    mask = t_arr >= 5.0
    model = lambda t, A, g, w, phi, c0: A * np.exp(-g * t) * np.sin(w * t + phi) + c0
    popt, _ = curve_fit(model, t_arr[mask], sig[mask],
                        p0=[np.max(np.abs(sig[mask])), -w_bdg.imag, w_bdg.real, 0.0, 0.0], maxfev=20000)
    return abs(popt[2]), popt[1]


def compute_pulsed_buildup(Km, Dm, Ks, Ds, Lz, l_ho, tau_p_arr, d_dbr=0.0):
    """Exact Talbot inverse-Laplace buildup ratio Delta_w1(tau_p) / Delta_w1(inf)."""
    t1, w1 = leggauss(60); k1 = 0.5 * (2.0 / l_ho) * (t1 + 1.0); wk1 = 0.5 * (2.0 / l_ho) * w1
    t2, w2 = leggauss(60); k2 = (2.0 / l_ho) + 0.5 * (10.0 / l_ho) * (t2 + 1.0); wk2 = 0.5 * (10.0 / l_ho) * w2
    k = np.concatenate([k1, k2]); wk = np.concatenate([wk1, wk2])
    wt_k = wk * (k**3) * np.exp(-0.5 * (k * l_ho)**2)

    I_inf = np.dot(wt_k, np.real(G_th_3d_phys(k, 0.0, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)))
    M = 32
    j = np.arange(1, M); th = j * np.pi / M; cot_th = 1.0 / np.tan(th)
    ds_factors = 1.0 + 1j * (th / (np.sin(th)**2) - cot_th)
    out = []
    for tau_p in tau_p_arr:
        r_t = 0.4 * M / tau_p
        F0 = np.dot(wt_k, np.real(G_th_3d_phys(k, 1j * r_t, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr))) / r_t
        val = 0.5 * np.exp(r_t * tau_p) * F0
        for th_j, c_j, dsf in zip(th, cot_th, ds_factors):
            s_j = r_t * th_j * (c_j + 1j)
            F_sj = np.dot(wt_k, G_th_3d_phys(k, 1j * s_j, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)) / s_j
            val += np.real(np.exp(s_j * tau_p) * F_sj * dsf)
        out.append((r_t / M) * val / I_inf)
    return np.array(out)


def section4_response_pde_buildup_and_resolvability(bench1_results, hopf_table):
    print("\n" + "=" * 80)
    print("SECTION 4: LINEAR RESPONSE, INDEPENDENT 2D FFT PDE, PULSED BUILDUP & RESOLVABILITY")
    print("=" * 80)

    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)

    # 4A. Exact driven linear-response susceptibility chi_m(omega) vs complex oBdG poles
    print("\n[4A] Driven linear-response susceptibility Im chi_m(omega) vs exact oBdG poles (Benchmark I, Fused Silica):")
    p_fs = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                              c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
    st_fs = compute_steady_state(p_fs, b0)
    for m, bm, wg in [(1, b1, 0.88), (0, b0, 1.82), (2, b2, 1.79)]:
        wm, _ = solve_mode(p_fs, st_fs, bm, wg)
        wr, gam = wm.real, -wm.imag
        w_scan = np.linspace(wr - 4.0*gam, wr + 4.0*gam, 161)
        im_chi = np.imag(compute_susceptibility(p_fs, st_fs, bm, w_scan))
        ip = np.argmax(im_chi)
        w_pk = w_scan[ip]; hm = 0.5 * im_chi[ip]
        iL = np.where(im_chi[:ip] <= hm)[0][-1]
        wL = w_scan[iL] + (hm - im_chi[iL]) / (im_chi[iL+1] - im_chi[iL]) * (w_scan[iL+1] - w_scan[iL])
        iR = ip + np.where(im_chi[ip:] <= hm)[0][0]
        wR = w_scan[iR-1] + (hm - im_chi[iR-1]) / (im_chi[iR] - im_chi[iR-1]) * (w_scan[iR] - w_scan[iR-1])
        hwhm = 0.5 * (wR - wL)
        rw = abs(w_pk - wr) / wr; rg = abs(hwhm - gam) / gam
        print(f"  m={m}: oBdG = {wr:.6f} - {gam:.6f}i | Im chi peak = {w_pk:.6f}, HWHM = {hwhm:.6f} (rel err w={rw:.2e}, g={rg:.2e})")
        assert rw < 1e-4 and rg < 2e-4

    # 4B. Independent 2D Cartesian FFT nonlinear PDE ringdown (Intermediate retardation: conservative, stable open, above-Hopf!)
    print("\n[4B] Independent 2D Cartesian FFT nonlinear PDE vs spectral oBdG (Intermediate retardation D=0.5, gamma_th=0.1):")
    for label, mtype, g_val, eta_v, khb_v in [
        ("Conservative (anti-damping)", "cons", 0.40, 0.0,   0.0),
        ("Open below Hopf (stable)   ", "open", 0.40, 0.015, 0.02),
        ("Open ABOVE Hopf (unstable) ", "open", 0.85, 0.015, 0.02),
    ]:
        w_bdg = solve_2d_model_bdg(1, 0.5, 0.1, g_val, eta_KS_val=eta_v, kappa_hb_2d=khb_v, Nr=24)
        w_pde, g_pde = run_2d_fft_pde_intermediate(mtype, g_val, D_2d=0.5, gamma_th_2d=0.1,
                                                   eta_KS_val=eta_v, kappa_hb_2d=khb_v)
        ew = abs(w_pde - w_bdg.real); eg = abs(g_pde - (-w_bdg.imag))
        print(f"  {label} (g_th={g_val:.2f}): oBdG w={w_bdg.real:.6f}, g={-w_bdg.imag:+.6f} | "
              f"2D FFT PDE w={w_pde:.6f}, g={g_pde:+.6f} (|dw|={ew:.2e}, |dg|={eg:.2e})")
        assert ew < 1e-3 and eg < 3e-4
        if "below" in label:
            assert g_pde > 0
        else:
            assert g_pde < 0

    # 4C. Independent 2D Cartesian FFT nonlinear PDE ringdown (Physical GHz cavity: Fused Silica & Sapphire, m=1,0,2)
    print("\n[4C] Independent 2D Cartesian FFT nonlinear PDE vs spectral oBdG (Physical GHz cavity, Benchmark I):")
    for mname in ["fused_silica", "sapphire"]:
        pm = make_cavity_params(mirror=mname, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)
        stm = compute_steady_state(pm, b0)
        for m_k, bm, wg in [(1, b1, 0.90), (0, b0, 1.85), (2, b2, 1.85)]:
            wb, _ = solve_mode(pm, stm, bm, wg)
            wpde, gpde = run_2d_fft_pde_ghz(pm, stm, b0, m_k, wb)
            ew = abs(wpde - wb.real); rg = abs(gpde - (-wb.imag)) / (-wb.imag)
            print(f"  {mname:13s} m={m_k}: oBdG w={wb.real:.6f}, g={-wb.imag:.6f} | "
                  f"2D FFT PDE w={wpde:.6f}, g={gpde:.6f} (|dw|={ew:.2e}, rel_dg={rg:.2e})")
            assert ew < 2e-4 and rg < 3e-3

    # 4D. Talbot inverse-Laplace pulsed thermal lens buildup
    print("\n[4D] Exact Talbot inverse-Laplace pulsed thermal buildup Delta_w1(tau_p) / Delta_w1(inf):")
    # Self-test on exact Laplace pair F(s) = 1/(s*(s+2.3)) -> (1 - e^{-2.3 t})/2.3 at t = 0.7
    M = 32; j = np.arange(1, M); th = j * np.pi / M; cot_th = 1.0 / np.tan(th)
    r_t = 0.4 * M / 0.7
    val = 0.5 * np.exp(r_t * 0.7) / (r_t * (r_t + 2.3))
    for th_j, c_j in zip(th, cot_th):
        s_j = r_t * th_j * (c_j + 1j)
        val += np.real(np.exp(s_j * 0.7) / (s_j * (s_j + 2.3)) * (1.0 + 1j*(th_j/np.sin(th_j)**2 - c_j)))
    talbot_err = abs((r_t / M) * val - (1.0 - np.exp(-2.3 * 0.7)) / 2.3)
    assert talbot_err < 1e-11
    print(f"  Talbot analytic self-test error: {talbot_err:.2e}")

    tau_arr = np.array([0.5e-6, 2e-6, 10e-6, 50e-6, 200e-6, 1e-3, 10e-3])
    print("  tau_p [us]   : " + " ".join(f"{t*1e6:7.1f}" for t in tau_arr))
    for mname, (Km, Dm) in [("Fused silica", (1.38, 8.3e-7)), ("Sapphire", (35.0, 1.1e-5)),
                            ("SiC", (370.0, 1.6e-4)), ("Diamond", (2000.0, 1.1e-3))]:
        bu = compute_pulsed_buildup(Km, Dm, p_fs["Ks"], p_fs["Ds"], p_fs["Lz"], p_fs["l_ho"], tau_arr)
        print(f"  {mname:13s}: " + " ".join(f"{v:7.4f}" for v in bu))
        assert bu[0] < bu[2] < bu[-1] <= 1.0 + 1e-6

    # 4E. Quantitative Experimental Resolvability & Cramér-Rao Precision Across Trap Curvature R_c
    print("\n[4E] Experimental Resolvability & Cramér-Rao Precision (Benchmark I, N=1e5, A=0.10 fractional kick):")
    print("     Cramér-Rao ringdown bound: delta_omega_CR = sqrt(2) * gamma_1 / (A * sqrt(N_det))")
    A_kick = 0.10
    for Rc_v in [0.25, 1.0, 4.0]:
        p_rc_fs = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                     c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, Rc=Rc_v)
        p_rc_fs0 = make_cavity_params(mirror="fused_silica", N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                      c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, Rc=Rc_v)
        p_rc_sa = make_cavity_params(mirror="sapphire", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                     c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, Rc=Rc_v)
        p_rc_sa0 = make_cavity_params(mirror="sapphire", N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                      c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70, Rc=Rc_v)
        st_fs_r = compute_steady_state(p_rc_fs, b0); st_fs0_r = compute_steady_state(p_rc_fs0, b0)
        st_sa_r = compute_steady_state(p_rc_sa, b0); st_sa0_r = compute_steady_state(p_rc_sa0, b0)
        w1_fs, _ = solve_mode(p_rc_fs, st_fs_r, b1, 0.88); w1_fs0, _ = solve_mode(p_rc_fs0, st_fs0_r, b1, 0.95)
        w1_sa, _ = solve_mode(p_rc_sa, st_sa_r, b1, 0.96); w1_sa0, _ = solve_mode(p_rc_sa0, st_sa0_r, b1, 0.98)
        W_GHz = p_rc_fs["Omega"] / (2.0 * np.pi * 1e9)
        dw_fs = w1_fs.real - w1_fs0.real
        dw_sa = w1_sa.real - w1_sa0.real
        g1_fs = -w1_fs.imag
        R1_fs = abs(dw_fs) / g1_fs
        R_diff = abs(dw_fs - dw_sa) / g1_fs
        T_osc_ps = 1e12 / (w1_fs.real * W_GHz * 1e9)
        tau_damp_ns = 1e9 / (g1_fs * p_rc_fs["Omega"])
        # Cramér-Rao bound at N_det = 1e6 detected photons (10^2 shots x 10^4 photons/shot)
        dw_CR_GHz = (np.sqrt(2.0) * g1_fs * W_GHz) / (A_kick * np.sqrt(1e6))
        snr_diff = abs(dw_fs - dw_sa) * W_GHz / dw_CR_GHz
        dlam_pm = (585e-9**2 / C_LIGHT) * (abs(dw_fs) * W_GHz * 1e9) * 1e12
        print(f"  Rc={Rc_v:4.2f} m (W/2pi={W_GHz:5.2f} GHz, l_ho={p_rc_fs['l_ho']*1e6:5.2f} um): "
              f"dw_fs={dw_fs:+.5f} ({abs(dw_fs)*W_GHz:.3f} GHz, {dlam_pm:.2f} pm), dw_sa={dw_sa:+.5f}, "
              f"g1={g1_fs:.5f} (tau_d={tau_damp_ns:.2f} ns, T_osc={T_osc_ps:.1f} ps), "
              f"R1={R1_fs:5.2f}, R_diff={R_diff:5.2f}, CR(1e6)={dw_CR_GHz*1e3:.2f} MHz (SNR_diff={snr_diff:.0f})")
        assert R1_fs > 5.0 and R_diff > 4.0 and snr_diff > 300.0


def main():
    t_start = time.time()
    section1_conservative_and_3d_kernel()
    section2_open_dissipative_integrity()
    bench1_results, hopf_table = section3_spectra_sweeps_and_boundaries()
    section4_response_pde_buildup_and_resolvability(bench1_results, hopf_table)
    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL PC-000399 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
