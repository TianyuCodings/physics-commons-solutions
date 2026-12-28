#!/usr/bin/env python3
"""
Verification suite for Physics Commons PC-000399:
"Thermo-optic shift of collective modes in a dye-cavity photon condensate"

Self-contained numerical verification (stdlib + numpy + scipy only; no network calls):
  Section 1: Conservative 2D GPE symmetries (Kohn's theorem w1 = Omega, 2D SO(2,1)
             breathing w0 = 2*Omega, quadrupole dispersion, Goldstone mode), 3D layered
             mirror-DBR-solvent-DBR-mirror thermal Green's functions (bulk G_th_bulk
             and mirror-interface G_th_surf), spectral passivity, solvent thermal floor
             Lz/(12 Ks), conservative thermo-optic anti-damping pathology (Im w_m > 0,
             4:2:1 high-frequency ratio at kappa_c = 2e9 s^-1), and dimensionless
             retardation curve D_tilde in [1e-6, 1e2].
  Section 2: Microscopic open-dissipative dye-cavity + 3D heat-diffusion solver
             (Laguerre-Gauss Galerkin steady state + 3*Nr x 3*Nr nonlinear oBdG
             eigenproblem), verified via finite-difference Jacobian (< 1e-7 for both
             bulk and mirror-interface parasitic heating), U(1) Goldstone zero mode,
             particle-hole symmetry, pointwise dye balance, First-Law global energy
             conservation, spectral convergence (Nr = 16..30), and theta_KS sensitivity.
  Section 3: Collective-mode spectra across mirrors (bare & 2.0 um DBR) and full
             outcoupling-efficiency range eta_out in {1.00, 0.95, 0.90, 0.70} (plus
             bulk vs mirror-interface parasitic heating comparison), Benchmark II
             uniform-pump spectrum, damping decomposition, First-Law radiative-cooling
             sign reversal (with exact P0/(P0+G_par) & inward-current accounting),
             solvent / photon-number / bare-Kerr / thermalization sweeps, and both
             dynamical stability boundaries (SHB N_SHB(wp) and Hopf g_th_crit(D_tilde)).
  Section 4: Driven linear-response susceptibility chi_m(omega), independent 2D Cartesian
             FFT nonlinear PDE ringdown (4B: fully independent 2D ground state + 2D heat
             diffusion at D=0.5; 4C: Cartesian nonlinear photon-dye ringdown on spline-
             interpolated LG static background in adiabatic GHz limit), linearized
             Gaussian-source Talbot 3D pulsed buildup (condensate width l_ho AND pump
             spot 2.5 l_ho, bare & 2 um DBR, plus high-duty-cycle 0.5 us pulse trains),
             and Cramér-Rao resolvability across Rc in {0.25, 1.0, 4.0} m and
             eta_out in {1.00, 0.90, 0.70}.
  Section 5: Coupled 3-manifold singlet-triplet (S0, S1, T1) + photobleaching kinetics
             using published Rhodamine 6G photophysical parameters (Widengren et al. 1995;
             Dempster et al. 1973; Pappalardo et al. 1970; Pavlopoulos & Hammond 1974;
             Eggeling et al. 1998, 2005): physical triplet gain-killing threshold
             chi_T_max = (Gamma_up - kappa_c)/(Gamma_TT + kappa_c) enforcing f_S0 > 0,
             full spatial 3-manifold steady-state & full 3*Nr x 3*Nr frozen-T oBdG
             spectra (with First-Law check & smooth-Hankel trap-inversion diagnostic),
             and constant-pump single-pulse survival & bleaching over 0.5 -> 200 us
             across air-saturated EG, viscosity-scaled EG + 3 mM COT, target flow/quench
             EG, low-viscosity MeOH + 10 mM COT, and partially/fully deoxygenated EG.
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

# SI physical constants
HBAR = 1.054571817e-34
C_LIGHT = 2.99792458e8
KB = 1.380649e-23
NA = 6.02214076e23
EV_J = 1.602176634e-19


# ==============================================================================
# Core Spectral Basis & 3D Layered Thermal Green's Functions (Bulk & Interface)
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


def _interface_admittance(k, omega_phys, Km, Dm, d_dbr=0.0, Kb=1.3, Db=7.5e-7, Hm=np.inf):
    """Thermal admittance Y_eff(k_perp, omega) at the solvent-DBR/mirror interface z = +-h."""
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
        return Kb * qb * (Ysub + Kb * qb * thb) / (Kb * qb + Ysub * thb)
    return Ysub


def G_th_3d_phys(k_phys, omega_phys, Km, Dm, Ks, Ds, Lz, d_dbr=0.0, Kb=1.3, Db=7.5e-7, Hm=np.inf):
    """
    3D layered mirror-DBR-solvent-DBR-mirror thermal Green's function for uniform
    bulk solvent heating in |z| < Lz/2:
      G_th^bulk(k_perp, omega) = T_bar(k_perp, omega) / Q_2D(k_perp, omega)  [K / (W/m^2)].
    """
    k = np.asarray(k_phys, dtype=np.complex128)
    h = 0.5 * Lz
    qs = np.sqrt(k**2 - 1j * omega_phys / Ds)
    Ym = _interface_admittance(k, omega_phys, Km, Dm, d_dbr=d_dbr, Kb=Kb, Db=Db, Hm=Hm)

    x = qs * h
    ths = np.tanh(x)
    small = np.abs(x) < 1e-4
    sinc_x = np.where(small, 1.0 - x**2 / 3.0 + 2.0 * x**4 / 15.0, ths / x)
    oms_over_x2 = np.where(small, 1.0 / 3.0 - 2.0 * x**2 / 15.0 + 17.0 * x**4 / 315.0,
                           (1.0 - ths / x) / (x**2))
    den = Ym + Ks * qs * ths
    return (0.5 * sinc_x + (Ym * h / (2.0 * Ks)) * oms_over_x2) / den


def G_th_surf_phys(k_phys, omega_phys, Km, Dm, Ks, Ds, Lz, d_dbr=0.0, Kb=1.3, Db=7.5e-7, Hm=np.inf):
    """
    3D layered thermal Green's function for symmetric mirror-coating absorption
    deposited at the solvent-mirror interfaces z = +-Lz/2 (with solvent-averaged readout):
      G_th^surf(k_perp, omega) = [tanh(qs*h)/(qs*h)] / [2 * (Y_eff + Ks*qs*tanh(qs*h))].
    Satisfies G_th^bulk(k, 0) - G_th^surf(k, 0) -> Lz / (12 Ks) for k*h << 1.
    """
    k = np.asarray(k_phys, dtype=np.complex128)
    h = 0.5 * Lz
    qs = np.sqrt(k**2 - 1j * omega_phys / Ds)
    Ym = _interface_admittance(k, omega_phys, Km, Dm, d_dbr=d_dbr, Kb=Kb, Db=Db, Hm=Hm)

    x = qs * h
    ths = np.tanh(x)
    small = np.abs(x) < 1e-4
    sinc_x = np.where(small, 1.0 - x**2 / 3.0 + 2.0 * x**4 / 15.0, ths / x)
    den = Ym + Ks * qs * ths
    return 0.5 * sinc_x / den


_K_QUAD_CACHE = {}


def build_K_th_matrix(basis, K_func_dimless, Nk=180):
    """
    Laguerre-Gauss matrix of nonlocal thermal kernel via exact Hankel eigenfunction property:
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
    eta_out=0.90,
    parasitic_loc="bulk",
    include_bg_heat=True,
    thermo_scale=1.0,
    lam0=585e-9,
):
    """
    Construct complete physical & dimensionless parameter dictionary for a dye microcavity.
    parasitic_loc: 'bulk' (parasitic cavity loss heats solvent |z|<Lz/2 via G_th^bulk)
                   or 'surface' (mirror-coating absorption heats interfaces z=+-Lz/2 via G_th^surf).
    """
    assert parasitic_loc in ("bulk", "surface")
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
    rho_M_phys = c_dye_mM * NA * Lz  # 1 mM = 1 mol/m^3

    p = dict(
        mirror=mirror, solvent=solvent,
        Km=Km, Dm=Dm, Ks=Ks, Ds=Ds, cs=cs, Lz=Lz, d_dbr=d_dbr,
        n0=n0, dndT=dndT, Rc=Rc, T0=T0, eta_out=eta_out, Phi_F=Phi_F,
        parasitic_loc=parasitic_loc, c_dye_mM=c_dye_mM,
        omega0=omega0, omega_p=omega_p, omega_zpl=omega_zpl, omega_fl=omega_fl,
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
        E_zpl=omega_zpl / Omega,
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

    def K_surf_dimless(k_tilde, w_tilde):
        if p["alpha_th"] == 0.0:
            return np.zeros_like(k_tilde, dtype=np.complex128)
        G = G_th_surf_phys(k_tilde / l_ho, w_tilde * Omega, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)
        return (alpha_th * Omega / l_ho**2) * G

    p["K_dimless"] = K_dimless
    p["K_surf_dimless"] = K_surf_dimless
    return p


def pump_profile(r, wp):
    return np.ones_like(r) if np.isinf(wp) else np.exp(-(r**2) / (wp**2))


# ==============================================================================
# Open-Dissipative Steady State & Linearized oBdG Eigenproblem (2-Manifold)
# ==============================================================================
def _build_bg_hankel(r, p):
    """Direct Hankel convolution matrix for the wide Gaussian pump-spot background heat."""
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
    return M_bg, prof_bg


def compute_steady_state(p, b0, init_guess=None):
    """Zero-projection Galerkin axisymmetric steady state (psi_0, f_0, V_th0, mu, P0)."""
    Nr = b0["Nr"]; r = b0["r"]; S = b0["S"]; A = b0["A"]; E0 = b0["E0"]
    prof = pump_profile(r, p["wp"])
    K0_mat = np.real(build_K_th_matrix(b0, lambda k: p["K_dimless"](k, 0.0)))
    use_surf = (p["parasitic_loc"] == "surface")
    K0_surf = np.real(build_K_th_matrix(b0, lambda k: p["K_surf_dimless"](k, 0.0))) if use_surf else K0_mat

    if p["include_bg_heat"] and np.isfinite(p["wp"]) and p["alpha_th"] != 0.0:
        M_bg, prof_bg = _build_bg_hankel(r, p)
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
            Q_dye = (
                p["E_p"]*p["rho_M"]*P_r*(1.0 - f0_new)
                + p["E_nr"]*p["rho_M"]*p["G_par"]*f0_new
                + p["E_cav"]*(kappa_loc*n0 - 2.0*eta0*E_dens)
            )
            Q_mir = p["E_solv"]*p["kappa_solv"]*n0
            if use_surf:
                V_th_new = V_bg + S @ (K0_mat @ (A @ (Q_dye - Q_bg_r)) + K0_surf @ (A @ Q_mir))
            else:
                V_th_new = V_bg + S @ (K0_mat @ (A @ (Q_dye + Q_mir - Q_bg_r)))
            Hpsi_rad = S @ (E0 * c_vec) + (V_th_new + p["g0"]*n0) * psi_rad
            if np.max(np.abs(V_th_new - V_th0)) < 1e-15 and np.max(np.abs(f0_new - f0)) < 1e-15:
                f0, V_th0 = f0_new, V_th_new
                break
            f0, V_th0 = f0_new, V_th_new

        eta0 = 0.5 * (p["G_up"]*p["beta_up"]*f0 + p["G_down"]*p["beta_down"]*(1.0 - f0))
        kappa_loc = p["G_up"]*f0 - p["G_down"]*(1.0 - f0)
        E_dens = (p["N_phot"] / (2.0 * np.pi)) * np.real(np.conj(psi_rad) * Hpsi_rad)
        Q_dye = (
            p["E_p"]*p["rho_M"]*P_r*(1.0 - f0)
            + p["E_nr"]*p["rho_M"]*p["G_par"]*f0
            + p["E_cav"]*(kappa_loc*n0 - 2.0*eta0*E_dens)
        )
        Q_mir = p["E_solv"]*p["kappa_solv"]*n0
        Q_tot = Q_dye + Q_mir
        return dict(psi_rad=psi_rad, n0=n0, P_r=P_r, f0=f0, V_th0=V_th0, V_bg=V_bg,
                    eta0=eta0, kappa_loc=kappa_loc, Hpsi_rad=Hpsi_rad, E_dens=E_dens,
                    Q_dye=Q_dye, Q_mir=Q_mir, Q_tot=Q_tot, Q_bg_r=Q_bg_r)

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
    """Zero-projection Galerkin 3*Nr x 3*Nr oBdG matrix L^{(m)}(omega_th) (bulk or interface parasitic loss)."""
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
    use_surf = (p["parasitic_loc"] == "surface")
    Km_s = build_K_th_matrix(bm, lambda k: p["K_surf_dimless"](k, omega_th)) if use_surf else Km

    q_df_func = (
        p["E_nr"]*p["rho_M"]*p["G_par"] - p["E_p"]*p["rho_M"]*P_r
        + p["E_cav"]*(p["G_up"] + p["G_down"])*n0 - 2.0*p["E_cav"]*eta_p*E_dens
    )
    q_dn_dye = p["E_cav"]*kappa_loc - 2.0*p["E_cav"]*p["g0"]*eta0*n0
    q_dn_mir = p["E_solv"]*p["kappa_solv"]

    RHS_u_dye = mul(q_dn_dye * psi0_c) - p["E_cav"]*(A @ ((eta0*Hpsi0_c)[:, None]*S + (eta0*psi0_c)[:, None]*HS))
    RHS_v_dye = mul(q_dn_dye * psi0)   - p["E_cav"]*(A @ ((eta0*Hpsi0)[:, None]*S   + (eta0*psi0)[:, None]*HS))
    RHS_u_mir = mul(q_dn_mir * psi0_c)
    RHS_v_mir = mul(q_dn_mir * psi0)
    RHS_df = mul(q_df_func)

    lhs_th = np.eye(Nr) + 2.0*p["E_cav"]*(Km @ mul(eta0 * n0))
    Vth_u = solve(lhs_th, Km @ RHS_u_dye + Km_s @ RHS_u_mir)
    Vth_v = solve(lhs_th, Km @ RHS_v_dye + Km_s @ RHS_v_mir)
    Vth_df = solve(lhs_th, Km @ RHS_df)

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
    """Solve nonlinear eigenvalue equation det[L^{(m)}(w) - w I] = 0 self-consistently."""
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


def eval_smooth_hankel_Vth(p, st, b0):
    """Evaluate Gibbs-free pointwise V_th0(r) via direct Hankel transform for accurate T(0) and curvature."""
    r = b0["r"]; w_r = b0["w_r"]
    tk1, wtk1 = leggauss(100); k1 = 0.5*2.0*(tk1+1.0); wk1 = 0.5*2.0*wtk1
    tk2, wtk2 = leggauss(100); k2 = 2.0 + 0.5*18.0*(tk2+1.0); wk2 = 0.5*18.0*wtk2
    k = np.concatenate([k1, k2]); wk = np.concatenate([wk1, wk2])
    J0_rk = j0(np.outer(r, k))
    J0_kr_wr = j0(np.outer(k, r)) * w_r[None, :]
    Kb = np.real(p["K_dimless"](k, 0.0))
    V_dye = (J0_rk * (wk * k * Kb)[None, :]) @ (J0_kr_wr @ (st["Q_dye"] - st["Q_bg_r"]))
    if p.get("parasitic_loc", "bulk") == "surface":
        Ks_k = np.real(p["K_surf_dimless"](k, 0.0))
        V_mir = (J0_rk * (wk * k * Ks_k)[None, :]) @ (J0_kr_wr @ st["Q_mir"])
    else:
        V_mir = (J0_rk * (wk * k * Kb)[None, :]) @ (J0_kr_wr @ st["Q_mir"])
    return st["V_bg"] + V_dye + V_mir


# ==============================================================================
# SECTION 1: Conservative Symmetries, 3D Green's Functions & Anti-Damping
# ==============================================================================
def section1_conservative_and_3d_kernel():
    print("=" * 80)
    print("SECTION 1: CONSERVATIVE LIMITS, 3D THERMAL GREEN'S FUNCTIONS & ANTI-DAMPING")
    print("=" * 80)

    # 1A. Conservative 2D GPE symmetries (Kohn, 2D SO(2,1) breathing, Quadrupole)
    print("\n[1A] Conservative 2D GPE symmetries (alpha_th = 0, Nr = 32):")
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

    # 1B. 3D layered Green's function identities (bulk AND mirror-interface) & spectral passivity
    print("\n[1B] 3D layered heat-diffusion Green's function identities (bulk & mirror-interface):")
    Ks, cs = 0.258, 2.705e6
    Ds = Ks / cs
    Lz = 1.5e-6; h = 0.5 * Lz
    k_test = np.logspace(3, 7, 40)
    q_hom = np.sqrt(k_test**2 - 1j * 1e6 / Ds)
    G_hom_num = G_th_3d_phys(k_test, 1e6, Ks, Ds, Ks, Ds, Lz)
    G_hom_ana = (1.0 / (2.0 * h * Ks * q_hom**2)) * (1.0 - (1.0 - np.exp(-2.0 * q_hom * h)) / (2.0 * q_hom * h))
    hom_err = np.max(np.abs(G_hom_num - G_hom_ana) / np.abs(G_hom_ana))
    assert hom_err < 1e-13

    k_thin = 1e4
    G_diam = np.real(G_th_3d_phys(k_thin, 0.0, 2000.0, 1.1e-3, Ks, Ds, Lz))
    G_floor = 1.0 / (2.0 * 2000.0 * k_thin) + Lz / (12.0 * Ks)
    floor_err = abs(G_diam - G_floor) / G_floor
    assert floor_err < 1e-4

    # Bulk minus interface identity: G_bulk(k,0) - G_surf(k,0) -> Lz / (12 Ks)
    G_surf_diam = np.real(G_th_surf_phys(k_thin, 0.0, 2000.0, 1.1e-3, Ks, Ds, Lz))
    bs_diff = G_diam - G_surf_diam
    bs_err = abs(bs_diff - Lz / (12.0 * Ks)) / (Lz / (12.0 * Ks))
    assert bs_err < 1e-4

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

    for Km, Dm in [(1.11, 5.2e-7), (1.38, 8.3e-7), (35.0, 1.1e-5), (2000.0, 1.1e-3)]:
        for d_dbr in [0.0, 2e-6]:
            G0 = np.real(G_th_3d_phys(k_test, 0.0, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr))
            for ww in [1e3, 1e5, 1e7, 1e9, 2.42e11]:
                Gw = G_th_3d_phys(k_test, ww, Km, Dm, Ks, Ds, Lz, d_dbr=d_dbr)
                assert np.all(np.imag(Gw) > 0.0)
                assert np.all(G0 > np.real(Gw))
    print(f"  Homogeneous 3D identity max rel err       : {hom_err:.2e}")
    print(f"  High-Km solvent floor Lz/(12 Ks) err      : {floor_err:.2e} (Lz/(12 Ks) = {Lz/(12*Ks):.4e} K m^2/W)")
    print(f"  Bulk-minus-interface G_b - G_s err        : {bs_err:.2e} (G_surf/G_bulk at diamond k=1e4: {G_surf_diam/G_diam:.4f})")
    print(f"  High-freq i/(Lz cs Omega) rel err         : {hi_err:.2e} (with effusivity NLO: {hi_nlo_err:.2e})")
    print("  Spectral passivity Im G_bulk(k,w) > 0 and G_bulk(k,0) > Re G_bulk(k,w) verified for all mirrors/DBRs.")

    # 1C. Conservative GPE + 3D heat diffusion (N=1e5, kappa_c=2.0e9 s^-1, Q = kappa_c * dE_stokes * |psi|^2)
    print("\n[1C] Conservative thermo-optic GPE + 3D heat diffusion (N=1e5, kappa_c=2.0e9 s^-1, Q = kappa_c * dE_stokes * |psi|^2):")
    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)
    p_ref = make_cavity_params(mirror="fused_silica", N_phot=1e5, kappa_c=2.0e9, eta_out=1.0)
    Omega = p_ref["Omega"]; l_ho = p_ref["l_ho"]; alpha_th = p_ref["alpha_th"]
    dE_stokes = HBAR * (p_ref["omega_p"] - p_ref["omega0"])
    q_per_phot = (2.0e9 / Omega) * (dE_stokes / (HBAR * Omega))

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
    t_k, w_k = leggauss(120)
    k_q = 0.5 * 14.0 * (t_k + 1.0); wk_q = 0.5 * 14.0 * w_k
    for D_t in [1e-6, 1e-4, 1e-2, 0.1, 0.3, 0.5, 1.0, 3.0, 10.0, 100.0]:
        gam_t = 0.2 * D_t
        g_t = 0.8 * D_t
        w_g = 1.0 + 0j
        for _ in range(10):
            G0_k = 1.0 / (D_t * k_q**2 + gam_t)
            Gw_k = 1.0 / (D_t * k_q**2 + gam_t - 1j * w_g)
            val = np.dot(wk_q, (k_q / (2.0 * np.pi)) * (k_q**2) * np.exp(-0.5 * k_q**2) * (G0_k - Gw_k))
            w_g = np.sqrt(1.0 - 0.5 * g_t * val)
        w_ex = solve_2d_model_bdg(1, D_t, gam_t, g_t, eta_KS_val=0.0, kappa_hb_2d=0.0, Nr=22)
        var_err = abs((w_g.real - 1.0) - (w_ex.real - 1.0)) / max(abs(w_ex.real - 1.0), 1e-12)
        print(f"  D={D_t:8.1e}: full-basis dw1={w_ex.real-1:+.6f}, Im(w1)={w_ex.imag:+.4e} | "
              f"Gauss dw1={w_g.real-1:+.6f}, Im(w1)={w_g.imag:+.4e} | shift_var_err={100*var_err:5.2f}%")
        assert w_ex.real < 1.0 and w_ex.imag > 0.0


def solve_2d_model_bdg(m, D_2d, gamma_th_2d, g_th_2d, eta_KS_val, kappa_hb_2d=0.0, Gamma_M_2d=2.0, Nr=24):
    """Laguerre-Gauss spectral oBdG for the dimensionless 2D heat-diffusion model."""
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

    b0 = build_lg_basis(0, 24)
    # 2A. Finite-difference Jacobian verification (both bulk AND surface parasitic heating!)
    for ploc in ["bulk", "surface"]:
        p_fd = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=2e11, kappa_c=1e9,
                                  c_dye_mM=1.5, wp_over_lho=2.5, g0_tilde=1e-4, eta_out=0.80, parasitic_loc=ploc)
        st_fd = compute_steady_state(p_fd, b0)
        Nr = b0["Nr"]; S, A, E0 = b0["S"], b0["A"], b0["E0"]
        K0 = np.real(build_K_th_matrix(b0, lambda k: p_fd["K_dimless"](k, 0.0)))
        K0s = np.real(build_K_th_matrix(b0, lambda k: p_fd["K_surf_dimless"](k, 0.0))) if ploc == "surface" else K0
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
                Q_dye = (p_fd["E_p"]*p_fd["rho_M"]*P_r*(1-f) + p_fd["E_nr"]*p_fd["rho_M"]*p_fd["G_par"]*f
                         + p_fd["E_cav"]*(kloc*n - 2.0*eta*Ed))
                Q_mir = p_fd["E_solv"]*p_fd["kappa_solv"]*n
                V_th_n = V_bg + S @ (K0 @ (A @ (Q_dye - Q_bg_r)) + K0s @ (A @ Q_mir))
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
        print(f"\n[2A] Galerkin FD Jacobian max rel err (parasitic_loc={ploc:7s}, all terms ON): {max_fd_err:.3e}")
        assert max_fd_err < 1e-7

        if ploc == "bulk":
            dye_res = np.max(np.abs(
                st_fd["P_r"]*(1 - st_fd["f0"]) - p_fd["G_par"]*st_fd["f0"]
                - (st_fd["kappa_loc"]/p_fd["rho_M"])*st_fd["n0"] + (2.0/p_fd["rho_M"])*st_fd["eta0"]*st_fd["E_dens"]
            ))
            w2d = 2.0 * np.pi * b0["w_r"]
            W_in = (p_fd["omega_p"] / p_fd["Omega"]) * p_fd["rho_M"] * st_fd["P_r"] * (1.0 - st_fd["f0"])
            W_fl = p_fd["Phi_F"] * (p_fd["omega_fl"] / p_fd["Omega"]) * p_fd["rho_M"] * p_fd["G_par"] * st_fd["f0"]
            W_out = p_fd["eta_out"] * (p_fd["omega0"] / p_fd["Omega"]) * p_fd["kappa_c"] * st_fd["n0"]
            first_law_err = abs(np.dot(w2d, W_in - W_fl - W_out - st_fd["Q_tot"])) / np.dot(w2d, W_in)
            print(f"[2B] Pointwise dye steady-state residual : {dye_res:.3e}")
            print(f"     First-Law global energy balance err : {first_law_err:.3e}")
            assert dye_res < 1e-13 and first_law_err < 1e-11

    # 2C. Spectral convergence (Nr = 16, 20, 24, 30), Goldstone zero mode & particle-hole symmetry (eta_out = 0.90)
    print("\n[2C] Spectral basis convergence, Goldstone zero mode & particle-hole symmetry (Benchmark I, Fused Silica, eta_out=0.90):")
    p1 = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                            c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)
    print(f"  Cavity KS parameters (lam0=585 nm, lam_zpl=545 nm, T0=300 K): "
          f"beta*dE_cav = {p1['beta_t']*p1['E_cav']:.3f}, b_up/b_dn = {p1['G_up']/p1['G_down']:.1f}")
    prev_w = None
    for Nr_t in [16, 20, 24, 30]:
        b0t = build_lg_basis(0, Nr_t); b1t = build_lg_basis(1, Nr_t); b2t = build_lg_basis(2, Nr_t)
        st_t = compute_steady_state(p1, b0t)
        w1, _ = solve_mode(p1, st_t, b1t, 0.92)
        w0, _ = solve_mode(p1, st_t, b0t, 1.88)
        w2, _ = solve_mode(p1, st_t, b2t, 1.86)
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
    print("\n[2D] Thermodynamic universality check: sensitivity to theta_KS = beta_up / beta (Benchmark I, eta_out=0.90):")
    b1 = build_lg_basis(1, 24)
    w_thetas = []
    for th in [0.0, 0.2, 0.5, 1.0]:
        pt = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90, theta_KS=th)
        stt = compute_steady_state(pt, b0)
        w1t, _ = solve_mode(pt, stt, b1, 0.92)
        w_thetas.append(w1t)
        print(f"  theta_KS={th:.1f}: w1/W = {w1t.real:.7f}, gamma1/W = {-w1t.imag:.7f}")
    rel_spread_w = (max(w.real for w in w_thetas) - min(w.real for w in w_thetas)) / w_thetas[0].real
    rel_spread_g = (max(-w.imag for w in w_thetas) - min(-w.imag for w in w_thetas)) / (-w_thetas[0].imag)
    print(f"  Total spread across theta_KS in [0,1]: dw1/w1 = {rel_spread_w:.2e}, dg1/g1 = {rel_spread_g:.2e}")
    assert rel_spread_w < 1e-4 and rel_spread_g < 1e-2


# ==============================================================================
# SECTION 3: Spectra Across eta_out Range, Mirror-Surface Geometry & Boundaries
# ==============================================================================
def section3_spectra_sweeps_and_boundaries():
    print("\n" + "=" * 80)
    print("SECTION 3: COLLECTIVE-MODE SPECTRA (OVER eta_out), DECOMPOSITION & BOUNDARIES")
    print("=" * 80)

    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)
    mirrors = ["bk7", "fused_silica", "sapphire", "sic", "diamond"]

    # 3A. Benchmark I full range over eta_out in {1.00, 0.95, 0.90, 0.70} (bare AND 2.0 um DBR)
    print("\n[3A] Benchmark I (wp=2.5 l_ho, N=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye=1.5 mM)")
    print("     Full range over outcoupling efficiency eta_out in {1.00, 0.95, 0.90, 0.70}:")
    bench1_results = {}
    for d_dbr in [0.0, 2e-6]:
        # Precompute N=1 threshold modes (independent of eta_out to <1e-5 since n0~10^-5 of N=1e5)
        th_cache = {}
        for mname in mirrors:
            p_th = make_cavity_params(mirror=mname, N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                      c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00, d_dbr=d_dbr)
            st_th = compute_steady_state(p_th, b0)
            w1_th, _ = solve_mode(p_th, st_th, b1, 0.96)
            w0_th, _ = solve_mode(p_th, st_th, b0, 1.94)
            w2_th, _ = solve_mode(p_th, st_th, b2, 1.94)
            dT_bg_th = st_th["V_bg"][0] * HBAR * p_th["Omega"] / p_th["alpha_th"]
            th_cache[mname] = (w1_th, w0_th, w2_th, st_th["P0"]*p_th["Omega"], dT_bg_th)

        for eta in [1.00, 0.95, 0.90, 0.70]:
            print(f"\n  --- d_DBR = {d_dbr*1e6:.1f} um | eta_out = {eta:.2f} (f_heat = {1-eta:.2f}, bulk parasitic) ---")
            for mname in mirrors:
                p = make_cavity_params(mirror=mname, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                       c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, d_dbr=d_dbr)
                st = compute_steady_state(p, b0)
                w1, ev1 = solve_mode(p, st, b1, 0.92)
                w0, ev0 = solve_mode(p, st, b0, 1.88)
                w2, ev2 = solve_mode(p, st, b2, 1.86)
                w1_th, w0_th, w2_th, Pth_phys, dT_bg_th = th_cache[mname]
                max_im = max(np.max(np.imag(ev0)), np.max(np.imag(ev1)), np.max(np.imag(ev2)))
                assert w1.imag < 0 and w0.imag < 0 and w2.imag < 0 and max_im < 1e-10
                dw1_tot = w1.real - 1.0
                dw1_cond = w1.real - w1_th.real
                g1, g0, g2 = -w1.imag, -w0.imag, -w2.imag
                R1_tot = abs(dw1_tot) / g1
                R1_cond = abs(dw1_cond) / g1
                Q1 = w1.real / (2.0 * g1)
                V_sm = eval_smooth_hankel_Vth(p, st, b0)
                dT0 = V_sm[0] * HBAR * p["Omega"] / p["alpha_th"]
                dT_bg0 = st["V_bg"][0] * HBAR * p["Omega"] / p["alpha_th"]
                bench1_results[(d_dbr, eta, mname)] = dict(
                    w1=w1, w0=w0, w2=w2, w1_th=w1_th, w0_th=w0_th, w2_th=w2_th,
                    dw1_tot=dw1_tot, dw1_cond=dw1_cond, g1=g1, g0=g0, g2=g2,
                    R1_tot=R1_tot, R1_cond=R1_cond, Q1=Q1, Omega=p["Omega"],
                    dT0=dT0, dT_bg0=dT_bg0, dT_bg_th=dT_bg_th, P0_ratio=(st["P0"]*p["Omega"])/Pth_phys
                )
                print(f"  {mname:13s}: dw1_tot={dw1_tot:+.5f}, dw1_cond={dw1_cond:+.5f}, g1={g1:.5f}, R1_c={R1_cond:5.2f}, Q1={Q1:5.1f} | "
                      f"dw0_c/2={(w0.real-w0_th.real)/2:+.5f}, g0={g0:.5f} | dw2_c/2={(w2.real-w2_th.real)/2:+.5f}, g2={g2:.5f}")
            fs = bench1_results[(d_dbr, eta, "fused_silica")]
            sa = bench1_results[(d_dbr, eta, "sapphire")]
            diff_cond = abs(fs["dw1_cond"] - sa["dw1_cond"])
            diff_GHz = diff_cond * fs["Omega"] / (2.0 * np.pi * 1e9)
            contrast_R = diff_cond / fs["g1"]
            print(f"  Contrast (Silica vs Sapphire): |delta dw1_c|/W = {diff_cond:.5f} ({diff_GHz:.3f} GHz), "
                  f"ratio = {fs['dw1_cond']/sa['dw1_cond']:.2f}x, R_diff = {contrast_R:.2f} | "
                  f"FS g1/2pi={fs['g1']*fs['Omega']/(2*np.pi*1e6):.1f} MHz, dT(0)={fs['dT0']:.3f} K "
                  f"(bg={fs['dT_bg0']:.3f} K vs th={fs['dT_bg_th']:.3f} K, cond={fs['dT0']-fs['dT_bg0']:+.3f} K, P0/Pth={fs['P0_ratio']:.3f})")

    # 3A-bis. Mirror-interface (G_th^surf) vs bulk-solvent (G_th^bulk) parasitic heating comparison
    print("\n[3A-bis] Mirror-coating interface (z=+-h, G_th^surf) vs bulk-solvent (G_th^bulk) parasitic heating:")
    for d_dbr in [0.0, 2e-6]:
        for eta in [0.90, 0.70]:
            res_s = {}
            for mname in ["fused_silica", "sapphire"]:
                ps = make_cavity_params(mirror=mname, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                        c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, d_dbr=d_dbr, parasitic_loc="surface")
                sts = compute_steady_state(ps, b0)
                w1s, _ = solve_mode(ps, sts, b1, 0.92)
                assert w1s.imag < 0
                w1_th = bench1_results[(d_dbr, eta, mname)]["w1_th"]
                res_s[mname] = (w1s.real - w1_th.real, -w1s.imag)
            fs_b = bench1_results[(d_dbr, eta, "fused_silica")]
            sa_b = bench1_results[(d_dbr, eta, "sapphire")]
            gap_b = abs(fs_b["dw1_cond"] - sa_b["dw1_cond"])
            gap_s = abs(res_s["fused_silica"][0] - res_s["sapphire"][0])
            print(f"  d_DBR={d_dbr*1e6:.0f}um eta={eta:.2f}: "
                  f"FS bulk={fs_b['dw1_cond']*100:+.3f}% -> surf={res_s['fused_silica'][0]*100:+.3f}% | "
                  f"SA bulk={sa_b['dw1_cond']*100:+.3f}% -> surf={res_s['sapphire'][0]*100:+.3f}% | "
                  f"gap bulk={gap_b*100:.3f}% -> surf={gap_s*100:.3f}% (ratio surf={res_s['fused_silica'][0]/res_s['sapphire'][0]:.2f}x)")

    # 3B. Benchmark II (Uniform pump wp = inf, zero background lens, across eta_out = 0.90 and 0.70)
    print("\n[3B] Benchmark II (Uniform pump wp=inf, N=5e4, Gamma_abs=4e11, kappa_c=5e8, c_dye=2 mM):")
    for eta in [0.90, 0.70]:
        print(f"  --- eta_out = {eta:.2f} ---")
        for mname in mirrors:
            p = make_cavity_params(mirror=mname, N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8,
                                   c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=eta)
            st = compute_steady_state(p, b0)
            w1, ev1 = solve_mode(p, st, b1, 0.98)
            w0, ev0 = solve_mode(p, st, b0, 1.98)
            w2, ev2 = solve_mode(p, st, b2, 1.98)
            max_im = max(np.max(np.imag(ev0)), np.max(np.imag(ev1)), np.max(np.imag(ev2)))
            assert w1.imag < 0 and w0.imag < 0 and w2.imag < 0 and max_im < 1e-10
            R1 = abs(w1.real - 1.0) / (-w1.imag)
            print(f"  {mname:13s}: dw1/W={w1.real-1:+.5f}, g1/W={-w1.imag:.5f}, R1={R1:5.2f} | "
                  f"dw0/2W={(w0.real-2)/2:+.5f}, g0/W={-w0.imag:.5f} | dw2/2W={(w2.real-2)/2:+.5f}, g2/W={-w2.imag:.5f}")

    # 3C. Mode-by-mode damping decomposition (Benchmark I at eta=0.90 & 0.70, and Benchmark II at eta=0.90)
    print("\n[3C] Mode-by-mode damping decomposition gamma_m = gamma_KS + gamma_prof + gamma_HB + gamma_th (Fused Silica):")
    for label, p_d in [
        ("Benchmark I (wp=2.5, N=1e5, eta=1.00)",
         make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00)),
        ("Benchmark I (wp=2.5, N=1e5, eta=0.90)",
         make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)),
        ("Benchmark I (wp=2.5, N=1e5, eta=0.70)",
         make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.70)),
        ("Benchmark II (wp=inf, N=5e4, eta=0.90)",
         make_cavity_params(mirror="fused_silica", N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8, c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=0.90)),
    ]:
        print(f"  {label}:")
        st = compute_steady_state(p_d, b0)
        for m, bm, wg in [(1, b1, 0.94), (0, b0, 1.90), (2, b2, 1.88)]:
            wf, _ = solve_mode(p_d, st, bm, wg)
            p_nodth = dict(p_d); p_nodth["K_dimless"] = lambda k, w: np.zeros_like(k, dtype=np.complex128)
            p_nodth["K_surf_dimless"] = p_nodth["K_dimless"]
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

    # 3D. First-Law radiative-cooling sign reversal (Benchmark II, exact dE_cond & inward-current heating!)
    print("\n[3D] First-Law radiative-cooling sign reversal (Benchmark II, wp=inf, Fused Silica):")
    dw_eta = []
    for eta_out in [0.50, 0.70, 0.90, 0.96, 0.975, 0.985, 0.996, 1.00]:
        pe = make_cavity_params(mirror="fused_silica", N_phot=5e4, Gamma_abs=4e11, kappa_c=5e8,
                                c_dye_mM=2.0, wp_over_lho=np.inf, eta_out=eta_out)
        ste = compute_steady_state(pe, b0)
        w1e, _ = solve_mode(pe, ste, b1, 1.0)
        P0 = ste["P0"]; Gp = pe["G_par"]
        E_base = pe["Phi_F"]*HBAR*pe["omega_fl"]*(Gp/(P0 + Gp)) + HBAR*pe["omega_p"]*(P0/(P0 + Gp))
        dE_cond = (E_base - eta_out*HBAR*pe["omega0"]) / EV_J
        dE_curr = (E_base - HBAR*pe["omega0"]) / EV_J
        div_j0_0 = ste["kappa_loc"][0]*ste["n0"][0] - 2.0*ste["eta0"][0]*ste["E_dens"][0] - pe["kappa_c"]*ste["n0"][0]
        j_ratio = div_j0_0 / (pe["kappa_c"]*ste["n0"][0])
        dE_eff0 = dE_cond + dE_curr * j_ratio
        dw_eta.append(w1e.real - 1.0)
        print(f"  eta={eta_out:.3f} (dE_cond={dE_cond:+.4f} eV, dE_curr={dE_curr:+.4f} eV, divj/kcn={j_ratio:+.3f}, "
              f"dE_eff(0)={dE_eff0:+.4f} eV): dw1/W = {w1e.real - 1.0:+.6f}, g1/W = {-w1e.imag:.6f}")
        assert w1e.imag < 0
    assert dw_eta[0] < 0 and dw_eta[-1] > 0

    # 3E. Solvent comparison (Ethylene Glycol vs Methanol) across eta_out = 1.00, 0.90, 0.70
    print("\n[3E] Solvent comparison (Ethylene Glycol vs Methanol, Benchmark I, N=1e5, wp=2.5 l_ho):")
    for eta in [1.00, 0.90, 0.70]:
        print(f"  --- eta_out = {eta:.2f} ---")
        for solv in ["ethylene_glycol", "methanol"]:
            for mname in ["fused_silica", "sapphire", "diamond"]:
                ps = make_cavity_params(mirror=mname, solvent=solv, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                        c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta)
                ps0 = make_cavity_params(mirror=mname, solvent=solv, N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                         c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta)
                sts = compute_steady_state(ps, b0); sts0 = compute_steady_state(ps0, b0)
                w1s, _ = solve_mode(ps, sts, b1, 0.90)
                w1s0, _ = solve_mode(ps0, sts0, b1, 0.96)
                dw_c = w1s.real - w1s0.real
                print(f"  {solv:16s} + {mname:13s}: W/2pi={ps['Omega']/(2*np.pi*1e9):.2f} GHz, "
                      f"dw1_c={dw_c:+.5f}, g1={-w1s.imag:.5f}, R1_c={abs(dw_c)/(-w1s.imag):5.2f}")
                assert w1s.imag < 0

    # 3F. Photon-number sweep (linewidth narrowing) & bare Kerr contact separator (at eta_out = 0.90 and 1.00)
    print("\n[3F] Photon-number sweep (Benchmark I, Fused Silica vs Sapphire, N in [1e3, 3e5]):")
    for eta in [1.00, 0.90, 0.70]:
        print(f"  --- eta_out = {eta:.2f} ---")
        for Nv in [1e3, 1e4, 3e4, 1e5, 3e5]:
            row = []
            for mname in ["fused_silica", "sapphire"]:
                pn = make_cavity_params(mirror=mname, N_phot=Nv, Gamma_abs=1e11, kappa_c=1e9,
                                        c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta)
                stn = compute_steady_state(pn, b0)
                w1n, _ = solve_mode(pn, stn, b1, 0.92)
                w1th = bench1_results[(0.0, eta, mname)]["w1_th"].real
                dw_c = w1n.real - w1th
                row.append(f"{mname[:3]}: dw_c={dw_c:+.5f}, g1={-w1n.imag:.5f}, R_c={abs(dw_c)/(-w1n.imag):5.2f}")
                assert w1n.imag < 0
            print(f"  N={Nv:7.0e}: " + " | ".join(row))

    print("\n[3G] Bare contact Kerr separator (g0_tilde = 0 vs 5e-5, i.e. g0*N = 5.0, Benchmark I Fused Silica, eta_out=0.90):")
    for g0v in [0.0, 5e-5]:
        pg = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90, g0_tilde=g0v)
        stg = compute_steady_state(pg, b0)
        w1g, _ = solve_mode(pg, stg, b1, 0.92)
        w0g, _ = solve_mode(pg, stg, b0, 1.88)
        w2g, _ = solve_mode(pg, stg, b2, 1.85)
        print(f"  g0={g0v:.1e} (g0*N={g0v*1e5:3.1f}): w1={w1g.real:.5f} ({w1g.real-1:+.5f}), "
              f"w0={w0g.real:.5f}, w2={w2g.real:.5f} | g1={-w1g.imag:.5f}")

    # 3H. Thermalization ratio sweep (Gamma_abs / kappa_c in [10, 1000])
    print("\n[3H] Dye thermalization ratio sweep (Gamma_abs/kappa_c in [10, 1000], Benchmark I Fused Silica, N=1e5, eta_out=0.90):")
    for ratio in [10, 50, 100, 300, 1000]:
        G_abs = ratio * 1e9
        pt = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=G_abs, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)
        pt0 = make_cavity_params(mirror="fused_silica", N_phot=1.0, Gamma_abs=G_abs, kappa_c=1e9,
                                 c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)
        stt = compute_steady_state(pt, b0); stt0 = compute_steady_state(pt0, b0)
        w1t, _ = solve_mode(pt, stt, b1, 0.92)
        w1t0, _ = solve_mode(pt0, stt0, b1, 0.96)
        dw_c = w1t.real - w1t0.real
        g1t = -w1t.imag
        print(f"  Gamma_abs/kappa_c={ratio:4d}: eta_KS={0.5*pt['G_down']*pt['beta_t']:.4e}, "
              f"dw1_c={dw_c:+.5f}, g1={g1t:.5f}, R1_c={abs(dw_c)/g1t:5.2f}, Q1={w1t.real/(2*g1t):5.1f}")
        assert w1t.imag < 0

    # 3I & 3J. Stability boundaries: SHB N_SHB(wp) & Thermo-Optic Hopf g_th_crit(D_tilde)
    print("\n[3I] Dynamical Stability Boundary I — Spatial-Hole-Burning threshold N_SHB(wp) (Gamma_abs=1e11, kappa_c=1e9, eta_out=0.90):")
    for wp in [4.5, 6.0, 10.0, np.inf]:
        def max_im_N(Nv):
            p_s = make_cavity_params(mirror="fused_silica", N_phot=Nv, Gamma_abs=1e11, kappa_c=1e9,
                                     c_dye_mM=1.5, wp_over_lho=wp, eta_out=0.90)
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
# SECTION 4: Linear Response, 2D FFT PDEs, Pulsed Buildup & Resolvability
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
    """Fully independent 2D Cartesian FFT nonlinear PDE ringdown (own 2D Lanczos ground state + 2D heat diffusion)."""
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
    """
    2D Cartesian FFT nonlinear photon-dye ringdown initialized on the cubic-spline-interpolated
    static Laguerre-Gauss steady state (V_th0, f0, psi0, mu0), with adiabatic high-frequency
    thermal perturbation d(delta V)/dt = c_th_dyn * delta Q (valid for Omega >> Ds/(Lz/2)^2).
    """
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


def compute_pulsed_buildup(Km, Dm, Ks, Ds, Lz, w_src, tau_p_arr, d_dbr=0.0):
    """Linearized fixed-Gaussian-source (width w_src) 3D Talbot inverse-Laplace buildup ratio."""
    t1, w1 = leggauss(60); k1 = 0.5 * (2.0 / w_src) * (t1 + 1.0); wk1 = 0.5 * (2.0 / w_src) * w1
    t2, w2 = leggauss(60); k2 = (2.0 / w_src) + 0.5 * (10.0 / w_src) * (t2 + 1.0); wk2 = 0.5 * (10.0 / w_src) * w2
    k = np.concatenate([k1, k2]); wk = np.concatenate([wk1, wk2])
    wt_k = wk * (k**3) * np.exp(-0.5 * (k * w_src)**2)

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
    print("SECTION 4: LINEAR RESPONSE, 2D FFT PDEs, PULSED BUILDUP & RESOLVABILITY")
    print("=" * 80)

    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)

    # 4A. Driven linear-response susceptibility chi_m(omega) vs oBdG poles (Benchmark I, eta_out=0.90)
    print("\n[4A] Driven linear-response susceptibility Im chi_m(omega) vs oBdG poles (Benchmark I, Fused Silica, eta_out=0.90):")
    p_fs = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                              c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)
    st_fs = compute_steady_state(p_fs, b0)
    for m, bm, wg in [(1, b1, 0.92), (0, b0, 1.88), (2, b2, 1.86)]:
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

    # 4B. Fully independent 2D Cartesian FFT nonlinear PDE ringdown (Intermediate retardation D=0.5)
    print("\n[4B] Fully independent 2D Cartesian FFT nonlinear PDE (own 2D Lanczos ground state + 2D heat diffusion, D=0.5):")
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

    # 4C. 2D Cartesian FFT nonlinear photon-dye ringdown on spline-interpolated static LG background (adiabatic GHz limit)
    print("\n[4C] 2D Cartesian FFT nonlinear photon-dye ringdown on interpolated static LG background (adiabatic GHz limit, eta_out=0.90):")
    for mname in ["fused_silica", "sapphire"]:
        pm = make_cavity_params(mirror=mname, N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                c_dye_mM=1.5, wp_over_lho=2.5, eta_out=0.90)
        stm = compute_steady_state(pm, b0)
        for m_k, bm, wg in [(1, b1, 0.92), (0, b0, 1.88), (2, b2, 1.86)]:
            wb, _ = solve_mode(pm, stm, bm, wg)
            wpde, gpde = run_2d_fft_pde_ghz(pm, stm, b0, m_k, wb)
            ew = abs(wpde - wb.real); rg = abs(gpde - (-wb.imag)) / (-wb.imag)
            print(f"  {mname:13s} m={m_k}: oBdG w={wb.real:.6f}, g={-wb.imag:.6f} | "
                  f"2D FFT PDE w={wpde:.6f}, g={gpde:.6f} (|dw|={ew:.2e}, rel_dg={rg:.2e})")
            assert ew < 2e-4 and rg < 3e-3

    # 4D. Linearized Gaussian-source Talbot 3D buildup (condensate width l_ho AND pump spot 2.5 l_ho, bare & 2 um DBR + pulse trains)
    print("\n[4D] Linearized Gaussian-source Talbot 3D thermal buildup (condensate l_ho vs pump spot 2.5 l_ho, bare & 2 um DBR):")
    M = 32; j = np.arange(1, M); th = j * np.pi / M; cot_th = 1.0 / np.tan(th)
    r_t = 0.4 * M / 0.7
    val = 0.5 * np.exp(r_t * 0.7) / (r_t * (r_t + 2.3))
    for th_j, c_j in zip(th, cot_th):
        s_j = r_t * th_j * (c_j + 1j)
        val += np.real(np.exp(s_j * 0.7) / (s_j * (s_j + 2.3)) * (1.0 + 1j*(th_j/np.sin(th_j)**2 - c_j)))
    talbot_err = abs((r_t / M) * val - (1.0 - np.exp(-2.3 * 0.7)) / 2.3)
    assert talbot_err < 1e-11
    print(f"  Talbot analytic self-test error: {talbot_err:.2e}")

    tau_arr = np.array([0.5e-6, 2e-6, 10e-6, 50e-6, 200e-6, 1e-3])
    print("  tau_p [us]   : " + " ".join(f"{t*1e6:7.1f}" for t in tau_arr))
    bu_store = {}
    for d_dbr in [0.0, 2e-6]:
        for w_sc, wlbl in [(1.0, "cond l_ho"), (2.5, "pump 2.5*l_ho")]:
            print(f"  -- d_DBR={d_dbr*1e6:.0f} um, Gaussian source {wlbl} --")
            mlist = [("Fused silica", (1.38, 8.3e-7)), ("Sapphire", (35.0, 1.1e-5)),
                     ("SiC", (370.0, 1.6e-4)), ("Diamond", (2000.0, 1.1e-3))] if (d_dbr == 0.0 and w_sc == 1.0) else [
                     ("Fused silica", (1.38, 8.3e-7)), ("Sapphire", (35.0, 1.1e-5))]
            for mname, (Km, Dm) in mlist:
                bu = compute_pulsed_buildup(Km, Dm, p_fs["Ks"], p_fs["Ds"], p_fs["Lz"], w_sc * p_fs["l_ho"], tau_arr, d_dbr=d_dbr)
                bu_store[(d_dbr, w_sc, mname)] = bu
                print(f"    {mname:13s}: " + " ".join(f"{v:7.4f}" for v in bu))
                assert bu[0] < bu[2] < bu[-1] <= 1.0 + 1e-6

    # Short-pulse (0.5 us, Klaers 2010) effective shift & substrate contrast estimate (bare mirrors, condensate-width upper bound)
    print("\n  Short-pulse (tau_p = 0.5 us, Klaers 2010) estimated Kohn shift & contrast (bare, cond-width buildup):")
    b_fs_05 = bu_store[(0.0, 1.0, "Fused silica")][0]
    b_sa_05 = bu_store[(0.0, 1.0, "Sapphire")][0]
    for eta in [1.00, 0.90, 0.70]:
        fs_cw = bench1_results[(0.0, eta, "fused_silica")]
        sa_cw = bench1_results[(0.0, eta, "sapphire")]
        dw_fs_05 = b_fs_05 * fs_cw["dw1_cond"]
        dw_sa_05 = b_sa_05 * sa_cw["dw1_cond"]
        R1_05 = abs(dw_fs_05) / fs_cw["g1"]
        Rdiff_05 = abs(dw_fs_05 - dw_sa_05) / fs_cw["g1"]
        print(f"    eta_out={eta:.2f}: FS(0.5us)={dw_fs_05*100:+.3f}% (R1={R1_05:.2f}), SA(0.5us)={dw_sa_05*100:+.3f}%, "
              f"gap={abs(dw_fs_05-dw_sa_05)*100:.3f}% (R_diff={Rdiff_05:.2f})")
        assert R1_05 < 1.0 and Rdiff_05 < 0.25

    # High-duty-cycle 0.5 us pulse-train thermal accumulation (condensate-width source, bare mirrors)
    print("\n  High-duty-cycle 0.5 us pulse-train buildup (end of pulse after >>tau_th, bare, l_ho):")
    n_max = 60
    for t_on_us, T_rep_us, desc in [
        (0.5, 2000.0, "0.5 us @ 500 Hz  (Klaers 2010, d=0.025%)"),
        (0.5, 20.0,   "0.5 us @ 50 kHz  (air-sat EG, 3.9 tau_T dark, d=2.5%)"),
        (0.5, 5.0,    "0.5 us @ 200 kHz (air-sat MeOH / flow-EG, d=10%)"),
        (0.5, 2.0,    "0.5 us @ 500 kHz (air-sat MeOH / MeOH+COT, d=25%)"),
    ]:
        t_on = t_on_us * 1e-6; T_rep = T_rep_us * 1e-6; d_cyc = t_on / T_rep
        t_pts = np.concatenate([[t_on], np.arange(1, n_max+1)*T_rep, np.arange(1, n_max+1)*T_rep + t_on])
        row = []
        for mname, (Km, Dm) in [("FS", (1.38, 8.3e-7)), ("SA", (35.0, 1.1e-5))]:
            Bp = compute_pulsed_buildup(Km, Dm, p_fs["Ks"], p_fs["Ds"], p_fs["Lz"], p_fs["l_ho"], t_pts, d_dbr=0.0)
            B_tr = Bp[0] + np.sum(Bp[n_max+1:] - Bp[1:n_max+1]) + d_cyc * (1.0 - Bp[n_max])
            row.append(f"{mname}={B_tr:.4f}")
        print(f"    {desc:56s}: " + ", ".join(row))

    # 4E. Quantitative Experimental Resolvability & Cramér-Rao Precision Across Rc and eta_out
    print("\n[4E] Experimental Resolvability & Cramér-Rao Precision (Benchmark I, N=1e5, A=0.10, bare mirrors, steady-state thermal):")
    print("     Cramér-Rao ringdown bound: delta_omega_CR = sqrt(2) * gamma_1 / (A * sqrt(N_det)), N_det = 1e6")
    A_kick = 0.10
    for eta in [1.00, 0.90, 0.70]:
        print(f"  --- eta_out = {eta:.2f} ---")
        for Rc_v in [0.25, 1.0, 4.0]:
            p_rc_fs = make_cavity_params(mirror="fused_silica", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                         c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, Rc=Rc_v)
            p_rc_fs0 = make_cavity_params(mirror="fused_silica", N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                          c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, Rc=Rc_v)
            p_rc_sa = make_cavity_params(mirror="sapphire", N_phot=1e5, Gamma_abs=1e11, kappa_c=1e9,
                                         c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, Rc=Rc_v)
            p_rc_sa0 = make_cavity_params(mirror="sapphire", N_phot=1.0, Gamma_abs=1e11, kappa_c=1e9,
                                          c_dye_mM=1.5, wp_over_lho=2.5, eta_out=eta, Rc=Rc_v)
            st_fs_r = compute_steady_state(p_rc_fs, b0); st_fs0_r = compute_steady_state(p_rc_fs0, b0)
            st_sa_r = compute_steady_state(p_rc_sa, b0); st_sa0_r = compute_steady_state(p_rc_sa0, b0)
            w1_fs, _ = solve_mode(p_rc_fs, st_fs_r, b1, 0.92); w1_fs0, _ = solve_mode(p_rc_fs0, st_fs0_r, b1, 0.96)
            w1_sa, _ = solve_mode(p_rc_sa, st_sa_r, b1, 0.97); w1_sa0, _ = solve_mode(p_rc_sa0, st_sa0_r, b1, 0.99)
            W_GHz = p_rc_fs["Omega"] / (2.0 * np.pi * 1e9)
            dw_fs = w1_fs.real - w1_fs0.real
            dw_sa = w1_sa.real - w1_sa0.real
            g1_fs = -w1_fs.imag; g1_sa = -w1_sa.imag
            R1_fs = abs(dw_fs) / g1_fs; R1_sa = abs(dw_sa) / g1_sa
            R_diff = abs(dw_fs - dw_sa) / g1_fs
            T_osc_ps = 1e12 / (w1_fs.real * W_GHz * 1e9)
            tau_damp_ns = 1e9 / (g1_fs * p_rc_fs["Omega"])
            dw_CR_GHz = (np.sqrt(2.0) * g1_fs * W_GHz) / (A_kick * np.sqrt(1e6))
            snr_diff = abs(dw_fs - dw_sa) * W_GHz / dw_CR_GHz
            dlam_pm = (585e-9**2 / C_LIGHT) * (abs(dw_fs) * W_GHz * 1e9) * 1e12
            print(f"  Rc={Rc_v:4.2f} m (W/2pi={W_GHz:5.2f} GHz, l_ho={p_rc_fs['l_ho']*1e6:5.2f} um): "
                  f"dw_fs={dw_fs:+.5f} ({abs(dw_fs)*W_GHz:.3f} GHz, {dlam_pm:.2f} pm), dw_sa={dw_sa:+.5f}, "
                  f"g1={g1_fs:.5f} (tau_d={tau_damp_ns:.2f} ns, T={T_osc_ps:.1f} ps), "
                  f"R1_fs={R1_fs:5.2f}, R1_sa={R1_sa:4.2f}, R_diff={R_diff:5.2f}, CR={dw_CR_GHz*1e3:.2f} MHz (SNR_diff={snr_diff:.0f})")
            assert R1_fs > 1.3 and R_diff > 1.2 and snr_diff > 90.0


# ==============================================================================
# SECTION 5: Coupled 3-Manifold Singlet-Triplet (S0, S1, T1) & Bleaching Kinetics
# ==============================================================================
def _make_3m_params(p_base, k_isc, k_T, sig_TT_cm2):
    """Extend parameter dict with sourced Rhodamine 6G triplet-state parameters."""
    p = dict(p_base)
    n_dye_m3 = (p["rho_M"] / (p["l_ho"]**2)) / p["Lz"]
    Gamma_TT_phys = (C_LIGHT / p["n0"]) * (sig_TT_cm2 * 1e-4) * n_dye_m3
    chi_T = k_isc / k_T if k_T > 0 else np.inf
    p.update(
        chi_T=chi_T,
        k_isc_phys=k_isc, k_T_phys=k_T, Gamma_TT_phys=Gamma_TT_phys,
        k_isc=k_isc / p["Omega"], k_T=k_T / p["Omega"], G_TT=Gamma_TT_phys / p["Omega"],
        c1=1.0 + chi_T,
        G_par_eff=p["G_par"] + k_isc / p["Omega"],
    )
    p["eta_prime_T"] = 0.5 * (p["G_up"]*p["beta_up"] - p["c1"]*p["G_down"]*p["beta_down"])
    return p


def compute_steady_state_3manifold(p, b0):
    """
    Self-consistent spatial 3-manifold (S0, S1, T1) steady state including:
      - Ground-state depletion f_S0 = 1 - (1 + chi_T)*f_1  (chi_T = k_isc / k_T)
      - Triplet-triplet cavity absorption loss kappa_TT(r) = Gamma_TT * f_T(r)
      - Nonradiative T1->S0 decay heating (hbar*omega_ZPL * k_isc * f_1 * rho_M)
      - Nonradiative T1->Tn->T1 cavity-photon absorption heating (hbar*omega_0 * kappa_TT * n0)
    Satisfies exact First-Law energy balance to machine precision.
    """
    Nr = b0["Nr"]; r = b0["r"]; S = b0["S"]; A = b0["A"]; E0 = b0["E0"]
    prof = pump_profile(r, p["wp"])
    K0_mat = np.real(build_K_th_matrix(b0, lambda k: p["K_dimless"](k, 0.0)))
    M_bg, prof_bg = _build_bg_hankel(r, p)
    c1, Gpe, chi_T = p["c1"], p["G_par_eff"], p["chi_T"]

    def eval_fields(c_vec, P0):
        psi_rad = S @ c_vec
        n0 = (p["N_phot"] / (2.0 * np.pi)) * (np.abs(psi_rad)**2)
        P_r = P0 * prof
        f_th = P_r / (c1*P_r + Gpe)
        denom_base = c1*P_r + Gpe + ((p["G_up"] + c1*p["G_down"]) / p["rho_M"]) * n0
        f1 = (P_r + (p["G_down"] / p["rho_M"]) * n0) / denom_base

        P_bg = P0 * prof_bg; f_th_bg = P_bg / (c1*P_bg + Gpe)
        Q_bg_rp = p["E_p"]*p["rho_M"]*P_bg*(1.0 - c1*f_th_bg) + (p["E_nr"]*p["G_par"] + p["E_zpl"]*p["k_isc"])*p["rho_M"]*f_th_bg
        V_bg = M_bg @ Q_bg_rp
        Q_bg_r = p["E_p"]*p["rho_M"]*P_r*(1.0 - c1*f_th) + (p["E_nr"]*p["G_par"] + p["E_zpl"]*p["k_isc"])*p["rho_M"]*f_th

        V_th0 = V_bg.copy()
        Hpsi_rad = S @ (E0*c_vec) + (V_th0 + p["g0"]*n0) * psi_rad
        for _ in range(15):
            Ed = (p["N_phot"] / (2.0 * np.pi)) * np.real(np.conj(psi_rad) * Hpsi_rad)
            denom = denom_base - (2.0 * p["eta_prime_T"] / p["rho_M"]) * Ed
            f1n = (P_r + (p["G_down"]/p["rho_M"])*n0 + (p["G_down"]*p["beta_down"]/p["rho_M"])*Ed) / denom
            eta0 = 0.5 * (p["G_up"]*p["beta_up"]*f1n + p["G_down"]*p["beta_down"]*(1.0 - c1*f1n))
            kloc = p["G_up"]*f1n - p["G_down"]*(1.0 - c1*f1n)
            kTT = p["G_TT"] * chi_T * f1n
            Q_dye = (p["E_p"]*p["rho_M"]*P_r*(1.0 - c1*f1n) + (p["E_nr"]*p["G_par"] + p["E_zpl"]*p["k_isc"])*p["rho_M"]*f1n
                     + p["E_cav"]*(kloc*n0 - 2.0*eta0*Ed))
            Q_mir = p["E_solv"] * (p["kappa_solv"] + kTT) * n0
            V_thn = V_bg + S @ (K0_mat @ (A @ (Q_dye + Q_mir - Q_bg_r)))
            Hpsi_rad = S @ (E0*c_vec) + (V_thn + p["g0"]*n0) * psi_rad
            if np.max(np.abs(V_thn - V_th0)) < 1e-15 and np.max(np.abs(f1n - f1)) < 1e-15:
                f1, V_th0 = f1n, V_thn; break
            f1, V_th0 = f1n, V_thn

        eta0 = 0.5 * (p["G_up"]*p["beta_up"]*f1 + p["G_down"]*p["beta_down"]*(1.0 - c1*f1))
        kloc = p["G_up"]*f1 - p["G_down"]*(1.0 - c1*f1)
        kTT = p["G_TT"] * chi_T * f1
        Ed = (p["N_phot"] / (2.0 * np.pi)) * np.real(np.conj(psi_rad) * Hpsi_rad)
        Q_dye = (p["E_p"]*p["rho_M"]*P_r*(1.0 - c1*f1) + (p["E_nr"]*p["G_par"] + p["E_zpl"]*p["k_isc"])*p["rho_M"]*f1
                 + p["E_cav"]*(kloc*n0 - 2.0*eta0*Ed))
        Q_mir = p["E_solv"] * (p["kappa_solv"] + kTT) * n0
        return dict(psi_rad=psi_rad, n0=n0, P_r=P_r, f0=f1, fT=chi_T*f1, V_th0=V_th0, V_bg=V_bg,
                    eta0=eta0, kappa_loc=kloc, kappa_TT=kTT, Hpsi_rad=Hpsi_rad, E_dens=Ed,
                    Q_dye=Q_dye, Q_mir=Q_mir, Q_tot=Q_dye + Q_mir, Q_bg_r=Q_bg_r)

    def unpack(x):
        return x[:Nr] + 1j*np.concatenate([[0.0], x[Nr:2*Nr-1]]), x[2*Nr-1], x[2*Nr]

    def residual(x):
        c_vec, mu, P0 = unpack(x)
        st = eval_fields(c_vec, P0)
        Vt = st["V_th0"] + p["g0"]*st["n0"]
        Hc = E0*c_vec + A @ (Vt*st["psi_rad"])
        etaH = A @ (st["eta0"]*st["Hpsi_rad"])
        Heta = E0*(A @ (st["eta0"]*st["psi_rad"])) + A @ (Vt*st["eta0"]*st["psi_rad"])
        rc = Hc + 0.5j*(A @ ((st["kappa_loc"] - p["kappa_c"] - st["kappa_TT"])*st["psi_rad"])) - 0.5j*(etaH + Heta) - mu*c_vec
        return np.concatenate([np.real(rc), np.imag(rc), [np.real(np.vdot(c_vec, c_vec)) - 1.0]])

    chi_T_max = (p["G_up"] - p["kappa_c"]) / (p["G_TT"] + p["kappa_c"])
    assert chi_T < chi_T_max, f"Exceeds physical ground-state positivity bound chi_T_max={chi_T_max:.2f}!"
    denom_th = p["G_up"] + c1*p["G_down"] - p["G_TT"]*chi_T
    f_th_est = (p["G_down"] + p["kappa_c"]) / denom_th
    f_S0_th = 1.0 - c1 * f_th_est
    assert denom_th > 0.0 and f_S0_th > 0.0, "Unphysical negative ground-state population f_S0 <= 0!"
    P0_est = Gpe*f_th_est/f_S0_th*1.15 + (p["N_phot"]*(p["kappa_c"] + p["G_TT"]*chi_T*f_th_est))/(p["rho_M"]*np.pi*min(p["wp"], 4.0)**2*0.5)
    x0 = np.zeros(2*Nr + 1); x0[0] = 1.0; x0[2*Nr-1] = 1.2; x0[2*Nr] = P0_est
    sol = root(residual, x0, method="hybr", tol=1e-13)
    assert sol.success and np.linalg.norm(sol.fun) < 1e-11
    c_vec, mu, P0 = unpack(sol.x)
    if np.real(c_vec[0]) < 0:
        c_vec = -c_vec
    st = eval_fields(c_vec, P0)
    st.update(c_vec=c_vec, mu=mu, P0=P0)
    return st


def build_obdg_3m_frozen_T(p, st, bm, omega_th):
    """
    Full 3*Nr x 3*Nr oBdG matrix around the 3-manifold steady state with frozen static f_T0(r)
    (valid at GHz collective frequencies since Omega >> k_T, k_isc, so delta f_T ~ O(1e-6) delta f_1).
    """
    Nr = bm["Nr"]; S = bm["S"]; A = bm["A"]; E0 = bm["E0"]
    scale_psi = np.sqrt(p["N_phot"] / (2.0 * np.pi))
    psi0 = scale_psi * st["psi_rad"]; psi0_c = np.conj(psi0)
    Hpsi0 = scale_psi * st["Hpsi_rad"]; Hpsi0_c = np.conj(Hpsi0)

    n0 = st["n0"]; V_tot0 = st["V_th0"] + p["g0"]*n0
    eta0 = st["eta0"]; kappa_loc = st["kappa_loc"]; kappa_TT0 = st["kappa_TT"]
    gamma_net0 = kappa_loc - p["kappa_c"] - kappa_TT0
    P_r = st["P_r"]; E_dens = st["E_dens"]
    eta_p = p["eta_prime"]  # delta f_T = 0 => delta f_S0 = -delta f_1

    def mul(g):
        return A @ (g[:, None] * S)

    HS = S * E0[None, :] + V_tot0[:, None] * S
    Hm = np.diag(E0) + mul(V_tot0)
    Anti_eta_H = A @ (eta0[:, None] * HS) + np.diag(E0) @ mul(eta0) + mul(V_tot0 * eta0)

    L0 = (Hm - st["mu"]*np.eye(Nr)) + 0.5j*mul(gamma_net0) - 0.5j*Anti_eta_H
    neg_L0_conj = -(Hm - st["mu"]*np.eye(Nr)) + 0.5j*mul(gamma_net0) - 0.5j*Anti_eta_H
    Km = build_K_th_matrix(bm, lambda k: p["K_dimless"](k, omega_th))

    q_df_func = (
        (p["E_nr"]*p["G_par"] + p["E_zpl"]*p["k_isc"])*p["rho_M"] - p["E_p"]*p["rho_M"]*P_r
        + p["E_cav"]*(p["G_up"] + p["G_down"])*n0 - 2.0*p["E_cav"]*eta_p*E_dens
    )
    q_dn_func = p["E_cav"]*kappa_loc + p["E_solv"]*(p["kappa_solv"] + kappa_TT0) - 2.0*p["E_cav"]*p["g0"]*eta0*n0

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

    Gamma_M0 = P_r + p["G_par_eff"] + ((p["G_up"]+p["G_down"])/p["rho_M"])*n0 - (2.0*eta_p/p["rho_M"])*E_dens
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


def solve_mode_3m_frozen_T(p, st, bm, max_iter=12, tol=1e-13):
    """Self-consistent full 3*Nr x 3*Nr frozen-T oBdG eigenmode solver (seeded from photon-sector L0)."""
    Nr = bm["Nr"]; S, A, E0 = bm["S"], bm["A"], bm["E0"]
    mul = lambda g: A @ (g[:, None] * S)
    Vtot = st["V_th0"]; eta0 = st["eta0"]
    HS = S*E0[None, :] + Vtot[:, None]*S
    Hm = np.diag(E0) + mul(Vtot)
    Anti = A @ (eta0[:, None]*HS) + np.diag(E0)@mul(eta0) + mul(Vtot*eta0)
    gnet = st["kappa_loc"] - p["kappa_c"] - st["kappa_TT"]
    evs0 = eig((Hm - st["mu"]*np.eye(Nr)) + 0.5j*mul(gnet) - 0.5j*Anti, right=False)
    pos0 = evs0[np.real(evs0) > 0.1]
    w = complex(pos0[np.argmin(np.real(pos0))])
    for _ in range(max_iter):
        L = build_obdg_3m_frozen_T(p, st, bm, w)
        evs = eig(L, right=False)
        w_new = evs[np.argmin(np.abs(evs - w))]
        if abs(w_new - w) < tol:
            return w_new, evs
        w = w_new
    return w, evs


def section5_triplets_and_bleaching():
    print("\n" + "=" * 80)
    print("SECTION 5: COUPLED 3-MANIFOLD SINGLET-TRIPLET (S0, S1, T1) & BLEACHING KINETICS")
    print("=" * 80)

    Nr = 24
    b0 = build_lg_basis(0, Nr); b1 = build_lg_basis(1, Nr); b2 = build_lg_basis(2, Nr)
    r = b0["r"]; w2d = 2.0 * np.pi * b0["w_r"]

    # 5A. Physical triplet gain-killing threshold from ground-state positivity f_S0 > 0 (P_th -> +inf):
    #     chi_T_max = (Gamma_up - kappa_c) / (Gamma_TT + kappa_c)
    print("\n[5A] Physical triplet gain-killing threshold chi_T_max = (Gamma_up - kappa_c) / (Gamma_TT + kappa_c):")
    print("     (Enforces f_S0 = 1 - (1+chi_T)*f_1 > 0, i.e. P_th < inf; Benchmark I EG, c_dye=1.5 mM, lam0=585 nm)")
    p_eg = make_cavity_params(mirror="fused_silica", solvent="ethylene_glycol", N_phot=1e5,
                              Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00)
    n_dye_m3 = (p_eg["rho_M"] / (p_eg["l_ho"]**2)) / p_eg["Lz"]
    KS = p_eg["G_up"] / p_eg["G_down"]
    G_up = 1e11 * KS; G_dn = 1e11; kc = 1e9
    for sig_TT_cm2 in [1.0e-17, 3.0e-17, 5.0e-17]:
        G_TT = (C_LIGHT / p_eg["n0"]) * (sig_TT_cm2 * 1e-4) * n_dye_m3
        chi_max = (G_up - kc) / (G_TT + kc)
        tau_T_max_us = (chi_max / 3.5e5) * 1e6  # EG k_isc = 3.5e5 s^-1 (Widengren et al. 1995)
        # Verify f_S0 -> 0+ exactly at chi_max:
        f1_at_max = (G_dn + kc) / (G_up + G_dn*(1.0 + chi_max) - G_TT*chi_max)
        fS0_at_max = 1.0 - (1.0 + chi_max) * f1_at_max
        assert abs(fS0_at_max) < 1e-14
        print(f"  sig_TT={sig_TT_cm2:.0e} cm^2 (Gamma_TT={G_TT:.3e} s^-1): chi_T_max = {chi_max:6.2f} "
              f"(no steady-state BEC in EG for tau_T >= {tau_T_max_us:5.1f} us at k_isc=3.5e5 s^-1; f_S0(chi_max)={fS0_at_max:+.1e})")

    # 5B. Full spatial 3-manifold steady state & full 3*Nr x 3*Nr frozen-T oBdG (eta_out_bare = 1.00)
    print("\n[5B] Full spatial 3-manifold steady state & full 3*Nr x 3*Nr frozen-T oBdG (eta_out_bare = 1.00, N=1e5, wp=2.5 l_ho):")
    print("     Parameters: Widengren et al. (1995) EG/MeOH k_isc, k_T; Dempster et al. (1973) ethanol COT k_q = 7.0e8 M^-1 s^-1")
    print("     (viscosity-scaled by eta_EtOH/eta_EG ~ 1/15 in static EG, conservatively unscaled in lower-viscosity MeOH);")
    print("     Pavlopoulos & Hammond (1974) / Dempster et al. (1973) sig_TT in [1e-17, 5e-17] cm^2.")
    cases_3m = [
        ("ethylene_glycol", 0.0,   2.0e5,  0.0,     "EG no triplets (eta_bare=1.00)"),
        ("ethylene_glycol", 3.5e5, 3.4e5,  3.0e-17, "EG + 3mM COT visc-scaled (tau_T=2.94us)"),
        ("ethylene_glycol", 3.5e5, 2.3e6,  3.0e-17, "EG target flow/quench (tau_T_eff=0.43us)"),
        ("ethylene_glycol", 3.5e5, 2.0e5,  1.0e-17, "EG air-sat (tau_T=5.0us, sig=1e-17)"),
        ("ethylene_glycol", 3.5e5, 2.0e5,  3.0e-17, "EG air-sat (tau_T=5.0us, sig=3e-17)"),
        ("ethylene_glycol", 3.5e5, 2.0e5,  5.0e-17, "EG air-sat (tau_T=5.0us, sig=5e-17)"),
        ("methanol",        3.0e6, 3.5e6,  3.0e-17, "MeOH air-sat (tau_T=0.29us, sig=3e-17)"),
        ("methanol",        3.0e6, 1.05e7, 3.0e-17, "MeOH + 10mM COT (tau_T=0.095us, sig=3e-17)"),
    ]
    for solv, k_isc, k_T, sig_TT, lbl in cases_3m:
        p_fs = _make_3m_params(make_cavity_params(mirror="fused_silica", solvent=solv, N_phot=1e5,
                               Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00), k_isc, k_T, sig_TT)
        p_fs0 = _make_3m_params(make_cavity_params(mirror="fused_silica", solvent=solv, N_phot=1.0,
                                Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00), k_isc, k_T, sig_TT)
        p_sa = _make_3m_params(make_cavity_params(mirror="sapphire", solvent=solv, N_phot=1e5,
                               Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00), k_isc, k_T, sig_TT)
        p_sa0 = _make_3m_params(make_cavity_params(mirror="sapphire", solvent=solv, N_phot=1.0,
                                Gamma_abs=1e11, kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00), k_isc, k_T, sig_TT)

        st_fs = compute_steady_state_3manifold(p_fs, b0); st_fs0 = compute_steady_state_3manifold(p_fs0, b0)
        st_sa = compute_steady_state_3manifold(p_sa, b0); st_sa0 = compute_steady_state_3manifold(p_sa0, b0)

        c1 = p_fs["c1"]
        W_in = (p_fs["omega_p"]/p_fs["Omega"])*p_fs["rho_M"]*st_fs["P_r"]*(1.0 - c1*st_fs["f0"])
        W_fl = p_fs["Phi_F"]*(p_fs["omega_fl"]/p_fs["Omega"])*p_fs["rho_M"]*p_fs["G_par"]*st_fs["f0"]
        W_out = p_fs["eta_out"]*(p_fs["omega0"]/p_fs["Omega"])*p_fs["kappa_c"]*st_fs["n0"]
        fl_err = abs(np.dot(w2d, W_in - W_fl - W_out - st_fs["Q_tot"])) / np.dot(w2d, W_in)
        assert fl_err < 1e-12

        w1_fs, _ = solve_mode_3m_frozen_T(p_fs, st_fs, b1)
        w1_fs0, _ = solve_mode_3m_frozen_T(p_fs0, st_fs0, b1)
        w1_sa, _ = solve_mode_3m_frozen_T(p_sa, st_sa, b1)
        w1_sa0, _ = solve_mode_3m_frozen_T(p_sa0, st_sa0, b1)

        V_sm = eval_smooth_hankel_Vth(p_fs, st_fs, b0)
        V_eff = 0.5 * r**2 + V_sm
        curv0 = 2.0 * (V_eff[2] - V_eff[0]) / (r[2]**2 - r[0]**2)
        r_Vmin = r[np.argmin(V_eff)]
        dT0 = V_sm[0] * HBAR * p_fs["Omega"] / p_fs["alpha_th"]
        kTT_0 = st_fs["kappa_TT"][0] * p_fs["Omega"]
        eta_eff = 1e9 / (1e9 + kTT_0)
        therm_r = 1e11 * (1.0 - st_fs["f0"][0] - st_fs["fT"][0]) / (1e9 + kTT_0)
        dw_fs = w1_fs.real - w1_fs0.real
        dw_sa = w1_sa.real - w1_sa0.real
        g1_fs = -w1_fs.imag; g1_sa = -w1_sa.imag
        stab_str = "STABLE" if (g1_fs > 0 and g1_sa > 0) else "SHB-UNSTABLE(SA)"
        print(f"  {lbl:42s}: fT={st_fs['fT'][0]*100:4.2f}%, kTT/kc={kTT_0/1e9:4.2f}, eta_eff={eta_eff:.3f}, "
              f"G/ktot={therm_r:4.1f}, P0/Pth={st_fs['P0']/st_fs0['P0']:.2f}, dT={dT0:4.2f}K, curv0={curv0:+.2f} (r_min={r_Vmin:.2f}) | "
              f"dw_FS={dw_fs*100:+6.2f}%, dw_SA={dw_sa*100:+6.2f}%, g1_FS={g1_fs:+.5f}, g1_SA={g1_sa:+.5f} [{stab_str}] | FL={fl_err:.1e}")
        if ("no triplets" in lbl) or ("target flow" in lbl) or ("MeOH + 10mM COT" in lbl):
            assert g1_fs > 0 and g1_sa > 0 and curv0 > 0.1
        if ("EG air-sat" in lbl) and ("sig=5e-17" in lbl):
            assert curv0 < 0.0 and g1_sa < 0.0

    # 5C. Time-dependent constant-pump single-pulse survival & photobleaching over 0 -> 200 us
    print("\n[5C] Constant-pump single-pulse survival & photobleaching (0 -> 200 us, fixed Gaussian condensate profile psi0(r)):")
    print("     Initial constant P0 tuned for N=1e5 at t=0+; exponential-integrator f_T update; Phi_bS=1e-6 (Eggeling 1998/2005).")
    psi_g2 = 2.0 * np.exp(-r**2) / (2.0 * np.pi)
    prof_g = np.exp(-r**2 / (2.5**2))
    G_par = 2.5e8

    def run_pulse_case(solv, k_isc, k_T, sig_TT, Phi_bS, Phi_bTn):
        p_sv = make_cavity_params(mirror="fused_silica", solvent=solv, N_phot=1e5, Gamma_abs=1e11,
                                  kappa_c=1e9, c_dye_mM=1.5, wp_over_lho=2.5, eta_out=1.00)
        rhoM_sv = p_sv["rho_M"]
        G_TT_phys = (C_LIGHT / p_sv["n0"]) * (sig_TT * 1e-4) * n_dye_m3

        def find_N_f1(P0_phys, fT, fB, G_TT_v, k_isc_v):
            P_r = P0_phys * prof_g
            avail = np.clip(1.0 - fT - fB, 0.0, 1.0)
            def g_net(N_val):
                n_r = N_val * psi_g2
                f1 = (P_r + (G_dn/rhoM_sv)*n_r) * avail / (P_r + G_par + k_isc_v + ((G_up + G_dn)/rhoM_sv)*n_r)
                gloc = G_up*f1 - G_dn*(avail - f1) - kc - G_TT_v*fT
                return np.dot(w2d, psi_g2 * gloc)
            if g_net(0.0) <= 0.0:
                return 0.0, P_r * avail / (P_r + G_par + k_isc_v)
            N_hi = 1e6
            while g_net(N_hi) > 0:
                N_hi *= 2.0
            N_ss = brentq(g_net, 0.0, N_hi, xtol=1e-2)
            n_r = N_ss * psi_g2
            f1_ss = (P_r + (G_dn/rhoM_sv)*n_r) * avail / (P_r + G_par + k_isc_v + ((G_up + G_dn)/rhoM_sv)*n_r)
            return N_ss, f1_ss

        P0_init = brentq(lambda P0: find_N_f1(P0, np.zeros_like(r), np.zeros_like(r), 0.0, 0.0)[0] - 1e5, 5e5, 5e6)
        fT = np.zeros_like(r); fB = np.zeros_like(r)
        dt = 0.05e-6; n_steps = int(round(200e-6 / dt))
        snaps = {}
        for step in range(n_steps + 1):
            t_us = step * dt * 1e6
            N_cur, f1_cur = find_N_f1(P0_init, fT, fB, G_TT_phys, k_isc)
            for tgt in [0.5, 10.0, 50.0, 200.0]:
                if abs(t_us - tgt) < 1e-6:
                    snaps[tgt] = (N_cur, fT[0], fB[0], G_TT_phys*fT[0]/kc)
            if step == n_steps:
                break
            n_r = N_cur * psi_g2
            k_bT = Phi_bTn * (G_TT_phys / rhoM_sv) * n_r
            k_bS = Phi_bS * G_par
            rT = k_T + k_bT
            eT = np.exp(-rT * dt)
            fT_new = fT * eT + (k_isc * f1_cur / rT) * (1.0 - eT)
            fT_mid = 0.5 * (fT + fT_new)
            fB_new = fB + dt * (k_bS * f1_cur + k_bT * fT_mid)
            fT = np.clip(fT_new, 0.0, 1.0)
            fB = np.clip(fB_new, 0.0, 1.0)
        return P0_init, snaps

    pulse_cases = [
        ("EG air-sat (tau_T=5us, sig=1e-17, Phi_bTn=1e-4)",        "ethylene_glycol", 3.5e5, 2.0e5,  1e-17, 1e-6, 1e-4),
        ("EG air-sat (tau_T=5us, sig=3e-17, Phi_bTn=1e-4)",        "ethylene_glycol", 3.5e5, 2.0e5,  3e-17, 1e-6, 1e-4),
        ("EG air-sat (tau_T=5us, sig=3e-17, Phi_bTn=1e-3)",        "ethylene_glycol", 3.5e5, 2.0e5,  3e-17, 1e-6, 1e-3),
        ("EG + 3mM COT visc-scaled (tau_T=2.94us, sig=3e-17)",     "ethylene_glycol", 3.5e5, 3.4e5,  3e-17, 1e-6, 1e-4),
        ("EG target flow/quench (tau_T_eff=0.43us, sig=3e-17)",    "ethylene_glycol", 3.5e5, 2.3e6,  3e-17, 1e-6, 1e-4),
        ("MeOH + 10mM COT (tau_T=0.095us, sig=3e-17, Phi_bTn=1e-4)","methanol",       3.0e6, 1.05e7, 3e-17, 1e-6, 1e-4),
        ("EG partial deox (tau_T=50us, sig=3e-17, Phi_bTn=1e-4)",  "ethylene_glycol", 3.5e5, 2.0e4,  3e-17, 1e-6, 1e-4),
        ("EG deoxygenated (tau_T=200us, sig=3e-17, Phi_bTn=1e-4)", "ethylene_glycol", 3.5e5, 5.0e3,  3e-17, 1e-6, 1e-4),
    ]
    for lbl, solv, k_isc, k_T, sig_TT, Phi_bS, Phi_bTn in pulse_cases:
        P0_init, snaps = run_pulse_case(solv, k_isc, k_T, sig_TT, Phi_bS, Phi_bTn)
        print(f"  {lbl} [P0_init={P0_init:.4e} s^-1]:")
        for tgt in [0.5, 10.0, 50.0, 200.0]:
            Nc, fTc, fBc, krr = snaps[tgt]
            print(f"    t={tgt:5.1f} us: N={Nc:8.1f} ({100*Nc/1e5:5.1f}%), fT(0)={100*fTc:5.2f}%, fB(0)={100*fBc:6.3f}%, kTT/kc={krr:5.2f}")
        if "target flow" in lbl:
            assert snaps[200.0][0] > 8e4 and snaps[200.0][3] < 0.3
        if "MeOH + 10mM COT" in lbl:
            assert snaps[200.0][0] > 6.5e4 and snaps[200.0][3] < 0.5
        if "deoxygenated" in lbl:
            assert snaps[200.0][0] == 0.0 and snaps[200.0][3] > 50.0
        if "partial deox" in lbl:
            assert snaps[200.0][0] < 2e3 and snaps[200.0][3] > 20.0
        if solv == "ethylene_glycol":
            assert snaps[0.5][0] > 8e4 and snaps[0.5][2] < 1e-4


def main():
    t_start = time.time()
    section1_conservative_and_3d_kernel()
    section2_open_dissipative_integrity()
    bench1_results, hopf_table = section3_spectra_sweeps_and_boundaries()
    section4_response_pde_buildup_and_resolvability(bench1_results, hopf_table)
    section5_triplets_and_bleaching()
    elapsed = time.time() - t_start
    print("\n" + "=" * 80)
    print(f"ALL PC-000399 VERIFICATION CHECKS PASSED SUCCESSFULLY in {elapsed:.2f} s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
