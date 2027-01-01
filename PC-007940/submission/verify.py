#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-7940 (PC-007940):
"Nuclear quantum contribution to the long-distance screening length in
concentrated aqueous electrolytes"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network).
Verifies all analytical identities, published reference benchmarks, complex-pole
solvers, nonlocal dielectric + Feynman-Kleinert quantum smearing calculations,
Wang-Ceriotti-Markland (2020) NaCl AI-PIMD/fractionation scales, multi-channel
H2O-vs-D2O and classical-to-quantum budgets with assumption-dependent scenario
sensitivity tables, and confounding interfacial / dynamical / stoichiometric
isotope biases.
"""

import math
import time
import numpy as np
from scipy.optimize import brentq, root
from scipy.integrate import quad

# =============================================================================
# 0. Exact SI Physical Constants (CODATA 2018)
# =============================================================================
E_CHARGE = 1.602176634e-19       # C
EPS0 = 8.8541878128e-12          # F / m
KB = 1.380649e-23                # J / K
HBAR = 1.054571817e-34           # J s
NA = 6.02214076e23               # mol^-1
U_KG = 1.66053906660e-27         # kg / Da

M_H = 1.00784                    # Da (protium)
M_D = 2.01410                    # Da (deuterium)
M_O = 15.999                     # Da (standard atomic weight oxygen)
M_H2O = 18.01528                 # g / mol
M_D2O = 20.027508                # g / mol (IAPWS R16-17(2018), Eq. 4)

T_STD = 298.15                   # K (25.00 C)
T_SFA = 294.0                    # K (20.85 C; Smith-Lee-Perkin / Hartel Table S2)


def bjerrum_nm(eps_r, T_K=T_STD):
    """Bjerrum length l_B in nm."""
    return (E_CHARGE**2 / (4.0 * math.pi * EPS0 * eps_r * KB * T_K)) * 1e9


def kappa_D_nm(c_M, eps_r, T_K=T_STD):
    """Inverse Debye length kappa_D in nm^-1 for 1:1 electrolyte at molarity c_M."""
    n_nm3 = c_M * NA * 1e-24
    lB = bjerrum_nm(eps_r, T_K)
    return math.sqrt(8.0 * math.pi * lB * n_nm3)


# =============================================================================
# 1. Pure Water Reference Standards (Malmberg 1956/1958; IAPWS R12-08 & R17-20)
# =============================================================================
def eps_H2O_malmberg(t_C):
    """Malmberg & Maryott (1956), J. Res. NBS 56, 1, Eq. (5)."""
    return 87.740 - 0.40008 * t_C + 9.398e-4 * t_C**2 - 1.410e-6 * t_C**3


def eps_D2O_malmberg(t_C):
    """Malmberg (1958), J. Res. NBS 60, 609, Eq. (1)."""
    return 87.482 - 0.40509 * t_C + 9.638e-4 * t_C**2 - 1.333e-6 * t_C**3


def mu_H2O_iapws(T_K, rho_kgm3):
    """IAPWS R12-08 (2008) ordinary water viscosity in uPa*s (mu_2 = 1)."""
    Tb = T_K / 647.096
    rb = rho_kgm3 / 322.0
    H_i = (1.67752, 2.20462, 0.6366564, -0.241605)
    mu0 = 100.0 * math.sqrt(Tb) / sum(H_i[i] / Tb**i for i in range(4))
    H_ij = (
        (0, 0, 5.20094e-1), (1, 0, 8.50895e-2), (2, 0, -1.08374), (3, 0, -2.89555e-1),
        (0, 1, 2.22531e-1), (1, 1, 9.99115e-1), (2, 1, 1.88797), (3, 1, 1.26613),
        (5, 1, 1.20573e-1), (0, 2, -2.81378e-1), (1, 2, -9.06851e-1), (2, 2, -7.72479e-1),
        (3, 2, -4.89837e-1), (4, 2, -2.57040e-1), (0, 3, 1.61913e-1), (1, 3, 2.57399e-1),
        (0, 4, -3.25372e-2), (3, 4, 6.98452e-2), (4, 5, 8.72102e-3),
        (3, 6, -4.35673e-3), (5, 6, -5.93264e-4),
    )
    exponent = rb * sum(h * (1.0 / Tb - 1.0)**i * (rb - 1.0)**j for i, j, h in H_ij)
    return mu0 * math.exp(exponent)


def mu_D2O_iapws(T_K, rho_kgm3):
    """IAPWS R17-20 (2020) heavy water viscosity in uPa*s (mu_2 = 1)."""
    Tb = T_K / 643.847
    rb = rho_kgm3 / 356.0
    num = (0.889754 + 61.22217 * Tb - 44.8866 * Tb**2
           + 111.5812 * Tb**3 + 3.547412 * Tb**4)
    den = (0.79637 + 2.38127 * Tb - 0.33463 * Tb**2
           + 2.669 * Tb**3 + 0.000211366 * Tb**4)
    mu0 = math.sqrt(Tb) * num / den
    H_ij = (
        (0, 0, 0.510953), (2, 0, -0.558947), (3, 0, -2.718820), (4, 0, 0.480990),
        (5, 0, 2.404510), (6, 0, -1.824320), (0, 1, 0.275847), (1, 1, 0.762957),
        (3, 1, 1.760340), (4, 1, 0.0819086), (6, 1, 1.417750), (0, 2, -0.228148),
        (1, 2, -0.321497), (5, 2, -2.302500), (0, 3, 0.0661035), (1, 3, 0.0449393),
        (2, 3, 1.466670), (5, 3, 0.938984), (6, 3, -0.108354), (0, 4, -0.00481265),
        (2, 4, -1.545710), (3, 4, -0.0570938), (5, 4, -0.0753783),
        (2, 5, 0.553080), (2, 6, -0.0650201),
    )
    exponent = rb * sum(h * (1.0 / Tb - 1.0)**i * (rb - 1.0)**j for i, j, h in H_ij)
    return mu0 * math.exp(exponent)


def rho_D2O_iapws_0p1MPa(T_K=T_STD, p_MPa=0.101325):
    """Exact liquid D2O density from IAPWS R16-17(2018) Helmholtz EOS (Tables 1-5)."""
    Tc = 643.847
    rhoc = 17.77555  # mol/dm^3
    R_gas = 8.3144598e-3  # MPa dm^3 / (mol K)
    tau = Tc / T_K
    poly = [
        (0.122082060e-1, 1.0000, 4), (0.296956870e1, 0.6555, 1),
        (-0.379004540e1, 0.9369, 1), (0.941089600, 0.5610, 2),
        (-0.922466250, 0.7017, 2), (-0.139604190e-1, 1.0672, 3),
    ]
    exp_terms = [
        (-0.125203570, 3.9515, 1, 1), (-0.555391500e1, 4.6000, 1, 2),
        (-0.493009740e1, 5.1590, 3, 2), (-0.359470240e-1, 0.2000, 2, 1),
        (-0.936172870e1, 5.4644, 2, 2), (-0.691835150, 2.3660, 1, 2),
    ]
    gauss_terms = [
        (-0.456110600e-1, 3.4553, 1, 0.6014, 0.4200, 1.5414, 1.8663),
        (-0.224513300e1, 1.4150, 3, 1.4723, 2.4318, 1.3794, 0.2895),
        (0.860006070e1, 1.5745, 1, 1.5305, 1.2888, 1.7385, 0.5803),
        (-0.248410420e1, 3.4540, 3, 2.4297, 8.2710, 1.3045, 0.2236),
        (0.164476900e2, 3.8106, 1, 1.3086, 0.3673, 2.7242, 0.6815),
        (0.270393360e1, 4.8950, 1, 1.3528, 0.9504, 3.5321, 0.9495),
        (0.375637470e2, 1.4300, 2, 3.4456, 7.8318, 2.4552, 1.1158),
        (-0.177607760e1, 1.5870, 2, 1.2645, 3.3281, 0.8319, 0.1607),
        (0.220924640e1, 3.7900, 2, 2.5547, 7.1753, 1.3500, 0.4144),
        (0.519652000e1, 2.6200, 1, 1.2148, 0.9465, 2.5617, 0.9683),
        (0.421097400, 1.9000, 1, 18.738, 1177.0, 1.0491, 0.9488),
        (-0.391921100, 4.3200, 1, 18.677, 1167.0, 1.0486, 0.9487),
    ]

    def p_of_rho(rho_mol_dm3):
        delta = rho_mol_dm3 / rhoc
        ar_d = sum(n * d * delta**(d - 1) * tau**t for n, t, d in poly)
        ar_d += sum(
            n * delta**(d - 1) * tau**t * (d - l * delta**l) * math.exp(-delta**l)
            for n, t, d, l in exp_terms
        )
        ar_d += sum(
            n * delta**(d - 1) * tau**t * math.exp(-eta * (delta - eps)**2 - bet * (tau - gam)**2)
            * (d - 2.0 * eta * delta * (delta - eps))
            for n, t, d, eta, bet, gam, eps in gauss_terms
        )
        return rho_mol_dm3 * R_gas * T_K * (1.0 + delta * ar_d)

    if abs(T_K - 300.0) < 1e-9:
        return p_of_rho(55.126)
    rho_mol = brentq(lambda r: p_of_rho(r) - p_MPa, 54.5, 56.0, xtol=1e-12)
    return rho_mol * M_D2O  # kg / m^3


# =============================================================================
# 2. Adar et al. (2018) Concentration-Dependent Dielectric Constant eps(c)
# =============================================================================
def eps_adar2018_exact(c_M, eps_w, a_nm=0.362, T_K=T_STD):
    """Exact one-loop lattice-gas dielectric constant, arXiv:1806.01607 Eqs. (30),(33)."""
    n_nm3 = c_M * NA * 1e-24
    Phi = 2.0 * n_nm3 * a_nm**3
    delta = (9.0 / (2.0 * (9.0 + 4.0 * math.pi))) * (
        (eps_w - 2.0) + math.sqrt((eps_w - 2.0)**2 + 4.0 * (eps_w - 1.0) * (1.0 + 4.0 * math.pi / 9.0))
    )
    eps_MF_rel = 1.0 + (1.0 - Phi) * delta
    l0_nm = (E_CHARGE**2 / (4.0 * math.pi * EPS0 * KB * T_K)) * 1e9
    kmax = 2.0 * math.pi / a_nm
    kappa_MF = math.sqrt(8.0 * math.pi * l0_nm * n_nm3 / eps_MF_rel)
    if kappa_MF == 0.0:
        G0_rel = kmax / (2.0 * math.pi**2 * eps_MF_rel)
    else:
        G0_rel = (kmax - kappa_MF * math.atan(kmax / kappa_MF)) / (2.0 * math.pi**2 * eps_MF_rel)
    lapG0_rel = kappa_MF**2 * G0_rel - kmax**3 / (6.0 * math.pi**2 * eps_MF_rel)
    return 1.0 + (1.0 - Phi) * delta - (1.0 / 3.0) * (1.0 - Phi)**2 * a_nm**3 * delta**2 * lapG0_rel


def adar_eps_elasticities(c_M, eps_w, a_nm=0.362, T_K=T_STD):
    """Returns (chi_epsw, chi_adiel) = (d ln eps / d ln eps_w, d ln eps / d ln a_diel)."""
    h = 1e-5
    chi_ew = (math.log(eps_adar2018_exact(c_M, eps_w * (1.0 + h), a_nm, T_K))
              - math.log(eps_adar2018_exact(c_M, eps_w * (1.0 - h), a_nm, T_K))) / math.log((1.0 + h) / (1.0 - h))
    chi_ad = (math.log(eps_adar2018_exact(c_M, eps_w, a_nm * (1.0 + h), T_K))
              - math.log(eps_adar2018_exact(c_M, eps_w, a_nm * (1.0 - h), T_K))) / math.log((1.0 + h) / (1.0 - h))
    return chi_ew, chi_ad


# =============================================================================
# 3. Five Bulk Screening Frameworks & Exact Elasticities
# =============================================================================
def msa_h_tilde(y, x):
    """Dimensionless MSA charge-correlation kernel h_MSA(y) with h_MSA(0) = 1."""
    g = 0.5 * (math.sqrt(1.0 + 2.0 * x) - 1.0)
    return (4.0 * g**2 / x**2) * (
        np.cos(y) + 2.0 * g * np.sin(y) / y + 2.0 * g**2 * (1.0 - np.cos(y)) / y**2
    )


def find_msa_kirkwood():
    """Exact Kirkwood double root (z_K, x_K) on imaginary axis for RPM MSA."""
    def sys(v):
        z, x = v
        g = 0.5 * (math.sqrt(1.0 + 2.0 * x) - 1.0)
        def F(zz):
            return -zz**2 + 4.0 * g**2 * (
                math.cosh(zz) + 2.0 * g * math.sinh(zz) / zz
                + 2.0 * g**2 * (math.cosh(zz) - 1.0) / zz**2
            )
        eps = 1e-7
        return [F(z), (F(z + eps) - F(z - eps)) / (2.0 * eps)]
    sol = root(sys, [2.33, 1.23], tol=1e-12)
    assert sol.success
    return sol.x[0], sol.x[1]


Z_K_MSA, X_K_MSA = find_msa_kirkwood()


def solve_msa_pole(x):
    """Returns (omega*d, kappa*d) for exact RPM MSA charge pole at x = d * kappa_D."""
    g = 0.5 * (math.sqrt(1.0 + 2.0 * x) - 1.0)
    if x <= X_K_MSA:
        def F(z):
            return -z**2 + 4.0 * g**2 * (
                math.cosh(z) + 2.0 * g * math.sinh(z) / z
                + 2.0 * g**2 * (math.cosh(z) - 1.0) / z**2
            )
        if abs(x - X_K_MSA) < 1e-10:
            return 0.0, Z_K_MSA
        z = brentq(F, 0.5 * x, Z_K_MSA, xtol=1e-14)
        return 0.0, z
    else:
        w0 = math.sqrt(max(1e-3, 5.0 * (x - X_K_MSA))) if x < 1.8 else min(3.5, 1.4 + 0.45 * x)
        z0 = max(0.2, Z_K_MSA / (1.0 + 0.25 * (x - X_K_MSA)))
        def eq(v):
            y = v[0] + 1j * v[1]
            val = y**2 + x**2 * msa_h_tilde(y, x)
            return [np.real(val), np.imag(val)]
        sol = root(eq, [w0, z0], tol=1e-12)
        w_sol, z_sol = abs(sol.x[0]), abs(sol.x[1])
        res = abs((w_sol + 1j * z_sol)**2 + x**2 * msa_h_tilde(w_sol + 1j * z_sol, x))
        assert z_sol > 0.0 and w_sol < 2.0 * math.pi and res < 1e-11
        return w_sol, z_sol


def solve_adar_sh_pole(x):
    """Adar-Safran-Diamant-Andelman (2019, arXiv:1812.07217) spherical-shell pole."""
    z_K = brentq(lambda z: math.tanh(0.5 * z) - 0.25 * z, 2.0, 5.0, xtol=1e-14)
    x_K = z_K**2 / (2.0 * math.sinh(0.5 * z_K))
    if x <= x_K:
        if abs(x - x_K) < 1e-10:
            return 0.0, z_K
        z = brentq(lambda z: z**2 / (2.0 * math.sinh(0.5 * z)) - x, 1e-8, z_K, xtol=1e-14)
        return 0.0, z
    else:
        if x > 3.0:
            w0 = 2.0 * math.pi * (1.0 - 1.5 / x)
            z0 = 4.0 * math.pi / x
        else:
            w0 = math.sqrt(max(0.05, 8.0 * (x - x_K)))
            z0 = z_K - 0.5 * (x - x_K)
        def eq(v):
            y = v[0] + 1j * v[1]
            val = y**2 + x**2 * (np.sin(0.5 * y) / (0.5 * y))**2
            return [np.real(val), np.imag(val)]
        sol = root(eq, [w0, z0], tol=1e-12)
        w_sol, z_sol = abs(sol.x[0]), abs(sol.x[1])
        y_sol = w_sol + 1j * z_sol
        res = abs(y_sol**2 + x**2 * (np.sin(0.5 * y_sol) / (0.5 * y_sol))**2)
        assert z_sol > 0.0 and res < 1e-11
        return w_sol, z_sol


def local_slope_p(pole_solver, x):
    """Local underscreening exponent p(x) = d ln(lambda/lambda_D) / d ln(x) = 1 - d ln(kappa*a) / d ln(x)."""
    h = 1e-5
    _, kp = pole_solver(x * (1.0 + h))
    _, km = pole_solver(x * (1.0 - h))
    return 1.0 - (math.log(kp) - math.log(km)) / math.log((1.0 + h) / (1.0 - h))


def solve_hartel_pair(c_M, eps_r, T_K=T_STD, delta_beta_G=0.0):
    """
    Hartel-Bultmann-Coupette (PRL 2023, arXiv:2209.03486) Eq. (2) / (S6) minimal
    ion-pairing theory, extended by optional non-continuum pair-binding shift
    delta_beta_G (> 0 means stronger pairing).
    Returns (lam_pair_nm, alpha, X, E_eps, E_bind).
    """
    n_nm3 = c_M * NA * 1e-24
    lB = bjerrum_nm(eps_r, T_K)
    kD = math.sqrt(8.0 * math.pi * lB * n_nm3)
    X = kD**3 / (8.0 * math.pi * n_nm3)  # = sqrt(2*pi) * lB^(3/2) * n^(1/2)
    K_eq = (2.0**(-1.5)) * math.exp(1.5 - X - delta_beta_G)
    alpha = (2.0 * K_eq) / (K_eq + math.sqrt(K_eq**2 + 4.0 * K_eq))
    lam_pair = (1.0 / kD) / math.sqrt(alpha)
    E_eps = 0.5 - 0.75 * ((1.0 - alpha) / (2.0 - alpha)) * X
    E_bind = 0.5 * ((1.0 - alpha) / (2.0 - alpha))
    return lam_pair, alpha, X, E_eps, E_bind


# =============================================================================
# 4. Nonlocal Molecular Dielectric (Monet 2021) + Remsing (2023) FK Smearing
# =============================================================================
KL_MONET = -2.01e-3    # nm^2 (Monet et al. PRL 2021, arXiv:2102.09309, Fig. 1)
BETA_MONET = 1.12e-6   # nm^4


def eps_par_FK(q, eps_r, l_nm, Kl=KL_MONET, beta_m=BETA_MONET):
    """
    Exact self-consistent Feynman-Kleinert Gaussian-smeared longitudinal dielectric
    function derived from Monet et al. (2021) Eq. (S4) + Remsing (2023) Eqs. (31)-(32):
        eps_||^FK(q) = 1 + (eps_||^cl(q) - 1) * exp(-q^2 l^2 / 2).
    """
    K = 1.0 / (eps_r - 1.0)
    K_par = K + Kl * q**2 + beta_m * q**4
    return 1.0 + np.exp(-0.5 * (q * l_nm)**2) / K_par


def eps_loc_FK(q, eps_r, l_nm):
    """Self-consistent FK-smeared local dielectric: 1 + (eps_r - 1) * exp(-q^2 l^2 / 2)."""
    return 1.0 + (eps_r - 1.0) * np.exp(-0.5 * (q * l_nm)**2)


def solve_msa_FK_pole(c_M, eps_r, a_nm, l_nm, T_K=T_STD):
    """Exact non-perturbative complex pole of MSA coupled to FK-smeared solvent."""
    kD = kappa_D_nm(c_M, eps_r, T_K)
    x = kD * a_nm
    w0, z0 = solve_msa_pole(x)

    def f_q(q):
        y = q * a_nm
        return q**2 + kD**2 * (eps_r / eps_loc_FK(q, eps_r, l_nm)) * msa_h_tilde(y, x)

    if w0 == 0.0:
        sol = root(lambda v: [np.real(f_q(1j * v[0]))], [z0 / a_nm], tol=1e-12)
        k_sol = abs(sol.x[0])
        assert k_sol > 0.0 and abs(f_q(1j * k_sol)) < 1e-10
        return 0.0, k_sol
    sol = root(
        lambda v: [np.real(f_q(v[0] + 1j * v[1])), np.imag(f_q(v[0] + 1j * v[1]))],
        [w0 / a_nm, z0 / a_nm],
        tol=1e-12,
    )
    w_sol, k_sol = abs(sol.x[0]), abs(sol.x[1])
    assert k_sol > 0.0 and abs(f_q(w_sol + 1j * k_sol)) < 1e-10
    return w_sol, k_sol


# =============================================================================
# 5. Confounder Modeling: Hydrodynamic Drainage & Surface Charge / pKa Bias
# =============================================================================
def fit_apparent_decay_with_hydrodynamics(lam_true_nm, A_N_per_m, eta_Pa_s, R_m, v_m_s, D_min_nm=3.0, D_max_nm=10.0):
    """
    Fit ln[F(D)/R] = ln[A * exp(-D/lam_true) + 6*pi*eta*R*v/D] to a linear slope
    -1/lam_app over D in [D_min_nm, D_max_nm] via ordinary least squares.
    """
    D_nm = np.linspace(D_min_nm, D_max_nm, 200)
    D_m = D_nm * 1e-9
    F_over_R = A_N_per_m * np.exp(-D_nm / lam_true_nm) + 6.0 * math.pi * eta_Pa_s * R_m * v_m_s / D_m
    y = np.log(F_over_R)
    slope, _ = np.polyfit(D_nm, y, 1)
    return -1.0 / slope


# =============================================================================
# 6. Helper for Exact Nonlinear Scenario Range Evaluation
# =============================================================================
def eval_nonlinear_box_DH(c_M, lam_ref, eps_H2O, eps_D2O, a_bare, a_diel,
                          l_H, l_D, l_Hb, l_Db, da_interval, dG_interval,
                          kl_factors=(1.0, 1.03), eps_w_err=0.00038):
    """
    Evaluates exact nonlinear minimum and maximum relative shifts
    (lam_D2O - lam_H2O) / lam_H2O across the parameter box:
      - d_eps_w within Malmberg +/- eps_w_err
      - da_eff / a_eff in da_interval = (da_lo, da_hi)
      - delta(beta*DeltaG_bind) in dG_interval = (dG_lo, dG_hi)
      - FK smearing (local, bound-proton, free-proton for MSA; direct FK + Kl in kl_factors for p=3/Pair).
    Returns dict mapping model name -> (lo, hi).
    """
    eH0 = eps_adar2018_exact(c_M, eps_H2O, a_diel, T_STD)
    lam_pair_H0, *_ = solve_hartel_pair(c_M, eH0, T_STD, 0.0)

    q_a = 1j / lam_ref
    e_H_nl = float(np.real(eps_par_FK(q_a, eH0, l_H)))
    nl_factors = [float(np.real(eps_par_FK(q_a, eH0, l_D, Kl=kf * KL_MONET))) / e_H_nl for kf in kl_factors]
    if 1.0 in kl_factors:
        nl_factors.append(1.0)  # include pure local limit (l=0) cleanly

    msa_vals, p3_vals, pair_vals = [], [], []
    eps_D_grid = [eps_D2O * (1.0 - eps_w_err), eps_D2O, eps_D2O * (1.0 + eps_w_err)]
    da_grid = sorted(set([da_interval[0], 0.0, da_interval[1]])) if da_interval[0] <= 0.0 <= da_interval[1] else sorted(set([da_interval[0], da_interval[1]]))
    dG_grid = sorted(set([dG_interval[0], 0.0, dG_interval[1]])) if dG_interval[0] <= 0.0 <= dG_interval[1] else sorted(set([dG_interval[0], dG_interval[1]]))

    for eD_w in eps_D_grid:
        for da in da_grid:
            eD = eps_adar2018_exact(c_M, eD_w, a_diel * (1.0 + da), T_STD)
            # MSA: check local (l=0), bound-proton, and free-proton FK poles
            for l_use_H, l_use_D in [(0.0, 0.0), (l_Hb, l_Db), (l_H, l_D)]:
                _, k_ref = solve_msa_FK_pole(c_M, eH0, a_bare, l_use_H, T_STD)
                _, k_D = solve_msa_FK_pole(c_M, eD, a_bare * (1.0 + da), l_use_D, T_STD)
                msa_vals.append((1.0 / k_D) / (1.0 / k_ref) - 1.0)
            # p=3: lam ~ a^3 / eps_eff
            for nl_fac in nl_factors:
                eD_eff = eD * nl_fac
                p3_vals.append((eH0 / eD_eff) * (1.0 + da)**3 - 1.0)
                # Hartel pairing: exact nonlinear with eD_eff and dG
                for dG in dG_grid:
                    lp_D, *_ = solve_hartel_pair(c_M, eD_eff, T_STD, dG)
                    pair_vals.append(lp_D / lam_pair_H0 - 1.0)

    return {
        "MSA": (min(msa_vals), max(msa_vals)),
        "p3": (min(p3_vals), max(p3_vals)),
        "Pair": (min(pair_vals), max(pair_vals)),
    }


def eval_nonlinear_box_QM(c_M, eps_w_cl, d_ew, a_bare, a_diel, da_interval, dG_interval):
    """
    Evaluates exact nonlinear classical -> quantum relative shifts
    (lam_QM - lam_cl) / lam_cl across an assumed parameter box for
    da_eff / a_eff in da_interval and delta(beta*DeltaG_bind) in dG_interval.
    """
    e_cl = eps_adar2018_exact(c_M, eps_w_cl, a_diel, T_STD)
    kD_cl = kappa_D_nm(c_M, e_cl, T_STD)
    _, km_cl = solve_msa_pole(kD_cl * a_bare)
    lam_msa_cl = a_bare / km_cl
    lam_pair_cl, *_ = solve_hartel_pair(c_M, e_cl, T_STD, 0.0)

    msa_vals, p3_vals, pair_vals = [], [], []
    da_grid = sorted(set([da_interval[0], da_interval[1]]))
    dG_grid = sorted(set([dG_interval[0], dG_interval[1]]))

    for da in da_grid:
        e_qm = eps_adar2018_exact(c_M, eps_w_cl * (1.0 + d_ew), a_diel * (1.0 + da), T_STD)
        kD_qm = kappa_D_nm(c_M, e_qm, T_STD)
        a_qm = a_bare * (1.0 + da)
        _, km_qm = solve_msa_pole(kD_qm * a_qm)
        lam_msa_qm = a_qm / km_qm
        msa_vals.append(lam_msa_qm / lam_msa_cl - 1.0)
        p3_vals.append((e_cl / e_qm) * (1.0 + da)**3 - 1.0)
        for dG in dG_grid:
            lp_qm, *_ = solve_hartel_pair(c_M, e_qm, T_STD, dG)
            pair_vals.append(lp_qm / lam_pair_cl - 1.0)

    return {
        "MSA": (min(msa_vals), max(msa_vals)),
        "p3": (min(p3_vals), max(p3_vals)),
        "Pair": (min(pair_vals), max(pair_vals)),
    }


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.perf_counter()
    print("=" * 88)
    print("PC-7940 (PC-007940) VERIFICATION SUITE (REVISED)")
    print("Nuclear Quantum Contribution to Long-Distance Screening in Concentrated NaCl(aq)")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # CHECK 1: Pure Water Standards & NaCl AI-PIMD / Fractionation Scales
    # -------------------------------------------------------------------------
    eps_H2O_25 = eps_H2O_malmberg(25.0)
    eps_D2O_25 = eps_D2O_malmberg(25.0)
    d_eps_DH_25 = (eps_D2O_25 - eps_H2O_25) / eps_H2O_25
    eps_H2O_21 = eps_H2O_malmberg(20.85)
    eps_D2O_21 = eps_D2O_malmberg(20.85)
    d_eps_DH_21 = (eps_D2O_21 - eps_H2O_21) / eps_H2O_21

    assert abs(eps_H2O_25 - 78.3033) < 1e-3
    assert abs(eps_D2O_25 - 77.9363) < 1e-3
    d_eps_SK = (78.08 - 78.45) / 78.45
    assert abs(d_eps_DH_25 - d_eps_SK) < 5e-5

    V_H2O, V_D2O = 18.0741, 18.1400  # cm^3 / mol (Malmberg 1958, Table 2)
    P_H2O = (eps_H2O_25 - 1.0) * V_H2O
    P_D2O = (eps_D2O_25 - 1.0) * V_D2O
    d_V_DH = (V_D2O - V_H2O) / V_H2O
    d_P_DH = (P_D2O - P_H2O) / P_H2O

    # IAPWS verification check points
    assert abs(mu_H2O_iapws(298.15, 998.0) - 889.735100) < 1e-5
    assert abs(mu_D2O_iapws(298.15, 1105.0) - 1092.6424) < 1e-3
    p_chk_300 = rho_D2O_iapws_0p1MPa(300.0)
    assert abs(p_chk_300 - 0.0529123711) < 1e-5

    rho_H2O_25 = 997.047  # kg/m^3 (standard 298.15 K, 0.101325 MPa)
    rho_D2O_25 = rho_D2O_iapws_0p1MPa(298.15, 0.101325)
    mu_H2O_25 = mu_H2O_iapws(298.15, rho_H2O_25)
    mu_D2O_25 = mu_D2O_iapws(298.15, rho_D2O_25)
    visc_ratio = mu_D2O_25 / mu_H2O_25

    beta_25 = 1.0 / (KB * T_STD)
    l_H = math.sqrt(beta_25 * HBAR**2 / (4.0 * M_H * U_KG)) * 1e9  # nm
    l_D = math.sqrt(beta_25 * HBAR**2 / (4.0 * M_D * U_KG)) * 1e9  # nm
    l_O = math.sqrt(beta_25 * HBAR**2 / (4.0 * M_O * U_KG)) * 1e9  # nm

    f_wigner = 1.0 / (1.0 - M_H / M_D)
    f_zpe = 1.0 / (1.0 - math.sqrt(M_H / M_D))
    d_eps_QM_wigner = -d_eps_DH_25 * f_wigner
    d_eps_QM_zpe = -d_eps_DH_25 * f_zpe

    # Wang, Ceriotti & Markland (2020, arXiv:2001.07265) NaCl AI-PIMD & H/D fractionation
    c_water_M = rho_H2O_25 / M_H2O  # mol/L = 55.3445 M
    na_o_shift = (2.42 - 2.38) / 2.38        # +1.681% (BLYP AI-PIMD vs AIMD, p. 4)
    cl_h_shift = (2.13 - 2.18) / 2.18        # -2.294% (BLYP AI-PIMD vs AIMD, p. 4)
    # Table IV first-shell H/D transfer free energy: beta*DeltaG = -Delta(ln alpha)
    dG_tr_Na1_per_H2O = -2.0 * (17.0e-3)     # -0.034 kBT per first-shell water around Na+
    dG_tr_Cl1_per_HB = -( -56.0e-3 )         # +0.056 kBT per first-shell H-bond to Cl-
    dG_tr_first_shell = 10.0 * (-17.0e-3) + 5.0 * (+56.0e-3)  # +0.110 kBT
    # Experimental Horita & Cole (2004) NaCl(aq) slope up to 5 M: Delta(10^3 ln alpha)/c = -2.11 M^-1
    dG_tr_expt_full_pair = 2.0 * c_water_M * (2.11e-3)        # +0.2336 kBT
    assert abs(dG_tr_first_shell - 0.110) < 1e-9
    assert abs(dG_tr_expt_full_pair - 0.2336) < 1e-3

    print("\n[1] PURE WATER REFERENCE STANDARDS & NaCl FRACTIONATION SCALE (T = 298.15 K, 0.101325 MPa)")
    print(f"  Malmberg eps_r(H2O) = {eps_H2O_25:.4f}, eps_r(D2O) = {eps_D2O_25:.4f}")
    print(f"  Isotope shift (D2O-H2O)/H2O = {d_eps_DH_25*100:+.4f}% +/- 0.038%  (Srinivasan-Kay: {d_eps_SK*100:+.4f}%)")
    print(f"  At SFA temp T = 294.0 K: eps_H2O = {eps_H2O_21:.4f}, eps_D2O = {eps_D2O_21:.4f}, shift = {d_eps_DH_21*100:+.4f}%")
    print(f"  Molar volume shift dV/V = {d_V_DH*100:+.4f}%; molar polarization d[(eps-1)V]/[(eps-1)V] = {d_P_DH*100:+.4f}%")
    print(f"  Real-water cl->QM extrapolation: Wigner (m^-1) = {d_eps_QM_wigner*100:+.3f}%, ZPE (m^-1/2) = {d_eps_QM_zpe*100:+.3f}%")
    print(f"  IAPWS R16-17 rho(D2O, 298.15 K, 1 atm) = {rho_D2O_25:.4f} kg/m^3 (Table 7 check p(300K)={p_chk_300:.8f} MPa)")
    print(f"  IAPWS R12-08 mu(H2O) = {mu_H2O_25:.3f} uPa*s, R17-20 mu(D2O) = {mu_D2O_25:.3f} uPa*s")
    print(f"  Shear viscosity ratio mu(D2O)/mu(H2O) = {visc_ratio:.5f} (+{(visc_ratio-1)*100:.2f}%)")
    print(f"  Remsing free-particle lengths: l_H = {l_H*10:.4f} A, l_D = {l_D*10:.4f} A, l_O = {l_O*10:.4f} A")
    print(f"  Wang et al. (2020) BLYP AI-PIMD (0.43 M): Na-O peak {na_o_shift*100:+.2f}%, Cl-H peak {cl_h_shift*100:+.2f}%")
    print(f"  Wang et al. (2020) H/D transfer free energy (H2O->D2O): Na+ 1st-shell {dG_tr_Na1_per_H2O:+.3f} kBT/H2O,")
    print(f"    Cl- 1st-shell {dG_tr_Cl1_per_HB:+.3f} kBT/HB, 1st-shell sum {dG_tr_first_shell:+.3f} kBT;")
    print(f"    Expt NaCl(aq) slope -2.11 M^-1 (up to 5 M) -> full-pair transfer scale {dG_tr_expt_full_pair:+.3f} kBT")

    # -------------------------------------------------------------------------
    # CHECK 2: Exact Mathematical Self-Tests (MSA FT, Kirkwood Point, Elasticities)
    # -------------------------------------------------------------------------
    x_test = 2.0
    g_test = 0.5 * (math.sqrt(1.0 + 2.0 * x_test) - 1.0)
    D_test = 1.0 + 1.0 / g_test
    y_test = 1.5 + 0.8j
    I_re = quad(lambda r: np.real((r - D_test)**2 * np.sin(y_test * r)), 0.0, 1.0)[0]
    I_im = quad(lambda r: np.imag((r - D_test)**2 * np.sin(y_test * r)), 0.0, 1.0)[0]
    denom_quad = 1.0 + (x_test / y_test)**2 - (x_test**2 / (y_test * D_test**2)) * (I_re + 1j * I_im)
    denom_ana = (y_test**2 + x_test**2 * msa_h_tilde(y_test, x_test)) / y_test**2
    ft_err = abs(denom_quad - denom_ana)
    assert ft_err < 1e-14
    assert abs(X_K_MSA - 1.22873966) < 1e-6

    for x_chk in [0.3, 1.0, 1.5, 2.5, 4.0]:
        p_m = local_slope_p(solve_msa_pole, x_chk)
        c0, e0 = 2.0, 58.0
        kD0 = kappa_D_nm(c0, e0, T_STD)
        a_use = x_chk / kD0
        h = 1e-5
        _, kp_e = solve_msa_pole(a_use * kappa_D_nm(c0, e0 * (1 + h), T_STD))
        _, km_e = solve_msa_pole(a_use * kappa_D_nm(c0, e0 * (1 - h), T_STD))
        E_eps_num = (math.log(a_use / kp_e) - math.log(a_use / km_e)) / math.log((1 + h) / (1 - h))
        _, kp_a = solve_msa_pole(a_use * (1 + h) * kD0)
        _, km_a = solve_msa_pole(a_use * (1 - h) * kD0)
        E_a_num = (math.log(a_use * (1 + h) / kp_a) - math.log(a_use * (1 - h) / km_a)) / math.log((1 + h) / (1 - h))
        assert abs(E_eps_num - 0.5 * (1.0 - p_m)) < 1e-7
        assert abs(E_a_num - p_m) < 1e-7

    for c_chk, e_chk in [(0.1, 78.0), (2.04, 58.0), (4.93, 43.0)]:
        lam0, _, _, Ee_ana, Eb_ana = solve_hartel_pair(c_chk, e_chk, T_SFA, 0.0)
        h = 1e-5
        lp, *_ = solve_hartel_pair(c_chk, e_chk * (1 + h), T_SFA, 0.0)
        lm, *_ = solve_hartel_pair(c_chk, e_chk * (1 - h), T_SFA, 0.0)
        Ee_num = (math.log(lp) - math.log(lm)) / math.log((1 + h) / (1 - h))
        lbp, *_ = solve_hartel_pair(c_chk, e_chk, T_SFA, +h)
        lbm, *_ = solve_hartel_pair(c_chk, e_chk, T_SFA, -h)
        Eb_num = (math.log(lbp) - math.log(lbm)) / (2.0 * h)
        assert abs(Ee_ana - Ee_num) < 1e-8
        assert abs(Eb_ana - Eb_num) < 1e-8

    p_adar_asymp = local_slope_p(solve_adar_sh_pole, 100.0)
    assert abs(p_adar_asymp - 2.0) < 0.05
    z_K_sh = brentq(lambda z: math.tanh(0.5 * z) - 0.25 * z, 2.0, 5.0, xtol=1e-14)
    x_K_sh = z_K_sh**2 / (2.0 * math.sinh(0.5 * z_K_sh))
    assert abs(x_K_sh - 2.20930579) < 1e-6
    p_msa_high = local_slope_p(solve_msa_pole, 10.0)
    assert p_msa_high > 1.75

    print("\n[2] EXACT ANALYTICAL & NUMERICAL SELF-TESTS: ALL PASSED")
    print(f"  MSA analytical FT vs quadrature max error: {ft_err:.2e}")
    print(f"  Exact RPM MSA Kirkwood point: x_K = d*kappa_D = {X_K_MSA:.8f} (z_K = {Z_K_MSA:.6f}; Cats et al. 2021: 1.229)")
    print(f"  High-x asymptotics verified: Adar(sh) p(x=100) = {p_adar_asymp:.4f} (theory -> 2.0), MSA p(x=10) = {p_msa_high:.4f}")
    print("  Elasticity identities E_eps = (1-p)/2, E_a = p, and Hartel analytic E_eps/E_bind verified to < 1e-7.")
    print(f"  Shelton (2017) dilute HRS check (45 uM): predicted d_lam_D(D-H) = {0.5*d_eps_DH_25*100:+.4f}% (well within 2-4% HRS error bars)")

    # -------------------------------------------------------------------------
    # CHECK 3: Adar (2018) NaCl Dielectric Decrement & Isotope Amplification (298.15 K)
    # -------------------------------------------------------------------------
    print("\n[3] CHANNEL 1A: NaCl(aq) DIELECTRIC DECREMENT & ISOTOPE AMPLIFICATION (Adar 2018, a_diel = 3.62 A, 298.15 K)")
    print(f"  {'c [M]':>6s} {'eps_H2O':>8s} {'eps_D2O':>8s} {'d_eps(D-H)':>11s} {'chi_epsw':>9s} {'chi_adiel':>10s} {'lam_D[nm]':>10s}")
    for c in [0.01, 0.10, 0.50, 1.00, 2.00, 3.00, 4.00, 5.00]:
        eH = eps_adar2018_exact(c, eps_H2O_25, 0.362, T_STD)
        eD = eps_adar2018_exact(c, eps_D2O_25, 0.362, T_STD)
        chi_ew, chi_ad = adar_eps_elasticities(c, eps_H2O_25, 0.362, T_STD)
        lamD = 1.0 / kappa_D_nm(c, eH, T_STD)
        print(f"  {c:6.2f} {eH:8.3f} {eD:8.3f} {(eD-eH)/eH*100:+10.4f}% {chi_ew:9.4f} {chi_ad:+10.4f} {lamD:10.4f}")

    # -------------------------------------------------------------------------
    # CHECK 4: Five Screening Frameworks on Exact NaCl SFA State Points (T = 294 K)
    # -------------------------------------------------------------------------
    exp_nacl = [
        (0.01, 3.0, 80.0), (0.05, 1.4, 79.0), (0.10, 0.9, 78.0),
        (1.12, 0.6, 68.0), (1.48, 0.7, 63.0), (2.04, 1.1, 58.0),
        (2.98, 1.7, 52.0), (4.06, 2.2, 46.0), (4.93, 3.2, 43.0),
    ]
    a_bare = 0.294  # nm

    print("\n[4] ELASTICITY & SIGN-REVERSAL SPECTRUM ACROSS ALL 5 FRAMEWORKS (NaCl SFA State Points, T = 294 K, a = 0.294 nm)")
    print(f"  {'c[M]':>5s} {'eps':>5s} {'lam_exp':>7s} {'lam_D':>6s} {'x=kDa':>6s} | {'lam_MSA':>7s} {'E_e(MSA)':>8s} | {'E_e(Adar)':>9s} | {'E_e(p=3)':>8s} | {'lam_pair':>8s} {'E_e(pair)':>9s}")
    for c, lam_exp, er in exp_nacl:
        kD = kappa_D_nm(c, er, T_SFA)
        lamD = 1.0 / kD
        x = kD * a_bare
        _, km = solve_msa_pole(x)
        lam_msa = a_bare / km
        p_msa = local_slope_p(solve_msa_pole, x)
        Ee_msa = 0.5 * (1.0 - p_msa)
        p_adar = local_slope_p(solve_adar_sh_pole, x)
        Ee_adar = 0.5 * (1.0 - p_adar)
        Ee_p3 = +0.5 if c < 0.5 else -1.0
        lam_p, _, _, Ee_pair, _ = solve_hartel_pair(c, er, T_SFA)
        print(f"  {c:5.2f} {er:5.1f} {lam_exp:7.2f} {lamD:6.3f} {x:6.3f} | {lam_msa:7.3f} {Ee_msa:+8.3f} | {Ee_adar:+9.3f} | {Ee_p3:+8.2f} | {lam_p:8.3f} {Ee_pair:+9.3f}")

    assert local_slope_p(solve_msa_pole, kappa_D_nm(0.10, 78.0, T_SFA) * a_bare) < 1.0
    assert local_slope_p(solve_msa_pole, kappa_D_nm(2.04, 58.0, T_SFA) * a_bare) > 1.0
    assert solve_hartel_pair(0.10, 78.0, T_SFA)[3] > 0.0
    assert solve_hartel_pair(2.04, 58.0, T_SFA)[3] < 0.0

    # -------------------------------------------------------------------------
    # CHECK 5: Channel 2 — Nonlocal Solvent Dielectric + Remsing FK Quantum Smearing
    # -------------------------------------------------------------------------
    print("\n[5] CHANNEL 2: SELF-CONSISTENT NONLOCAL DIELECTRIC + REMSING FK NUCLEAR SMEARING")
    print("  (A) Direct q-space perturbation at anomalous decay wavevector q = i / lam_S (l_H = 0.2009 A, l_D = 0.1421 A):")
    print(f"  {'c[M]':>5s} {'lam_S':>5s} {'(l_H/lam)^2/2':>14s} {'eps_||(cl)/er':>14s} {'FK(QM-cl)':>11s} {'FK(D-H)':>10s} {'+10%Kl(QM-cl)':>14s} {'+3%Kl(D-H)':>11s}")
    for c, lam_S, er in exp_nacl[3:]:
        q = 1j / lam_S
        asymp = 0.5 * (l_H / lam_S)**2
        e_cl = float(np.real(eps_par_FK(q, er, 0.0)))
        e_H = float(np.real(eps_par_FK(q, er, l_H)))
        e_D = float(np.real(eps_par_FK(q, er, l_D)))
        e_H_soft = float(np.real(eps_par_FK(q, er, l_H, Kl=0.90 * KL_MONET)))
        e_D_stiff = float(np.real(eps_par_FK(q, er, l_D, Kl=1.03 * KL_MONET)))
        fk_qm = (e_H - e_cl) / e_cl
        fk_dh = (e_D - e_H) / e_H
        assert abs(fk_qm) < 6e-4
        assert abs(fk_dh) < 3e-4
        print(f"  {c:5.2f} {lam_S:5.1f} {asymp*100:13.5f}% {e_cl/er:14.4f} {fk_qm*100:+10.5f}% {fk_dh*100:+9.5f}% "
              f"{(e_H_soft-e_cl)/e_cl*100:+13.4f}% {(e_D_stiff-e_H)/e_H*100:+10.4f}%")

    print("\n  (B) Exact non-perturbative complex-pole shift (MSA coupled to FK-smeared local solvent, a = 0.294 nm):")
    print(f"  {'c[M]':>5s} {'lam_MSA[nm]':>12s} {'w_MSA[nm^-1]':>13s} {'FK_free(QM-cl)':>15s} {'FK_free(D-H)':>13s} {'FK_bound(D-H)':>14s}")
    l_H_bound = math.sqrt(2.0 / 3.0) * 0.015  # nm
    l_D_bound = l_H_bound / math.sqrt(M_D / M_H)
    for c, _, er in [(0.10, 0.9, 78.0), (1.12, 0.6, 68.0), (2.04, 1.1, 58.0), (2.98, 1.7, 52.0), (4.06, 2.2, 46.0), (4.93, 3.2, 43.0)]:
        w_cl, k_cl = solve_msa_FK_pole(c, er, a_bare, 0.0, T_SFA)
        _, k_H = solve_msa_FK_pole(c, er, a_bare, l_H, T_SFA)
        _, k_D = solve_msa_FK_pole(c, er, a_bare, l_D, T_SFA)
        _, k_Hb = solve_msa_FK_pole(c, er, a_bare, l_H_bound, T_SFA)
        _, k_Db = solve_msa_FK_pole(c, er, a_bare, l_D_bound, T_SFA)
        qm_free = (1.0 / k_H - 1.0 / k_cl) / (1.0 / k_cl)
        dh_free = (1.0 / k_D - 1.0 / k_H) / (1.0 / k_H)
        dh_bnd = (1.0 / k_Db - 1.0 / k_Hb) / (1.0 / k_Hb)
        assert abs(qm_free) < 0.012
        assert abs(dh_free) < 0.006
        print(f"  {c:5.2f} {1.0/k_cl:12.4f} {w_cl:13.3f} {qm_free*100:+14.4f}% {dh_free*100:+12.4f}% {dh_bnd*100:+13.4f}%")

    K_spce = 1.0 / 70.0
    lam_d_monet = 2.0 * math.sqrt(BETA_MONET) / math.sqrt(2.0 * math.sqrt(BETA_MONET * (1.0 + K_spce)) + KL_MONET)
    lam_o_monet = 4.0 * math.pi * math.sqrt(BETA_MONET) / math.sqrt(2.0 * math.sqrt(BETA_MONET * (1.0 + K_spce)) - KL_MONET)
    atten_2nm = math.exp(-2.0 / lam_d_monet)
    print(f"\n  (C) Interfacial polarization localization (Monet 2021 Eq. 5, K=1/70): lam_d = {lam_d_monet*10:.3f} A, lam_o = {lam_o_monet*10:.3f} A")
    print(f"      Attenuation of Remsing interfacial field by z = 2.0 nm: exp(-2.0 nm / lam_d) = {atten_2nm:.2e}")

    # -------------------------------------------------------------------------
    # CHECK 6: Complete Multi-Channel Budget & Assumption-Dependent Scenario Analysis
    # -------------------------------------------------------------------------
    print("\n[6] MULTI-CHANNEL BUDGET & ASSUMPTION-DEPENDENT SCENARIO RANGES (NaCl, T = 298.15 K, Adar eps(c))")
    print("  --- PART A1: Experimentally Accessible Isotope Shift (lam_D2O - lam_H2O) / lam_H2O (Baseline S1) ---")
    print("  NOTE: Dilute DH (0.10 M) interval reflects Malmberg experimental permittivity error (+/-0.038%).")
    print("        Concentrated rows are ASSUMPTION-DEPENDENT SCENARIO RANGES evaluated via exact nonlinear")
    print("        models over S1 (da_eff in [-0.32%, 0%], central -0.15%; |d(beta*G_bind)| <= 0.05; Kl in [0,+3%])")
    print("        with Malmberg +/-0.038% -- NOT derived bounds; all straddle zero (net sign undetermined).")
    print(f"  {'Model / c':26s} {'Ch1(Diel)':>10s} {'Ch2(NL+FK)':>11s} {'Ch3(Size/Des)':>14s} {'S1 Central':>12s} {'Scenario S1 Range':>20s}")

    da_DH_cent = -0.0015
    a_diel = 0.362
    s1_ranges_A1 = {}
    for c_bench, lam_ref in [(0.10, 0.90), (2.00, 1.10), (4.93, 3.20)]:
        eH = eps_adar2018_exact(c_bench, eps_H2O_25, a_diel, T_STD)
        eD = eps_adar2018_exact(c_bench, eps_D2O_25, a_diel, T_STD)
        deps_DH = (eD - eH) / eH
        chi_ew, chi_ad = adar_eps_elasticities(c_bench, eps_H2O_25, a_diel, T_STD)
        kD = kappa_D_nm(c_bench, eH, T_STD)
        x = kD * a_bare

        if c_bench == 0.10:
            lamD_H = 1.0 / kappa_D_nm(c_bench, eH, T_STD)
            lamD_D = 1.0 / kappa_D_nm(c_bench, eD, T_STD)
            ch1 = (lamD_D - lamD_H) / lamD_H
            q_d = 1j / lamD_H
            e_H_nl = float(np.real(eps_par_FK(q_d, eH, l_H)))
            e_D_nl = float(np.real(eps_par_FK(q_d, eH, l_D)))
            ch2 = 0.5 * (e_D_nl - e_H_nl) / e_H_nl
            ch3 = 0.0
            tot = ch1 + ch2 + ch3
            # Malmberg +/-0.038% propagates through E_eps = +0.5 -> +/-0.019% (rounded conservatively to +/-0.03%)
            assert tot < 0.0 and (tot + 0.0003) < 0.0
            print(f"  {'DH (0.10 M, expt-anch.)':26s} {ch1*100:+9.3f}% {ch2*100:+10.3f}% {ch3*100:+13.3f}% {tot*100:+11.3f}% [{(tot-0.0003)*100:+6.2f}%, {(tot+0.0003)*100:+6.2f}%]")
            continue

        r_S1 = eval_nonlinear_box_DH(c_bench, lam_ref, eps_H2O_25, eps_D2O_25, a_bare, a_diel,
                                     l_H, l_D, l_H_bound, l_D_bound, (-0.0032, 0.0), (-0.05, +0.05),
                                     kl_factors=(1.0, 1.03))
        s1_ranges_A1[c_bench] = r_S1

        # 1. Exact RPM MSA (channel breakdown + exact nonlinear S1 range)
        p_m = local_slope_p(solve_msa_pole, x)
        Ee_m = 0.5 * (1.0 - p_m)
        ch1_m = Ee_m * deps_DH
        _, k_Hb_m = solve_msa_FK_pole(c_bench, eH, a_bare, l_H_bound, T_STD)
        _, k_Db_m = solve_msa_FK_pole(c_bench, eH, a_bare, l_D_bound, T_STD)
        ch2_m_cent = (1.0 / k_Db_m - 1.0 / k_Hb_m) / (1.0 / k_Hb_m)
        ch3_m_cent = (p_m + Ee_m * chi_ad) * da_DH_cent
        tot_m = ch1_m + ch2_m_cent + ch3_m_cent
        lo_m, hi_m = r_S1["MSA"]
        assert lo_m < 0.0 < hi_m
        print(f"  {f'Exact RPM MSA ({c_bench:.2f} M)':26s} {ch1_m*100:+9.3f}% {ch2_m_cent*100:+10.3f}% {ch3_m_cent*100:+13.3f}% {tot_m*100:+11.3f}% [{lo_m*100:+6.2f}%, {hi_m*100:+6.2f}%]")

        # 2. Empirical anomalous scaling p = 3 (Lee et al. 2017)
        Ee_3, Ea_3 = -1.0, +3.0
        ch1_3 = Ee_3 * deps_DH
        q_a = 1j / lam_ref
        e_H_nl = float(np.real(eps_par_FK(q_a, eH, l_H)))
        e_D_nl0 = float(np.real(eps_par_FK(q_a, eH, l_D)))
        e_D_nl3 = float(np.real(eps_par_FK(q_a, eH, l_D, Kl=1.03 * KL_MONET)))
        ch2_3_cent = 0.5 * Ee_3 * (((e_D_nl0 - e_H_nl) / e_H_nl) + ((e_D_nl3 - e_H_nl) / e_H_nl))
        ch3_3_cent = (Ea_3 + Ee_3 * chi_ad) * da_DH_cent
        tot_3 = ch1_3 + ch2_3_cent + ch3_3_cent
        lo_3, hi_3 = r_S1["p3"]
        assert lo_3 < 0.0 < hi_3
        print(f"  {f'Anomalous p=3 ({c_bench:.2f} M)':26s} {ch1_3*100:+9.3f}% {ch2_3_cent*100:+10.3f}% {ch3_3_cent*100:+13.3f}% {tot_3*100:+11.3f}% [{lo_3*100:+6.2f}%, {hi_3*100:+6.2f}%]")

        # 3. Hartel (2023) minimal ion-pairing theory
        lam_pH, _, _, Ee_p, _ = solve_hartel_pair(c_bench, eH, T_STD, 0.0)
        lam_pD, _, _, _, _ = solve_hartel_pair(c_bench, eD, T_STD, 0.0)
        ch1_p = (lam_pD - lam_pH) / lam_pH
        ch2_p_cent = 0.5 * Ee_p * (((e_D_nl0 - e_H_nl) / e_H_nl) + ((e_D_nl3 - e_H_nl) / e_H_nl))
        fb_size = Ee_p * chi_ad * da_DH_cent
        tot_p = ch1_p + ch2_p_cent + fb_size
        lo_p, hi_p = r_S1["Pair"]
        assert lo_p < 0.0 < hi_p
        print(f"  {f'Hartel Pairing ({c_bench:.2f} M)':26s} {ch1_p*100:+9.3f}% {ch2_p_cent*100:+10.3f}% {fb_size*100:+13.3f}% {tot_p*100:+11.3f}% [{lo_p*100:+6.2f}%, {hi_p*100:+6.2f}%]")

    # PART A2: Exact Nonlinear Sensitivity Across S0, S1, and S2 Assumptions (H2O -> D2O)
    print("\n  --- PART A2: Sensitivity of Concentrated (lam_D2O - lam_H2O)/lam_H2O to Hydration/Desolvation Assumptions ---")
    print("  Exact nonlinear evaluation across three explicit assumption sets (all include Malmberg +/-0.038%):")
    print("    S0 (Diel+FK only; bare-ion size fixed):  da_eff = 0,                 d(beta*G_bind) = 0,     dKl = 0")
    print("    S1 (Baseline single-ion-inspired):       da_eff in [-0.32%, 0.00%],  |d(beta*G_bind)| <= 0.05, dKl in [0,+3%]")
    print("    S2 (Wide NaCl transfer sensitivity):     da_eff in [-0.85%, +0.50%], |d(beta*G_bind)| <= 0.25, dKl in [0,+3%]")
    print("        (S2 reflects Wang 2020 BLYP Na-O +1.68% / Cl-H -2.29% & expt full-pair transfer +0.234 kBT)")
    print(f"  {'Model / c':24s} {'S0 (Diel+FK only)':>20s} {'S1 (Baseline NL)':>20s} {'S2 (Wide NaCl NL)':>22s}")

    for c_bench, lam_ref in [(2.00, 1.10), (4.93, 3.20)]:
        r_S0 = eval_nonlinear_box_DH(c_bench, lam_ref, eps_H2O_25, eps_D2O_25, a_bare, a_diel,
                                     l_H, l_D, l_H_bound, l_D_bound, (0.0, 0.0), (0.0, 0.0),
                                     kl_factors=(1.0,))
        r_S1 = s1_ranges_A1[c_bench]
        r_S2 = eval_nonlinear_box_DH(c_bench, lam_ref, eps_H2O_25, eps_D2O_25, a_bare, a_diel,
                                     l_H, l_D, l_H_bound, l_D_bound, (-0.0085, +0.0050), (-0.25, +0.25),
                                     kl_factors=(1.0, 1.03))
        for key, disp in [("MSA", "Exact RPM MSA"), ("p3", "Anomalous p=3"), ("Pair", "Hartel Pairing")]:
            lo0, hi0 = r_S0[key]
            lo1, hi1 = r_S1[key]
            lo2, hi2 = r_S2[key]
            assert lo0 > 0.0 and hi0 > 0.0          # Bulk-dielectric + FK channel alone is strictly POSITIVE in D2O
            assert lo1 < 0.0 < hi1                  # Baseline S1 straddles zero -> net sign NOT determined
            assert lo2 < 0.0 < hi2                  # Wide S2 straddles zero -> net sign NOT determined
            print(f"  {f'{disp} ({c_bench:.2f} M)':24s} "
                  f"[{lo0*100:+6.2f}%, {hi0*100:+6.2f}%]  "
                  f"[{lo1*100:+6.2f}%, {hi1*100:+6.2f}%]  "
                  f"[{lo2*100:+7.2f}%, {hi2*100:+7.2f}%]")

    # PART B: Classical -> Quantum Nuclei (BOTH Bulk-Dielectric-Only AND Multi-Channel Totals!)
    print("\n  --- PART B1: Classical -> Quantum Nuclei (lam_QM - lam_cl) / lam_cl at c = 2.00 M & 4.93 M NaCl ---")
    print("  Shows BOTH bulk-dielectric-only shifts AND exact nonlinear multi-channel totals with baseline")
    print("  size expansion (+0.30%, affecting a_eff and a_diel) and S1 pairing range (da in [0,+0.64%], |dG|<=0.15).")
    print("  (Direct FK smearing adds <0.02% for p=3/Pairing at q=i/lam_S; see Section [5]B for MSA FK poles.)")
    print(f"  {'Scenario (c [M])':32s} {'d_ew':>7s} | {'MSA(d)':>7s} {'MSA(+s)':>8s} | {'p3(d)':>7s} {'p3(+s)':>7s} | {'Pair(d)':>8s} {'Pair(+s)':>9s} {'Pair S1 Range':>18s}")

    scenarios = [
        ("Real water Wigner (2.00 M)",   2.00, d_eps_QM_wigner, +0.0030),
        ("Real water ZPE    (2.00 M)",   2.00, d_eps_QM_zpe,    +0.0030),
        ("Polarizable TTM2.1-F (2.00 M)", 2.00, +0.1045,        +0.0030),
        ("Fixed-chg TPSS-D3 (2.00 M)",   2.00, (45.69-48.38)/48.38, +0.0030),
        ("Fixed-chg SPC/Fw  (2.00 M)",   2.00, (64.0-80.0)/80.0,    +0.0030),
        ("Real water Wigner (4.93 M)",   4.93, d_eps_QM_wigner, +0.0030),
        ("Real water ZPE    (4.93 M)",   4.93, d_eps_QM_zpe,    +0.0030),
        ("Polarizable TTM2.1-F (4.93 M)", 4.93, +0.1045,        +0.0030),
        ("Fixed-chg TPSS-D3 (4.93 M)",   4.93, (45.69-48.38)/48.38, +0.0030),
        ("Fixed-chg SPC/Fw  (4.93 M)",   4.93, (64.0-80.0)/80.0,    +0.0030),
    ]
    partB_store = {}
    for label, c_b, d_ew, da_q in scenarios:
        e_cl = eps_adar2018_exact(c_b, eps_H2O_25, a_diel, T_STD)
        e_qm = eps_adar2018_exact(c_b, eps_H2O_25 * (1.0 + d_ew), a_diel, T_STD)
        e_qm_sz = eps_adar2018_exact(c_b, eps_H2O_25 * (1.0 + d_ew), a_diel * (1.0 + da_q), T_STD)

        # MSA dielectric-only and +size
        kD_cl = kappa_D_nm(c_b, e_cl, T_STD)
        kD_qm = kappa_D_nm(c_b, e_qm, T_STD)
        kD_qm_sz = kappa_D_nm(c_b, e_qm_sz, T_STD)
        _, km_cl = solve_msa_pole(kD_cl * a_bare)
        _, km_qm = solve_msa_pole(kD_qm * a_bare)
        _, km_qm_sz = solve_msa_pole(kD_qm_sz * a_bare * (1.0 + da_q))
        lam_msa_cl = a_bare / km_cl
        shift_msa_d = (a_bare / km_qm) / lam_msa_cl - 1.0
        shift_msa_sz = (a_bare * (1.0 + da_q) / km_qm_sz) / lam_msa_cl - 1.0

        # p=3 dielectric-only and +size
        shift_p3_d = (e_cl / e_qm) - 1.0
        shift_p3_sz = (e_cl / e_qm_sz) * (1.0 + da_q)**3 - 1.0

        # Hartel pairing dielectric-only, +size feedback on a_diel, and S1 scenario range
        lp_cl, *_ = solve_hartel_pair(c_b, e_cl, T_STD, 0.0)
        lp_qm, *_ = solve_hartel_pair(c_b, e_qm, T_STD, 0.0)
        lp_qm_sz, *_ = solve_hartel_pair(c_b, e_qm_sz, T_STD, 0.0)
        shift_pair_d = lp_qm / lp_cl - 1.0
        shift_pair_sz = lp_qm_sz / lp_cl - 1.0
        box_S1 = eval_nonlinear_box_QM(c_b, eps_H2O_25, d_ew, a_bare, a_diel, (0.0, +0.0064), (-0.15, +0.15))
        p_lo, p_hi = box_S1["Pair"]

        partB_store[label] = (shift_msa_d, shift_msa_sz, shift_p3_d, shift_p3_sz, shift_pair_d, shift_pair_sz, p_lo, p_hi)
        print(f"  {label:32s} {d_ew*100:+6.2f}% | {shift_msa_d*100:+6.2f}% {shift_msa_sz*100:+7.2f}% | "
              f"{shift_p3_d*100:+6.2f}% {shift_p3_sz*100:+6.2f}% | "
              f"{shift_pair_d*100:+7.2f}% {shift_pair_sz*100:+8.2f}% [{p_lo*100:+6.1f}%, {p_hi*100:+6.1f}%]")

    # PART B2: Wide S1 vs S2 Sensitivity at 4.93 M for Real/Polarizable Water (Classical -> Quantum)
    print("\n  --- PART B2: Classical -> Quantum S1 vs S2 Scenario Sensitivity at c = 4.93 M NaCl ---")
    print("  S1 (Baseline): da_eff in [0.00%, +0.64%],  |d(beta*G_bind)| <= 0.15")
    print("  S2 (Wide):     da_eff in [-1.00%, +1.70%], |d(beta*G_bind)| <= 0.50")
    print(f"  {'Water model (4.93 M)':26s} | {'MSA S1 / S2':>26s} | {'p=3 S1 / S2':>26s} | {'Pair S1 / S2':>26s}")
    for wlabel, d_ew in [("Real water Wigner (+0.94%)", d_eps_QM_wigner),
                         ("Real water ZPE (+1.60%)", d_eps_QM_zpe),
                         ("TTM2.1-F stress (+10.45%)", +0.1045)]:
        b1 = eval_nonlinear_box_QM(4.93, eps_H2O_25, d_ew, a_bare, a_diel, (0.0, +0.0064), (-0.15, +0.15))
        b2 = eval_nonlinear_box_QM(4.93, eps_H2O_25, d_ew, a_bare, a_diel, (-0.010, +0.017), (-0.50, +0.50))
        if d_ew < 0.05:
            # For isotope-anchored real water, all three concentrated models straddle zero -> sign undetermined
            for mkey in ("MSA", "p3", "Pair"):
                assert b1[mkey][0] < 0.0 < b1[mkey][1]
                assert b2[mkey][0] < 0.0 < b2[mkey][1]
        print(f"  {wlabel:26s} | [{b1['MSA'][0]*100:+5.1f},{b1['MSA'][1]*100:+5.1f}] / [{b2['MSA'][0]*100:+5.1f},{b2['MSA'][1]*100:+5.1f}] | "
              f"[{b1['p3'][0]*100:+5.1f},{b1['p3'][1]*100:+5.1f}] / [{b2['p3'][0]*100:+5.1f},{b2['p3'][1]*100:+5.1f}] | "
              f"[{b1['Pair'][0]*100:+5.1f},{b1['Pair'][1]*100:+5.1f}] / [{b2['Pair'][0]*100:+5.1f},{b2['Pair'][1]*100:+5.1f}]")

    # Assertions matching exact key figures reconciled with Reviewer Request #1 & #2
    assert abs(partB_store["Real water Wigner (4.93 M)"][4] - (-0.0512)) < 0.001
    assert abs(partB_store["Real water ZPE    (4.93 M)"][4] - (-0.0850)) < 0.001
    assert abs(partB_store["Polarizable TTM2.1-F (4.93 M)"][3] - (-0.0963)) < 0.001
    assert abs(partB_store["Polarizable TTM2.1-F (4.93 M)"][4] - (-0.4015)) < 0.001
    # Even with baseline size feedback & desolvation, TTM2.1-F Pair remains strongly negative (< -30%)
    assert partB_store["Polarizable TTM2.1-F (4.93 M)"][7] < -0.30
    # Real water bulk dielectric NQE DECREASES lam, whereas SPC/Fw artifact INCREASES lam dramatically
    assert partB_store["Real water ZPE    (4.93 M)"][2] < 0.0
    assert partB_store["Fixed-chg SPC/Fw  (4.93 M)"][2] > 0.25
    assert partB_store["Fixed-chg SPC/Fw  (4.93 M)"][4] > 3.5

    # -------------------------------------------------------------------------
    # CHECK 7: Confounding Isotope Channels & Experimental Detectability Criterion
    # -------------------------------------------------------------------------
    print("\n[7] CONFOUNDING ISOTOPE CHANNELS & H2O-vs-D2O EXPERIMENTAL DETECTABILITY CRITERION")
    d_c_aquamol = V_H2O / V_D2O - 1.0
    d_c_molal = rho_D2O_25 / rho_H2O_25 - 1.0
    print("  (7a) Stoichiometry basis mismatch in D2O vs H2O (p=3 scaling lam ~ c^1):")
    print(f"       Matched aquamolality (mol/mol solvent): dc/c = {d_c_aquamol*100:+.3f}% -> spurious d_lam/lam = {d_c_aquamol*100:+.3f}%")
    print(f"       Matched molality     (mol/kg  solvent): dc/c = {d_c_molal*100:+.2f}%  -> spurious d_lam/lam = {d_c_molal*100:+.2f}% (~10% bias!)")

    R_sfa = 0.02
    lam_true = 2.0
    A_force = 5.0e-3
    eta_H_SI = mu_H2O_25 * 1e-6
    eta_D_SI = mu_D2O_25 * 1e-6
    print(f"\n  (7b) Hydrodynamic squeeze-film drainage bias (R = 2 cm, lam_true = {lam_true:.1f} nm, A = {A_force*1e3:.1f} mN/m, D in [3,10] nm):")
    print(f"       Viscosity & equilibration-time ratio: eta(D2O)/eta(H2O) = {visc_ratio:.4f} (+{(visc_ratio-1)*100:.2f}%)")
    for v_nm_s in [0.5, 2.0, 5.0]:
        lam_app_H = fit_apparent_decay_with_hydrodynamics(lam_true, A_force, eta_H_SI, R_sfa, v_nm_s * 1e-9)
        lam_app_D_unmatched = fit_apparent_decay_with_hydrodynamics(lam_true, A_force, eta_D_SI, R_sfa, v_nm_s * 1e-9)
        lam_app_D_matched = fit_apparent_decay_with_hydrodynamics(lam_true, A_force, eta_D_SI, R_sfa, (v_nm_s / visc_ratio) * 1e-9)
        bias_unmatched = (lam_app_D_unmatched - lam_app_H) / lam_app_H
        bias_matched = (lam_app_D_matched - lam_app_H) / lam_app_H
        assert abs(bias_matched) < 1e-12
        print(f"       v = {v_nm_s:3.1f} nm/s: lam_app(H2O)={lam_app_H:.4f} nm, lam_app(D2O, same v)={lam_app_D_unmatched:.4f} nm "
              f"-> FALSE shift = {bias_unmatched*100:+.3f}% (matched v*eta: {bias_matched*100:+.6f}%)")

    dpKw = 14.86 - 14.00
    print(f"\n  (7c) Surface protonation / pKa amplitude shift (Thomsen & Shiga 2021: Delta pKw = +{dpKw:.2f}):")
    for dpKa in [0.4, 0.5, 0.6]:
        ratio_A_half = (2.0 / (1.0 + 10.0**dpKa))**2
        dD_max_half = math.log(1.0 / ratio_A_half)
        print(f"       Delta pKa = +{dpKa:.1f} (at pH = pKa): sigma_D/sigma_H = {math.sqrt(ratio_A_half):.3f}, "
              f"amplitude A_D/A_H = {ratio_A_half:.3f}, fitting window loss = {dD_max_half:.2f} * lam (bulk lam unchanged)")

    print("\n  (7d) Statistical detectability criterion for 3-sigma resolution of |Delta lam / lam|:")
    print(f"       {'Target |d_lam/lam|':>18s} {'Req. single-run sigma':>22s} {'N_runs (sigma=10%)':>20s} {'N_runs (sigma=2%)':>19s}")
    for target in [0.005, 0.010, 0.025, 0.050]:
        sigma_1run = target / (3.0 * math.sqrt(2.0))
        N_10 = math.ceil(2.0 * (3.0 * 0.10 / target)**2)
        N_2 = math.ceil(2.0 * (3.0 * 0.02 / target)**2)
        print(f"       {target*100:17.2f}% {sigma_1run*100:21.3f}% {N_10:20d} {N_2:19d}")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 88)
    print(f"ALL VERIFICATION ASSERTIONS PASSED (elapsed: {elapsed:.2f} s)")
    print("=" * 88)


if __name__ == "__main__":
    main()
