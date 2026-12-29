#!/usr/bin/env python3
"""
Verification script for PC-004791 (Revision addressing issue #11797 review):
Microphysical MHD turbulence modes governing high-energy Galactic cosmic-ray
pitch-angle scattering (200 GV - 100 TV).

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy.
Verifies and reproduces every analytical and numerical result in SOLUTION.md:
  Check 1 : Collisionality audit of Yan, Zhao & Zhang (2026, arXiv:2605.24143)
            WIM/LISM parameters + 2-species conserving-BGK drift-kinetic crossover
            (Braginskii <-> Vlasov-Maxwell) + Braginskii parallel electron thermal-
            conduction dominance over ion viscosity + finite e-i equilibration.
  Check 2A: Direct numerical verification of the Corrected Asymptotic Break-Sign
            Inversion Theorem across all 8 power-law damping regimes, including
            N > 0 (delta_TTD = 0 via oblique-mode convergence despite q > 0),
            N < 0 (delta_TTD = -N/q > 0), and boundary p = alpha (Delta_delta = 0).
  Check 2B: Full 2D (k, theta) Yan & Lazarian (2008) NLT fast-mode scan in the
            WIM/LISM across the 20-point (L, M_A) grid under both YZZ26 additive
            damping and self-consistent BGK damping, plus 7 sensitivity checks.
  Check 3 : Arbitrary-beta Vlasov-Maxwell kinetic damping, closed-form lower bound
            on R_damp, grid convergence, perpendicular sliver impact, and 8
            standalone Halo/HIM fast-mode cascade models.
  Check 4 : Two-fluid ion-neutral damping in the pristine IBEX LIC
            (Zirnstein et al. 2016) comparing (i) isotropic fast-mode cutoff,
            (ii) typical GS95 shear Alfvenic eddies (k_par^GS95 << 1/r_g), and
            (iii) sharp constant-B bends with local curvature k_par = 1/r_g.
  Check 5A: Standalone self-confinement (streaming instability) equilibrium D_SI(R)
            and Goldreich-Sridhar anisotropic Alfvenic lower bound.
  Check 5B: Symmetric, apples-to-apples confrontation of hybrid models (Halo SI +
            full-2D-NLT Halo fast modes, two-phase Halo SI + WIM-BGK fast modes,
            Halo SI + Lemoine 2023 curvature scaling, and Halo SI + Kempski et al.
            2025 curvature/FLRW scaling) against exact 13-bin DAMPE Table 1 B/C
            and B/O data (10 GeV/n - 5.6 TeV/n, ~26 GV - 12 TV), AMS-02/Genolini
            normalization and break rigidity (~200-270 GV), and HAWC+IceCube /
            Tibet ASgamma dipole anisotropy across identical M_A^FG grids.
  Check 5C: Conditional curvature-scattering sensitivity analysis across prefactor
            C_kappa, coherence length l_c, curvature-PDF tail index alpha_kappa,
            and Yuen & Lazarian (2020) sub-Alfvenic M_A^1.67 suppression.
"""

import time
import warnings
import numpy as np
from scipy import special, interpolate

# Fail loudly on any numerical RuntimeWarning (NaN, divide-by-zero, overflow)
warnings.simplefilter("error", RuntimeWarning)

# --------------------------------------------------------------------------------------
# Physical constants (CGS)
# --------------------------------------------------------------------------------------
C_LIGHT = 2.99792458e10       # cm s^-1
E_ESU = 4.80320425e-10        # statC
M_P = 1.67262192e-24          # g
M_E = 9.10938370e-28          # g
K_B = 1.380649e-16            # erg K^-1
PC_CM = 3.085677581e18        # cm
AU_CM = 1.495978707e13        # cm
EV_ERG = 1.602176634e-12      # erg
GV_ERG = 1.0e9 * EV_ERG       # erg for Z=1 ultra-relativistic CR at 1 GV
GAMMA_AD = 5.0 / 3.0

# Exact DAMPE Table 1 B/C and B/O flux ratios (Alemanno et al. 2022, arXiv:2210.08833)
# Columns: <E_k> (GeV/n), E_min, E_max, B/C, stat_BC, sys_BC, B/O, stat_BO, sys_BO
DAMPE_TABLE1 = np.array([
    [12.5,   10.0,   15.8,  0.1926, 0.0017, 0.0111, 0.1882, 0.0025, 0.0119],
    [19.8,   15.8,   25.1,  0.1616, 0.0007, 0.0070, 0.1546, 0.0008, 0.0081],
    [31.3,   25.1,   39.8,  0.1373, 0.0006, 0.0061, 0.1290, 0.0007, 0.0068],
    [49.7,   39.8,   63.1,  0.1176, 0.0007, 0.0051, 0.1084, 0.0008, 0.0057],
    [78.7,   63.1,  100.0,  0.1015, 0.0010, 0.0044, 0.0927, 0.0010, 0.0049],
    [125.0, 100.0,  158.0,  0.0884, 0.0013, 0.0038, 0.0803, 0.0012, 0.0042],
    [198.0, 158.0,  251.0,  0.0794, 0.0018, 0.0036, 0.0722, 0.0017, 0.0038],
    [313.0, 251.0,  398.0,  0.0730, 0.0025, 0.0033, 0.0678, 0.0024, 0.0043],
    [497.0, 398.0,  631.0,  0.0678, 0.0035, 0.0031, 0.0652, 0.0034, 0.0041],
    [787.0, 631.0, 1000.0,  0.0624, 0.0048, 0.0034, 0.0588, 0.0045, 0.0041],
    [1315.0, 1000.0, 1778.0, 0.0594, 0.0067, 0.0034, 0.0529, 0.0059, 0.0039],
    [2339.0, 1778.0, 3162.0, 0.0532, 0.0088, 0.0036, 0.0499, 0.0083, 0.0041],
    [4160.0, 3162.0, 5623.0, 0.0470, 0.0125, 0.0038, 0.0532, 0.0141, 0.0055],
])


def coulomb_log(n_e, T):
    """NRL Plasma Formulary ion-ion Coulomb logarithm (Z=1, T_i = T_e = T in K, n_e in cm^-3)."""
    T_eV = K_B * T / EV_ERG
    return 23.0 - np.log(np.sqrt(2.0 * n_e) / (T_eV ** 1.5))


def plasma_params(name, T, n_i, B_uG=None, beta=None, L_pc=10.0, M_A=0.5, n_H=0.0):
    """Compute CGS plasma parameters for an ISM phase."""
    P_ion = 2.0 * n_i * K_B * T
    P_gas = (2.0 * n_i + n_H) * K_B * T
    if B_uG is None and beta is not None:
        B = np.sqrt(8.0 * np.pi * P_gas / beta)
        B_uG = B * 1.0e6
    else:
        B = B_uG * 1.0e-6
        beta = P_gas / (B ** 2 / (8.0 * np.pi))
    beta_ion = P_ion / (B ** 2 / (8.0 * np.pi))
    rho_i = n_i * M_P
    rho_tot = (n_i + n_H) * M_P
    v_Ai = B / np.sqrt(4.0 * np.pi * rho_i)
    v_Atot = B / np.sqrt(4.0 * np.pi * rho_tot)
    v_thi = np.sqrt(2.0 * K_B * T / M_P)
    v_the = np.sqrt(2.0 * K_B * T / M_E)

    lnL = coulomb_log(n_i, T)
    tau_i = (3.0 * np.sqrt(M_P) * (K_B * T) ** 1.5) / (4.0 * np.sqrt(np.pi) * n_i * (E_ESU ** 4) * lnL)
    tau_e = (3.0 * np.sqrt(M_E) * (K_B * T) ** 1.5) / (4.0 * np.sqrt(2.0 * np.pi) * n_i * (E_ESU ** 4) * lnL)

    l_mfpi = v_thi * tau_i
    l_mfpe = v_the * tau_e

    eta_0 = 0.96 * n_i * K_B * T * tau_i
    nu_par = eta_0 / rho_i
    chi_par_e = (3.16 / 1.5) * (K_B * T / M_E) * tau_e

    Omega_p0 = E_ESU * B / (M_P * C_LIGHT)
    r_cp = v_thi / Omega_p0

    sv_in = 2.0e-9  # H+ - H momentum-transfer rate coefficient at T ~ 7500 K (cm^3 s^-1)
    nu_in = n_H * sv_in
    nu_ni = n_i * sv_in

    return dict(
        name=name, T=T, n_i=n_i, n_H=n_H, B_uG=B_uG, B=B, beta=beta, beta_ion=beta_ion,
        rho_i=rho_i, rho_tot=rho_tot, v_Ai=v_Ai, v_Atot=v_Atot, v_thi=v_thi, v_the=v_the,
        lnL=lnL, tau_i=tau_i, tau_e=tau_e, l_mfpi=l_mfpi, l_mfpe=l_mfpe,
        eta_0=eta_0, nu_par=nu_par, chi_par_e=chi_par_e, Omega_p0=Omega_p0, r_cp=r_cp,
        L=L_pc * PC_CM, L_pc=L_pc, M_A=M_A, nu_in=nu_in, nu_ni=nu_ni
    )


def r_g_cm(R_GV, B_G):
    """Ultrarelativistic gyroradius r_g = R / (c B) in cm."""
    return (R_GV * GV_ERG) / (E_ESU * B_G)


def fast_mode_mhd(theta, beta_ion):
    """Ideal-MHD fast-mode phase speed v_f/v_A and unit velocity eigenvector (e_perp, e_par)."""
    a = 0.5 * GAMMA_AD * beta_ion
    ct = np.cos(theta)
    st = np.sin(theta)
    disc = np.sqrt(np.maximum(0.0, (1.0 + a) ** 2 - 4.0 * a * (ct ** 2)))
    vf2 = 0.5 * ((1.0 + a) + disc)
    vf = np.sqrt(vf2)
    denom = vf2 - a * (ct ** 2)
    e_perp = denom
    e_par = a * st * ct
    norm = np.hypot(e_perp, e_par)
    e_perp = np.where(norm > 0.0, e_perp / norm, 0.0)
    e_par = np.where(norm > 0.0, e_par / norm, 1.0)
    return vf, e_perp, e_par


def gamma_braginskii_visc(k, theta, p):
    """Arbitrary-beta Braginskii parallel ion viscous damping rate (s^-1)."""
    _, e_perp, e_par = fast_mode_mhd(theta, p["beta_ion"])
    S_over_k = (2.0 / 3.0) * np.cos(theta) * e_par - (1.0 / 3.0) * np.sin(theta) * e_perp
    return 1.5 * p["nu_par"] * (k ** 2) * (S_over_k ** 2)


def gamma_braginskii_cond_coupled(k, theta, p, nu_eq_scale=1.0):
    """
    Two-fluid Braginskii parallel electron thermal conduction damping rate with
    finite electron-ion temperature equilibration nu_eq = 3 (m_e / m_p) / tau_e.
    """
    vf, e_perp, e_par = fast_mode_mhd(theta, p["beta_ion"])
    ct, st = np.cos(theta), np.sin(theta)
    khat_dot_e = st * e_perp + ct * e_par
    omega = k * vf * p["v_Ai"]
    chi_e = p["chi_par_e"]
    nu_eq = nu_eq_scale * 3.0 * (M_E / M_P) / p["tau_e"]
    A = np.array([
        [-1j * omega + chi_e * ((k * ct) ** 2) + nu_eq, -nu_eq],
        [-nu_eq, -1j * omega + nu_eq]
    ], dtype=complex)
    rhs = np.array([(2.0 / 3.0) * (-1j * omega), (2.0 / 3.0) * (-1j * omega)], dtype=complex)
    dTe, dTi = np.linalg.solve(A, rhs)
    gamma_eff = 1.0 + 0.5 * (dTe + dTi)
    a = 0.5 * GAMMA_AD * p["beta_ion"]
    return 0.5 * omega * (a / (vf ** 2)) * (khat_dot_e ** 2) * (-gamma_eff.imag / GAMMA_AD)


def Z_func(zeta):
    """Plasma dispersion function Z(zeta) = i * sqrt(pi) * w(zeta)."""
    return 1j * np.sqrt(np.pi) * special.wofz(zeta)


def I_moments_stable(z):
    """Stable moments I_n(z) = (1/sqrt(pi)) int x^n/(x-z) exp(-x^2) dx for n=0..4."""
    if abs(z) <= 25.0:
        Z = Z_func(z)
        I0 = Z
        I1 = 1.0 + z * Z
        I2 = z * I1
        I3 = 0.5 + z * I2
        I4 = z * I3
        return I0, I1, I2, I3, I4
    invz = 1.0 / z
    invz2 = invz * invz
    ev = (1.0, 0.5, 0.75, 1.875, 6.5625, 29.53125, 162.421875, 1055.7421875,
          7918.06640625, 67303.564453125)
    I0 = -invz * sum(ev[j] * (invz2 ** j) for j in range(10))
    I1 = -sum(ev[j] * (invz2 ** j) for j in range(1, 10))
    I2 = z * I1
    I3 = -sum(ev[j] * (invz2 ** (j - 1)) for j in range(2, 10))
    I4 = z * I3
    return I0, I1, I2, I3, I4


def bgk_species_moments(omega, k_par, v_th, nu):
    """3x3 particle-, parallel-momentum-, and energy-conserving BGK drift-kinetic moments."""
    kv = k_par * v_th
    z = (omega + 1j * nu) / kv
    I0, I1, I2, I3, I4 = I_moments_stable(z)
    a_nu = -1j * nu / kv
    z0 = omega / kv

    K = np.array([
        [I0, 2.0 * I1, I2 - 0.5 * I0],
        [I1, 2.0 * I2, I3 - 0.5 * I1],
        [(2.0 / 3.0) * (I2 - 0.5 * I0), (4.0 / 3.0) * (I3 - 0.5 * I1),
         (2.0 / 3.0) * (I4 - I2 + 1.25 * I0)]
    ], dtype=complex)

    rhs_B = np.array([-z0 * I0, -z0 * I1, -(2.0 / 3.0) * z0 * (I2 + 0.5 * I0)], dtype=complex)
    rhs_Phi = np.array([-I1, -I2, -(2.0 / 3.0) * (I3 - 0.5 * I1)], dtype=complex)

    M = np.eye(3, dtype=complex) - a_nu * K
    sol_B = np.linalg.solve(M, rhs_B)
    sol_Phi = np.linalg.solve(M, rhs_Phi)

    row_p = np.array([I0, 2.0 * I1, I2 + 0.5 * I0], dtype=complex)
    A_p_B = a_nu * np.dot(row_p, sol_B) - 2.0 * z0 * I0
    A_p_Phi = a_nu * np.dot(row_p, sol_Phi) - I1
    return sol_B[0], sol_Phi[0], A_p_B, A_p_Phi


def vlasov_disp(w, theta, beta_tot):
    ct = np.cos(theta)
    st = np.sin(theta)
    s_i = np.sqrt(2.0 / beta_tot) / ct
    s_e = np.sqrt(M_E / M_P) * s_i
    zi = w * s_i
    ze = w * s_e
    if zi.imag < -20.0 or ze.imag < -20.0:
        return complex(1.0e100, 1.0e100)
    zZi = zi * Z_func(zi)
    zZe = ze * Z_func(ze)
    denom = 2.0 + zZi + zZe
    if abs(denom) < 1.0e-30:
        return complex(1.0e100, 1.0e100)
    R = ((zZe - zZi) ** 2) / denom - 2.0 * (zZi + zZe)
    return w ** 2 - 1.0 - 0.25 * beta_tot * (st ** 2) * R


def solve_vlasov_curve(thetas, beta_tot):
    """Track the least-damped kinetic Vlasov-Maxwell fast-mode root w(theta) = omega/(k v_A)."""
    ws = np.zeros(len(thetas), dtype=complex)
    for i, th in enumerate(thetas):
        vf_mhd, _, _ = fast_mode_mhd(th, beta_tot)
        w_cgl = np.sqrt(1.0 + beta_tot * (np.sin(th) ** 2))
        seeds = []
        if i > 0 and np.isfinite(ws[i - 1]):
            seeds.append(ws[i - 1])
        seeds.extend([
            complex(w_cgl, -1.0e-3 * w_cgl),
            complex(vf_mhd, -0.02 * vf_mhd),
            complex(1.0, -1.0e-4),
            complex(w_cgl, -0.1 * w_cgl),
        ])
        best = None
        for w0 in seeds:
            w = w0
            w_prev = w * (1.0 + 1.0e-5) + 1.0e-7j
            f_prev = vlasov_disp(w_prev, th, beta_tot)
            ok = False
            for _ in range(80):
                f_cur = vlasov_disp(w, th, beta_tot)
                if not (np.isfinite(f_cur.real) and np.isfinite(f_cur.imag)):
                    break
                if abs(f_cur) < 1.0e-12:
                    ok = True
                    break
                dw = w - w_prev
                df = f_cur - f_prev
                if abs(dw) < 1.0e-15 or abs(df) < 1.0e-30:
                    break
                step = f_cur * dw / df
                if abs(step) > 0.5 * max(1.0, abs(w)):
                    step *= 0.5 * max(1.0, abs(w)) / abs(step)
                w_next = w - step
                w_prev, f_prev, w = w, f_cur, w_next
            if ok and w.real > 0.5 and w.imag <= 1.0e-9:
                if best is None or (-w.imag / w.real < -best.imag / best.real):
                    best = w
        ws[i] = best if best is not None else complex(w_cgl, 0.0)
    return ws


def gamma_bgk_root(k, theta, p, w_vlasov_hint):
    """Two-species conserving-BGK kinetic fast-mode damping rate (s^-1)."""
    beta_tot = p["beta_ion"]
    ct, st = np.cos(theta), np.sin(theta)
    if abs(ct) < 1.0e-6 or abs(st) < 1.0e-8:
        return 0.0
    kn = k * p["l_mfpi"]
    if kn > 200.0:
        return max(0.0, -w_vlasov_hint.imag) * k * p["v_Ai"]
    k_par = k * ct
    nu_i = 1.0 / (0.96 * p["tau_i"])
    nu_e = (2.5 / 3.16) / p["tau_e"]

    def disp(w):
        omega = w * k * p["v_Ai"]
        AnB_i, AnP_i, ApB_i, ApP_i = bgk_species_moments(omega, k_par, p["v_thi"], nu_i)
        AnB_e, AnP_e, ApB_e, ApP_e = bgk_species_moments(omega, k_par, p["v_the"], nu_e)
        denom = AnP_i + AnP_e
        if abs(denom) < 1.0e-30 or not np.isfinite(denom):
            return complex(1.0e100, 1.0e100)
        Phi = (AnB_e - AnB_i) / denom
        R_p = (ApB_i + ApP_i * Phi) + (ApB_e - ApP_e * Phi)
        return w ** 2 - 1.0 - 0.25 * beta_tot * (st ** 2) * R_p

    vf0, _, _ = fast_mode_mhd(theta, beta_tot)
    w = w_vlasov_hint if kn > 1.0 else complex(vf0, -1.0e-6 * vf0)
    w_prev = w * (1.0 + 1.0e-5) + 1.0e-8j
    f_prev = disp(w_prev)
    for _ in range(80):
        f_cur = disp(w)
        if not (np.isfinite(f_cur.real) and np.isfinite(f_cur.imag)):
            return max(0.0, -w_vlasov_hint.imag) * k * p["v_Ai"]
        if abs(f_cur) < 1.0e-12:
            break
        dw = w - w_prev
        df = f_cur - f_prev
        if abs(dw) < 1.0e-15 or abs(df) < 1.0e-30:
            break
        step = f_cur * dw / df
        if abs(step) > 0.5 * max(1.0, abs(w)):
            step *= 0.5 * max(1.0, abs(w)) / abs(step)
        w_next = w - step
        w_prev, f_prev, w = w, f_cur, w_next
    return max(0.0, -w.imag) * k * p["v_Ai"]


def two_fluid_in_root(k, p):
    """Two-fluid ion-neutral cubic dispersion root (Kulsrud & Pearce 1969; Xu & Lazarian 2020)."""
    if p["n_H"] <= 0.0:
        return complex(k * p["v_Ai"], 0.0)
    chi = p["n_H"] / p["n_i"]
    nu_ni = p["nu_ni"]
    kv = k * p["v_Ai"]
    coeffs = [1.0, 1j * (1.0 + chi) * nu_ni, -(kv ** 2), -1j * nu_ni * (kv ** 2)]
    roots = np.roots(coeffs)
    prop = [r for r in roots if r.real > 0.0]
    if not prop:
        return complex(0.0, min(r.imag for r in roots))
    return max(prop, key=lambda r: r.real)


def gamma_ion_neutral_fast(k, p):
    return max(0.0, -two_fluid_in_root(k, p).imag)


def tau_cas_inv(k, p, cascade="weak"):
    L, v_A, M_A = p["L"], p["v_Ai"], p["M_A"]
    if cascade == "weak":
        return ((k / L) ** 0.5) * (M_A ** 2) * v_A
    elif cascade == "kolm":
        return (k ** (2.0 / 3.0)) * (L ** (-1.0 / 3.0)) * M_A * v_A
    elif cascade == "shock":
        return ((k / L) ** 0.5) * M_A * v_A
    raise ValueError(cascade)


def cascade_slope(cascade):
    return {"weak": 1.5, "kolm": 5.0 / 3.0, "shock": 2.0}[cascade]


def make_theta_grid(n_log=60, n_lin=60):
    th_split = 0.25
    th1 = np.geomspace(1.0e-4, th_split, n_log, endpoint=False)
    th2 = np.linspace(th_split, 0.5 * np.pi - 1.0e-3, n_lin)
    thetas = np.concatenate([th1, th2])
    w = np.zeros_like(thetas)
    w[0] = 0.5 * (thetas[1] - thetas[0])
    w[-1] = 0.5 * (thetas[-1] - thetas[-2])
    w[1:-1] = 0.5 * (thetas[2:] - thetas[:-2])
    return thetas, w


def build_bgk_table(thetas, p, w_vl_arr, k_min_tab, k_max_tab, n_k_tab=140):
    logk_grid = np.linspace(np.log10(k_min_tab), np.log10(k_max_tab), n_k_tab)
    ks = 10.0 ** logk_grid
    tab = np.zeros((len(thetas), n_k_tab))
    for i, th in enumerate(thetas):
        for j, k in enumerate(ks):
            tab[i, j] = gamma_bgk_root(k, th, p, w_vl_arr[i])
    return logk_grid, tab


def compute_kc_grid(thetas, p, w_vl_arr, mode="bgk", cascade="weak", bgk_cache=None):
    k_min = 1.0 / p["L"]
    k_cap = 1.0 / p["r_cp"]
    k_c = np.zeros_like(thetas)

    pure_vlasov = (mode == "bgk") and (k_min * p["l_mfpi"] > 10.0)
    if pure_vlasov and cascade in ("weak", "shock", "kolm"):
        for i, th in enumerate(thetas):
            gam_over_kvA = max(0.0, -w_vl_arr[i].imag)
            if gam_over_kvA <= 1.0e-30:
                k_c[i] = k_cap
            elif cascade == "weak":
                k_c[i] = np.clip(((p["M_A"] ** 4) / (gam_over_kvA ** 2)) / p["L"], k_min, k_cap)
            elif cascade == "shock":
                k_c[i] = np.clip(((p["M_A"] ** 2) / (gam_over_kvA ** 2)) / p["L"], k_min, k_cap)
            elif cascade == "kolm":
                k_c[i] = np.clip(((p["M_A"] / gam_over_kvA) ** 3) / p["L"], k_min, k_cap)
        return k_c

    if mode == "bgk" and bgk_cache is not None:
        logk_tab, gam_tab = bgk_cache
        ks_tab = 10.0 ** logk_tab
        tcas_tab = tau_cas_inv(ks_tab, p, cascade=cascade)
        mask = (ks_tab >= k_min * 0.999) & (ks_tab <= k_cap * 1.001)
        lk_sub = logk_tab[mask]
        tc_sub = tcas_tab[mask]
        for i in range(len(thetas)):
            diff = gam_tab[i, mask] - tc_sub
            idx = np.where(diff >= 0.0)[0]
            if len(idx) == 0:
                k_c[i] = k_cap
            elif idx[0] == 0:
                k_c[i] = k_min
            else:
                j = idx[0]
                r0 = np.log(max(gam_tab[i, mask][j - 1], 1.0e-300) / tc_sub[j - 1])
                r1 = np.log(max(gam_tab[i, mask][j], 1.0e-300) / tc_sub[j])
                frac = -r0 / max(r1 - r0, 1.0e-30)
                k_c[i] = 10.0 ** (lk_sub[j - 1] + np.clip(frac, 0.0, 1.0) * (lk_sub[j] - lk_sub[j - 1]))
        return k_c

    for i, th in enumerate(thetas):
        if mode == "undamped":
            k_c[i] = k_cap
            continue
        ks = np.geomspace(k_min, k_cap, 90)
        prev_diff = None
        found = False
        for j, k in enumerate(ks):
            if mode == "yzz26":
                gam = max(0.0, -w_vl_arr[i].imag) * k * p["v_Ai"] + (
                    gamma_braginskii_visc(k, th, p) if k * p["l_mfpi"] < 1.0 else 0.0
                )
            elif mode == "bgk":
                gam = gamma_bgk_root(k, th, p, w_vl_arr[i])
            else:
                raise ValueError(mode)
            diff = gam - tau_cas_inv(k, p, cascade=cascade)
            if j == 0 and diff >= 0.0:
                k_c[i] = k_min
                found = True
                break
            if j > 0 and diff >= 0.0 and prev_diff < 0.0:
                lo, hi = np.log10(ks[j - 1]), np.log10(k)
                for _ in range(26):
                    mid = 0.5 * (lo + hi)
                    km = 10.0 ** mid
                    if mode == "yzz26":
                        gm = max(0.0, -w_vl_arr[i].imag) * km * p["v_Ai"] + (
                            gamma_braginskii_visc(km, th, p) if km * p["l_mfpi"] < 1.0 else 0.0
                        )
                    else:
                        gm = gamma_bgk_root(km, th, p, w_vl_arr[i])
                    if gm - tau_cas_inv(km, p, cascade=cascade) >= 0.0:
                        hi = mid
                    else:
                        lo = mid
                k_c[i] = 10.0 ** (0.5 * (lo + hi))
                found = True
                break
            prev_diff = diff
        if not found:
            k_c[i] = k_cap
    return k_c


def eval_fast_nlt(p, thetas, w_th, w_vl_arr, mode="bgk", cascade="weak",
                  R_grid=None, c_br=1.0, n_k=140, n_mu=36, bgk_cache=None, theta_max=None):
    """2D (k, theta) Yan & Lazarian (2008) NLT pitch-angle & parallel diffusion coefficient."""
    if R_grid is None:
        R_grid = np.array([200.0, 600.0, 2000.0, 4000.0, 10000.0, 40000.0, 100000.0])
    mus = np.linspace(0.02, 0.98, n_mu)
    s_mus = np.sqrt(1.0 - mus ** 2)
    kc_grid = compute_kc_grid(thetas, p, w_vl_arr, mode=mode, cascade=cascade, bgk_cache=bgk_cache)

    s = cascade_slope(cascade)
    k0 = 1.0 / p["L"]
    M_A = p["M_A"]
    pref_I = ((s - 1.0) / (4.0 * np.pi)) * (M_A ** 2) * (k0 ** (s - 1.0))
    vf_arr = np.maximum(0.5, w_vl_arr.real)

    active_angles = []
    for it, th in enumerate(thetas):
        if theta_max is not None and th > theta_max:
            continue
        kc = kc_grid[it]
        if kc <= k0 * 1.0005:
            continue
        ct, st = np.cos(th), np.sin(th)
        lnk = np.linspace(np.log(k0), np.log(kc), n_k)
        ks = np.exp(lnk)
        dlnk = lnk[1] - lnk[0]
        wk = np.full(n_k, dlnk)
        wk[0] *= 0.5
        wk[-1] *= 0.5
        spec_w = pref_I * (ks ** (1.0 - s)) * wk * (2.0 * np.pi * st * (ct ** 2) * w_th[it])
        active_angles.append((ks * ct, ks * st, ks * vf_arr[it] * p["v_Ai"], spec_w))

    Dpars = np.zeros(len(R_grid))
    shape_4T = np.nan
    sqrt_pi = np.sqrt(np.pi)
    mu_col = mus[:, None]
    smu_col = s_mus[:, None]
    dv_col = c_br * C_LIGHT * smu_col * np.sqrt(M_A)

    for ir, R_GV in enumerate(R_grid):
        rg = r_g_cm(R_GV, p["B"])
        Omega = C_LIGHT / rg
        D_ttd = np.zeros(n_mu)
        D_gyro = np.zeros(n_mu)

        for k_par, k_perp, omega_w, spec_w in active_angles:
            w_arg = smu_col * (k_perp[None, :] * rg)
            J0p_sq = special.j1(w_arg) ** 2
            J1p_sq = (0.5 * (special.j0(w_arg) - special.jv(2, w_arg))) ** 2
            sigma = dv_col * k_par[None, :]
            kp_c_mu = (C_LIGHT * mu_col) * k_par[None, :]

            a0p = (kp_c_mu - omega_w[None, :]) / sigma
            a0m = (kp_c_mu + omega_w[None, :]) / sigma
            res0 = (sqrt_pi / sigma) * (
                np.exp(-np.minimum(a0p * a0p, 700.0)) +
                np.exp(-np.minimum(a0m * a0m, 700.0))
            )
            agp = (kp_c_mu - Omega) / sigma
            agm = (kp_c_mu + Omega) / sigma
            resg = (2.0 * sqrt_pi / sigma) * (
                np.exp(-np.minimum(agp * agp, 700.0)) +
                np.exp(-np.minimum(agm * agm, 700.0))
            )
            D_ttd += (J0p_sq * res0) @ spec_w
            D_gyro += (J1p_sq * resg) @ spec_w

        pref_mu = (Omega ** 2) * (1.0 - mus ** 2)
        Dtot = (D_ttd + D_gyro) * pref_mu
        integrand = ((1.0 - mus ** 2) ** 2) / np.maximum(Dtot, 1.0e-300)
        Dpars[ir] = 0.25 * (C_LIGHT ** 2) * np.trapezoid(integrand, mus)

        if abs(R_GV - 4000.0) < 1.0:
            nu_s = 2.0 * Dtot / (1.0 - mus ** 2)
            i01 = int(np.argmin(np.abs(mus - 0.1)))
            i07 = int(np.argmin(np.abs(mus - 0.7)))
            shape_4T = nu_s[i01] / nu_s[i07]

    if len(R_grid) == 7 and abs(R_grid[0] - 200.0) < 1.0 and abs(R_grid[6] - 1.0e5) < 1.0:
        d1 = np.log(Dpars[2] / Dpars[0]) / np.log(R_grid[2] / R_grid[0])
        d2 = np.log(Dpars[4] / Dpars[2]) / np.log(R_grid[4] / R_grid[2])
        d3 = np.log(Dpars[6] / Dpars[4]) / np.log(R_grid[6] / R_grid[4])
        D200, D4T, D100T = Dpars[0], Dpars[3], Dpars[6]
    else:
        d1 = d2 = d3 = np.nan
        D200 = D4T = D100T = np.nan
    return dict(
        R_grid=R_grid, Dpars=Dpars, D200=D200, D4T=D4T, D100T=D100T,
        lam4T=(3.0 * D4T / C_LIGHT / PC_CM if np.isfinite(D4T) else np.nan),
        d1=d1, d2=d2, d3=d3, shape_4T=shape_4T, kc_grid=kc_grid
    )


def verify_asymptotic_break_theorem():
    """
    Check 2A: Direct numerical verification of the Corrected Asymptotic Break-Sign Theorem
    on an idealized power-law damped cascade with well-separated scales (k0=1, k_d=1e4, k_cap=1e11).
    """
    k0, kd, k_cap, M_A = 1.0, 1.0e4, 1.0e11, 0.5
    th1 = np.geomspace(1.0e-6, 0.2, 130, endpoint=False)
    th2 = np.linspace(0.2, 0.5 * np.pi - 1.0e-4, 50)
    thetas = np.concatenate([th1, th2])
    w_th = np.zeros_like(thetas)
    w_th[0] = 0.5 * (thetas[1] - thetas[0])
    w_th[-1] = 0.5 * (thetas[-1] - thetas[-2])
    w_th[1:-1] = 0.5 * (thetas[2:] - thetas[:-2])

    mus = np.linspace(0.02, 0.98, 38)
    s_mus = np.sqrt(1.0 - mus ** 2)
    mu_col, smu_col = mus[:, None], s_mus[:, None]
    dv_col = smu_col * np.sqrt(M_A)
    i03 = int(np.argmin(np.abs(mus - 0.3)))
    rgs = np.array([1.0e-7, 1.0e-6, 1.0e-3, 1.0e-2])  # damped: k_d*r_g = 1e-3..1e-2; undamped: 10..100
    sqrt_pi = np.sqrt(np.pi)
    n_k = 240

    cases = [
        ("weak coll-less (3/2,1/2,1)", 1.5, 0.5, 1.0),
        ("kolm coll-less (5/3,2/3,1)", 5.0 / 3.0, 2.0 / 3.0, 1.0),
        ("weak viscous   (3/2,1/2,2)", 1.5, 0.5, 2.0),
        ("shock viscous  (2.0,1.0,2)", 2.0, 1.0, 2.0),
        ("shock c-less   (2.0,0.5,1)", 2.0, 0.5, 1.0),
        ("N<0 test       (3/2,0.9,1)", 1.5, 0.9, 1.0),
        ("boundary p=a   (2.0,1.0,1)", 2.0, 1.0, 1.0),
        ("boundary p=a   (3/2,1.0,1)", 1.5, 1.0, 1.0),
    ]
    print(f"  {'Cascade (s, alpha, p)':<26} {'N':>5} {'q':>5} {'d_TTD(num/th)':>15} {'d_G(num/th)':>15} {'d_lo':>7} {'d_hi':>7} {'hi-lo':>7}")
    for name, s, alpha, p in cases:
        if p > alpha:
            kc_arr = np.minimum(k_cap, kd * (np.sin(thetas) ** (-2.0 / (p - alpha))))
        else:
            kc_arr = np.where(thetas <= 0.2, k_cap, k0)
        active = []
        for it, th in enumerate(thetas):
            kc = kc_arr[it]
            if kc <= k0 * 1.001:
                continue
            ct, st = np.cos(th), np.sin(th)
            lnk = np.linspace(np.log(k0), np.log(kc), n_k)
            ks = np.exp(lnk)
            dlnk = lnk[1] - lnk[0]
            wk = np.full(n_k, dlnk)
            wk[0] *= 0.5
            wk[-1] *= 0.5
            spec_w = (ks ** (1.0 - s)) * wk * (st * (ct ** 2) * w_th[it])
            active.append((ks * ct, ks * st, spec_w))

        DT03, DG03, Dpar = [], [], []
        for rg in rgs:
            Om = 1.0 / rg
            Dt = np.zeros_like(mus)
            Dg = np.zeros_like(mus)
            for kp, kperp, sw in active:
                w = smu_col * (kperp[None, :] * rg)
                J0p2 = special.j1(w) ** 2
                J1p2 = (0.5 * (special.j0(w) - special.jv(2, w))) ** 2
                sig = dv_col * kp[None, :]
                a0 = (mu_col * kp[None, :]) / sig
                res0 = (2.0 * sqrt_pi / sig) * np.exp(-np.minimum(a0 * a0, 700.0))
                agp = (mu_col * kp[None, :] - Om) / sig
                agm = (mu_col * kp[None, :] + Om) / sig
                resg = (2.0 * sqrt_pi / sig) * (
                    np.exp(-np.minimum(agp * agp, 700.0)) +
                    np.exp(-np.minimum(agm * agm, 700.0))
                )
                Dt += (J0p2 * res0) @ sw
                Dg += (J1p2 * resg) @ sw
            pref = (Om ** 2) * (1.0 - mus ** 2)
            Dt *= pref
            Dg *= pref
            DT03.append(Dt[i03])
            DG03.append(Dg[i03])
            Dpar.append(0.25 * np.trapezoid(((1.0 - mus ** 2) ** 2) / (Dt + Dg + 1.0e-300), mus))

        sl = lambda a, i, j: np.log(a[j] / a[i]) / np.log(rgs[j] / rgs[i])
        dT = -sl(DT03, 0, 1)
        dG = -sl(DG03, 0, 1)
        d_lo = sl(Dpar, 0, 1)
        d_hi = sl(Dpar, 2, 3)
        N = s - 2.0 + 2.0 * (p - alpha)
        q = 1.0 - 0.5 * (p - alpha)
        th_dT = 0.0 if (p > alpha and N > 0.0) else (2.0 - s if p == alpha else -N / q)
        th_dG = 2.0 - s + alpha - p
        print(f"  {name:<26} {N:+5.2f} {q:5.2f} {dT:+6.3f}/{th_dT:+6.3f}   {dG:+6.3f}/{th_dG:+6.3f}   {d_lo:+7.3f} {d_hi:+7.3f} {d_hi - d_lo:+7.3f}")
        if p > alpha:
            assert d_hi - d_lo > 0.08
            if N > 0.0:
                assert abs(dT) < 0.025
            else:
                assert abs(dT - th_dT) < 0.03
        else:
            assert abs(d_hi - d_lo) < 0.03


def D_SI_model(R_GV, ma_fg=0.0, B_uG=2.0, n_i=0.002, T=1.0e6, L_pc=100.0, H_kpc=5.0):
    """Self-consistent streaming-instability diffusion coefficient balancing CR growth against NLLD + FG04."""
    p = plasma_params("SI", T=T, n_i=n_i, B_uG=B_uG, L_pc=L_pc, M_A=ma_fg)
    H_CR = H_kpc * 1.0e3 * PC_CM
    pref_si = (np.pi / 4.0) * (1.7 / 2.7)
    rg = r_g_cm(R_GV, p["B"])
    n_cr = 9.8e-14 * ((R_GV / 100.0) ** (-1.7))
    a_cr = pref_si * p["Omega_p0"] * (n_cr / p["n_i"])
    b_nl = (1.0 / (3.0 * np.sqrt(2.0 * np.pi))) * p["v_thi"] * C_LIGHT
    c_fg = (p["v_Ai"] / np.sqrt(rg * p["L"])) * (ma_fg ** 2)
    A_q = a_cr / (H_CR * p["v_Ai"])
    B_q = -(a_cr + c_fg)
    C_q = -b_nl
    return (-B_q + np.sqrt(B_q ** 2 - 4.0 * A_q * C_q)) / (2.0 * A_q)


def main():
    t0 = time.time()
    print("=" * 104)
    print("PC-004791 VERIFICATION SUITE (REVISED)")
    print("=" * 104)

    # ==================================================================================
    # CHECK 1: COLLISIONALITY AUDIT OF YZZ26 WIM/LISM + BGK + ELECTRON CONDUCTION
    # ==================================================================================
    print("\n[CHECK 1] Collisionality Audit of YZZ26 WIM/LISM & Conserving-BGK Kinetic Damping")
    p_wim10 = plasma_params("YZZ26 WIM (L=10pc)", T=7500.0, n_i=0.1, beta=0.16, L_pc=10.0, M_A=0.5)
    rg_200 = r_g_cm(200.0, p_wim10["B"])
    rg_4T = r_g_cm(4000.0, p_wim10["B"])
    rg_100T = r_g_cm(1.0e5, p_wim10["B"])
    kn_200 = p_wim10["l_mfpi"] / rg_200
    kn_4T = p_wim10["l_mfpi"] / rg_4T
    kn_100T = p_wim10["l_mfpi"] / rg_100T
    th45 = 0.25 * np.pi
    k_4T = 1.0 / rg_4T
    om_4T = k_4T * fast_mode_mhd(th45, p_wim10["beta_ion"])[0] * p_wim10["v_Ai"]
    om_over_nuii = om_4T * p_wim10["tau_i"]
    kpar_l_mfpe = (k_4T * np.cos(th45)) * p_wim10["l_mfpe"]

    T_lo, T_hi = 7500.0, 1.0e6
    for _ in range(40):
        Tm = 0.5 * (T_lo + T_hi)
        pm = plasma_params("tmp", T=Tm, n_i=0.1, beta=0.16)
        if pm["l_mfpi"] / r_g_cm(4000.0, pm["B"]) < 1.0:
            T_lo = Tm
        else:
            T_hi = Tm
    T_kn1_exact = 0.5 * (T_lo + T_hi)
    p_wim_half = plasma_params("WIM_half", T=7500.0, n_i=0.05, beta=0.16, L_pc=10.0, M_A=0.5)
    kn_4T_half = p_wim_half["l_mfpi"] / r_g_cm(4000.0, p_wim_half["B"])

    print(f"  YZZ26 WIM: B0 = {p_wim10['B_uG']:.2f} uG, v_A = {p_wim10['v_Ai']/1e5:.2f} km/s, "
          f"v_thi = {p_wim10['v_thi']/1e5:.2f} km/s, lnL = {p_wim10['lnL']:.2f}")
    print(f"  tau_i = {p_wim10['tau_i']:.3e} s, l_mfp_i = {p_wim10['l_mfpi']/AU_CM:.3f} AU, "
          f"l_mfp_e = {p_wim10['l_mfpe']/AU_CM:.3f} AU")
    print(f"  r_g(200 GV) = {rg_200/AU_CM:.2f} AU (Kn={kn_200:.3e}), "
          f"r_g(4 TV) = {rg_4T/AU_CM:.1f} AU (Kn={kn_4T:.3e}), "
          f"r_g(100 TV) = {rg_100T/AU_CM:.1f} AU (Kn={kn_100T:.3e})")
    print(f"  At 4 TV, 45 deg: omega/nu_ii = {om_over_nuii:.3e}, k_par*l_mfp_e = {kpar_l_mfpe:.3e}")
    print(f"  Self-consistent T for Kn_i(4 TV)=1 (at n_i=0.1, beta=0.16): T = {T_kn1_exact:.2e} K")
    print(f"  Alt convention (n_i=0.05, n_i+n_e=0.1, beta=0.16): B0={p_wim_half['B_uG']:.2f} uG, Kn_i(4 TV)={kn_4T_half:.3e}")

    w_vl_45 = solve_vlasov_curve(np.array([th45]), p_wim10["beta_ion"])[0]
    print(f"\n  {'R(GV)':>9} {'Kn_i':>10} {'Gamma_BGK':>12} {'Brag(v+c)':>12} {'cond/visc':>10} {'Gamma_Vlas':>12} {'BGK/Vlas':>10} {'BGK/cas':>10}")
    bgk_ratios = {}
    for R_GV in [1.0e5, 4000.0, 1000.0, 300.0, 100.0, 30.0, 10.0, 1.0, 0.1]:
        k = 1.0 / r_g_cm(R_GV, p_wim10["B"])
        g_bgk = gamma_bgk_root(k, th45, p_wim10, w_vl_45)
        gv = gamma_braginskii_visc(k, th45, p_wim10)
        gc = gamma_braginskii_cond_coupled(k, th45, p_wim10)
        g_vl = max(0.0, -w_vl_45.imag) * k * p_wim10["v_Ai"]
        tcas = tau_cas_inv(k, p_wim10, cascade="weak")
        bgk_ratios[R_GV] = (g_bgk, gv, gc, g_vl, g_bgk / g_vl, g_bgk / (gv + gc))
        print(f"  {R_GV:9.1f} {k*p_wim10['l_mfpi']:10.2e} {g_bgk:12.4e} {gv+gc:12.4e} {gc/gv:10.2f} {g_vl:12.4e} {g_bgk/g_vl:10.4f} {g_bgk/tcas:10.3e}")

    inv_b = 2.0 / (0.16 * (np.cos(th45) ** 2))
    e_term = np.sqrt(M_E / M_P) * np.exp(-(M_E / M_P) * inv_b)
    i_term = 5.0 * np.exp(-inv_b)
    e_frac = e_term / (e_term + i_term)
    print(f"  Electron share of collisionless Vlasov damping at beta=0.16, 45 deg: {100*e_frac:.6f}%")

    p_std_wim = plasma_params("Std WIM", T=8000.0, n_i=0.1, B_uG=5.0, L_pc=100.0, M_A=0.5)
    k4_sw = 1.0 / r_g_cm(4000.0, p_std_wim["B"])
    ratio_sw = gamma_braginskii_cond_coupled(k4_sw, th45, p_std_wim) / gamma_braginskii_visc(k4_sw, th45, p_std_wim)
    asymp_coeff = (3.16 / (0.96 * np.sqrt(2.0))) * (1.0 / 3.0) * np.sqrt(M_P / M_E)
    p_lowb = plasma_params("LowB", T=7500.0, n_i=0.1, beta=0.01, L_pc=10.0, M_A=0.5)
    k_lowb = 1.0 / r_g_cm(1.0e5, p_lowb["B"])
    ratio_lowb_num = gamma_braginskii_cond_coupled(k_lowb, th45, p_lowb) / gamma_braginskii_visc(k_lowb, th45, p_lowb)
    ratio_lowb_ana = asymp_coeff * 0.01 * (np.cos(th45) ** 2)
    k4_w = 1.0 / r_g_cm(4000.0, p_wim10["B"])
    k1_w = 1.0 / r_g_cm(1000.0, p_wim10["B"])
    eq_diff_4T = abs(gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 1.0) - gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 0.0)) / gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 1.0)
    eq_diff_1T = abs(gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 1.0) - gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 0.0)) / gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 1.0)
    print(f"  Standard WIM (T=8000 K, n=0.1, B=5 uG, beta={p_std_wim['beta']:.3f}): cond/visc at 4 TV, 45 deg = {ratio_sw:.2f}")
    print(f"  Low-beta asymptote coeff = {asymp_coeff:.2f}; at beta=0.01, 45 deg: num={ratio_lowb_num:.4f} vs ana={ratio_lowb_ana:.4f} (err={100*abs(ratio_lowb_num-ratio_lowb_ana)/ratio_lowb_ana:.2f}%)")
    print(f"  Finite e-i equilibration effect on cond damping (nu_eq vs 0): 4 TV={100*eq_diff_4T:.3f}%, 1 TV={100*eq_diff_1T:.3f}%")

    assert kn_4T < 3.0e-3 and kn_200 < 0.05 and kn_4T_half < 4.0e-3
    assert T_kn1_exact > 7.0e4 and e_frac > 0.999
    assert abs(bgk_ratios[4000.0][5] - 1.0) < 0.03 and abs(bgk_ratios[1.0e5][5] - 1.0) < 0.03
    assert bgk_ratios[4000.0][4] < 0.05 and bgk_ratios[1.0e5][4] < 0.002
    assert bgk_ratios[4000.0][2] / bgk_ratios[4000.0][1] > 3.5 and bgk_ratios[30.0][4] > 2.4
    assert abs(bgk_ratios[0.1][4] - 1.0) < 0.01 and ratio_sw > 5.0
    assert abs(ratio_lowb_num - ratio_lowb_ana) / ratio_lowb_ana < 0.03
    assert eq_diff_4T < 0.005 and eq_diff_1T < 0.005

    # ==================================================================================
    # CHECK 2A: CORRECTED ASYMPTOTIC BREAK-SIGN INVERSION THEOREM
    # ==================================================================================
    print("\n[CHECK 2A] Corrected Asymptotic Break-Sign Inversion Theorem (1 < s <= 2, p > alpha vs p = alpha)")
    verify_asymptotic_break_theorem()

    # ==================================================================================
    # CHECK 2B: FULL 2D NLT WIM/LISM PHASE-SPACE SCAN (20-POINT GRID + 7 SENSITIVITIES)
    # ==================================================================================
    print("\n[CHECK 2B] Full 2D NLT Fast-Mode Scan in YZZ26 WIM/LISM (T=7500 K, n=0.1, beta=0.16)")
    thetas, w_th = make_theta_grid(n_log=60, n_lin=60)
    w_vl_wim = solve_vlasov_curve(thetas, p_wim10["beta_ion"])
    i45 = int(np.argmin(np.abs(thetas - th45)))

    bgk_cache_wim = build_bgk_table(thetas, p_wim10, w_vl_wim, 1.0 / (100.0 * PC_CM), 1.0 / p_wim10["r_cp"], n_k_tab=140)
    kc_direct = compute_kc_grid(thetas, p_wim10, w_vl_wim, mode="bgk", cascade="weak", bgk_cache=None)
    kc_cached = compute_kc_grid(thetas, p_wim10, w_vl_wim, mode="bgk", cascade="weak", bgk_cache=bgk_cache_wim)
    cache_rel = abs(kc_cached[i45] - kc_direct[i45]) / kc_direct[i45]
    print(f"  BGK cache check at 45 deg: direct kc={kc_direct[i45]:.4e} vs cached {kc_cached[i45]:.4e} (rel diff={100*cache_rel:.3f}%)")
    assert cache_rel < 0.005

    res_und = eval_fast_nlt(p_wim10, thetas, w_th, w_vl_wim, mode="undamped", cascade="weak")
    print(f"  Undamped benchmark (L=10pc, MA=0.5, s=3/2): D(200GV)={res_und['D200']:.3e}, D(4TV)={res_und['D4T']:.3e}, "
          f"d1={res_und['d1']:+.4f}, d2={res_und['d2']:+.4f}, d3={res_und['d3']:+.4f}, nu(0.1)/nu(0.7)={res_und['shape_4T']:.2f}")
    assert abs(res_und["d1"] - 0.5) < 0.01 and abs(res_und["d2"] - 0.5) < 0.01

    L_list = [5.0, 10.0, 25.0, 50.0, 100.0]
    MA_list = [0.3, 0.5, 0.7, 0.9]
    for dmode in ("yzz26", "bgk"):
        n_joint_pass, n_inverted = 0, 0
        min_kc45_ratio = 1.0e99
        br_min, br_max = 1.0e9, -1.0e9
        d1_norm_vals = []
        for L_pc in L_list:
            for M_A in MA_list:
                pw = plasma_params("WIM", T=7500.0, n_i=0.1, beta=0.16, L_pc=L_pc, M_A=M_A)
                res = eval_fast_nlt(pw, thetas, w_th, w_vl_wim, mode=dmode, cascade="weak",
                                    bgk_cache=(bgk_cache_wim if dmode == "bgk" else None))
                kc45_rat = res["kc_grid"][i45] / k_4T
                min_kc45_ratio = min(min_kc45_ratio, kc45_rat)
                br = res["d2"] - res["d1"]
                br_min, br_max = min(br_min, br), max(br_max, br)
                if br > 0.0:
                    n_inverted += 1
                if 0.8e29 <= res["D200"] <= 4.0e29:
                    d1_norm_vals.append(res["d1"])
                    if res["d1"] >= 0.25:
                        n_joint_pass += 1
        d1_rng = f"[{min(d1_norm_vals):+.3f}, {max(d1_norm_vals):+.3f}]" if d1_norm_vals else "none"
        print(f"  Summary ({dmode:5s}, 20 pts): inverted (d2-d1>0)={n_inverted}/20 (range [{br_min:+.3f}, {br_max:+.3f}]), "
              f"joint B/C pass={n_joint_pass}/20, d1@B/C-norm={d1_rng}, min(kc45/k4T)={min_kc45_ratio:.2f}")
        assert n_inverted == 20 and n_joint_pass == 0
        if dmode == "bgk":
            assert min_kc45_ratio > 1.5 and max(d1_norm_vals) < -0.15

    print("  --- WIM sensitivity checks (L=10 pc, M_A=0.5 unless noted) ---")
    for label, pw, dmode, cas, c_br in [
        ("BGK c_br=0.5", p_wim10, "bgk", "weak", 0.5),
        ("BGK c_br=1.5", p_wim10, "bgk", "weak", 1.5),
        ("BGK k0=2pi/L (L=10pc)", plasma_params("w2p", 7500.0, 0.1, beta=0.16, L_pc=10.0 / (2.0 * np.pi), M_A=0.5), "bgk", "weak", 1.0),
        ("BGK k0=2pi/L (L=50pc)", plasma_params("w502p", 7500.0, 0.1, beta=0.16, L_pc=50.0 / (2.0 * np.pi), M_A=0.5), "bgk", "weak", 1.0),
        ("yzz26 k0=2pi/L (L=50pc)", plasma_params("y502p", 7500.0, 0.1, beta=0.16, L_pc=50.0 / (2.0 * np.pi), M_A=0.5), "yzz26", "weak", 1.0),
        ("BGK shock-steepened s=2", p_wim10, "bgk", "shock", 1.0),
        ("BGK Kolmogorov s=5/3", p_wim10, "bgk", "kolm", 1.0),
    ]:
        res = eval_fast_nlt(pw, thetas, w_th, w_vl_wim, mode=dmode, cascade=cas, c_br=c_br,
                            bgk_cache=(bgk_cache_wim if dmode == "bgk" else None))
        print(f"  {label:<25}: D(200GV)={res['D200']:.2e}, D(4TV)={res['D4T']:.2e}, "
              f"d1={res['d1']:+.3f}, d2={res['d2']:+.3f}, d2-d1={res['d2']-res['d1']:+.3f}, nu.1/.7={res['shape_4T']:.2f}")
        assert res["d2"] - res["d1"] > 0.0

    # ==================================================================================
    # CHECK 3: GALACTIC HALO & HIM COLLISIONLESS EXCLUSION BOUND + CONVERGENCE CHECK
    # ==================================================================================
    print("\n[CHECK 3] Galactic Halo & HIM Arbitrary-beta Vlasov-Maxwell Standalone Fast-Mode Bound")
    p_halo05 = plasma_params("Halo (MA=0.5)", T=1.0e6, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=0.5)
    p_halo10 = plasma_params("Halo (MA=1.0)", T=1.0e6, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=1.0)
    p_halo50 = plasma_params("Halo (L=50,MA=1)", T=1.0e6, n_i=0.002, B_uG=2.0, L_pc=50.0, M_A=1.0)
    p_him05 = plasma_params("HIM/LB (MA=0.5)", T=1.0e6, n_i=0.005, B_uG=3.0, L_pc=100.0, M_A=0.5)
    p_him10 = plasma_params("HIM/LB (MA=1.0)", T=1.0e6, n_i=0.005, B_uG=3.0, L_pc=100.0, M_A=1.0)
    p_halolb = plasma_params("Halo low-b (b=0.69)", T=2.0e5, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=0.5)

    w_vl_halo = solve_vlasov_curve(thetas, p_halo05["beta_ion"])
    w_vl_him = solve_vlasov_curve(thetas, p_him05["beta_ion"])
    w_vl_hlb = solve_vlasov_curve(thetas, p_halolb["beta_ion"])

    oblique_mask = (thetas >= np.deg2rad(20.0)) & (thetas <= np.deg2rad(88.6))
    wi_oblique = -w_vl_halo[oblique_mask].imag
    idx_min = int(np.argmin(wi_oblique))
    th_min_deg = np.rad2deg(thetas[oblique_mask][idx_min])
    gamma_min_halo = wi_oblique[idx_min]
    eBL_GV = (E_ESU * p_halo05["B"] * p_halo05["L"]) / GV_ERG
    R_damp_MA1 = eBL_GV * (gamma_min_halo ** 2)
    R_damp_MA05 = R_damp_MA1 / (0.5 ** 4)
    i1deg = int(np.argmin(np.abs(thetas - np.deg2rad(1.0))))
    damp_ratio_1deg = (-w_vl_halo[i1deg].imag) / (-w_vl_wim[i1deg].imag)

    print(f"  Halo (beta={p_halo05['beta']:.2f}): Kn_i(200GV)={p_halo05['l_mfpi']/r_g_cm(200.0, p_halo05['B']):.1e}, "
          f"Kn_i(100TV)={p_halo05['l_mfpi']/r_g_cm(1e5, p_halo05['B']):.1f} (100% collisionless)")
    print(f"  Small-angle (1 deg) Vlasov damping ratio Halo/WIM = {damp_ratio_1deg:.1f}x")
    print(f"  Oblique (20-88.6 deg) Halo Vlasov damping minimum: gamma_min = {gamma_min_halo:.4f} at theta = {th_min_deg:.1f} deg")
    print(f"  Closed-form R_damp^halo >= {R_damp_MA1/1e3:.1f} TV (M_A=1.0), >= {R_damp_MA05/1e6:.2f} PV (M_A=0.5)")

    thetas_fine, w_th_fine = make_theta_grid(n_log=120, n_lin=120)
    w_vl_halo_fine = solve_vlasov_curve(thetas_fine, p_halo05["beta_ion"])
    res_h05_std = eval_fast_nlt(p_halo05, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", n_k=140, n_mu=36)
    res_h05_fine = eval_fast_nlt(p_halo05, thetas_fine, w_th_fine, w_vl_halo_fine, mode="bgk", cascade="weak", n_k=240, n_mu=48)
    res_h05_no88 = eval_fast_nlt(p_halo05, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", n_k=140, n_mu=36, theta_max=np.deg2rad(88.0))
    rel_err_D = abs(res_h05_std["D4T"] - res_h05_fine["D4T"]) / res_h05_fine["D4T"]
    abs_err_d = abs(res_h05_std["d1"] - res_h05_fine["d1"])
    sliver_frac = abs(res_h05_no88["D4T"] - res_h05_std["D4T"]) / res_h05_std["D4T"]
    sliver_dd = abs(res_h05_no88["d1"] - res_h05_std["d1"])
    k4_h = 1.0 / r_g_cm(4000.0, p_halo05["B"])
    thc_h05_deg = np.rad2deg(thetas[(thetas < np.deg2rad(45.0)) & (res_h05_std["kc_grid"] >= k4_h)][-1])
    print(f"  Grid convergence (Halo MA=0.5): std D4T={res_h05_std['D4T']:.4e} vs fine {res_h05_fine['D4T']:.4e} "
          f"(rel diff={100*rel_err_D:.3f}%, |dd1|={abs_err_d:.5f})")
    print(f"  Perpendicular sliver (theta>88 deg) impact on Halo D4T: {100*sliver_frac:.4f}% (|dd1|={sliver_dd:.2e})")
    print(f"  Halo surviving quasi-slab cone at 4 TV (MA=0.5): theta_c = {thc_h05_deg:.2f} deg")
    assert rel_err_D < 0.01 and abs_err_d < 0.005 and sliver_frac < 0.005 and sliver_dd < 1.0e-4

    print(f"\n  {'Halo / HIM standalone fast model':<34} {'D(200GV)':>10} {'D(4TV)':>10} {'lam4T(pc)':>9} {'d[0.2-2T]':>9} {'d[2-10T]':>9} {'d[10-100T]':>10}")
    halo_models = [
        ("Halo b=3.47 L=100pc MA=0.5 weak", p_halo05, w_vl_halo, "weak"),
        ("Halo b=3.47 L=100pc MA=1.0 weak", p_halo10, w_vl_halo, "weak"),
        ("Halo b=3.47 L=50pc  MA=1.0 weak", p_halo50, w_vl_halo, "weak"),
        ("Halo b=3.47 L=100pc MA=0.5 shock", p_halo05, w_vl_halo, "shock"),
        ("Halo b=3.47 L=100pc MA=0.5 kolm", p_halo05, w_vl_halo, "kolm"),
        ("Halo b=3.47 L=100pc MA=1.0 kolm", p_halo10, w_vl_halo, "kolm"),
        ("Halo b=0.69 L=100pc MA=0.5 weak", p_halolb, w_vl_hlb, "weak"),
        ("HIM/LB b=3.86 L=100pc MA=0.5 weak", p_him05, w_vl_him, "weak"),
        ("HIM/LB b=3.86 L=100pc MA=1.0 weak", p_him10, w_vl_him, "weak"),
    ]
    for label, pm, wvl, cas in halo_models:
        r = eval_fast_nlt(pm, thetas, w_th, wvl, mode="bgk", cascade=cas)
        print(f"  {label:<34} {r['D200']:10.2e} {r['D4T']:10.2e} {r['lam4T']:9.1f} {r['d1']:+9.4f} {r['d2']:+9.4f} {r['d3']:+10.4f}")
        assert r["d1"] < 0.05 and r["d2"] < 0.05
        if cas == "shock":
            assert r["d1"] < -0.25 and r["d2"] < -0.25
    assert R_damp_MA1 > 7.5e4 and R_damp_MA05 > 1.2e6 and damp_ratio_1deg > 300.0

    # ==================================================================================
    # CHECK 4: IBEX LIC ION-NEUTRAL DAMPING — FAST vs TYPICAL GS95 vs SHARP BENDS
    # ==================================================================================
    print("\n[CHECK 4] Pristine IBEX LIC (Zirnstein et al. 2016): Fast Modes vs Typical GS95 Eddies vs Sharp Bends")
    p_lic_ref = plasma_params("LIC", T=7500.0, n_i=0.09, B_uG=2.93, L_pc=10.0, M_A=0.5, n_H=0.154)
    l_dec_au = (p_lic_ref["v_Ai"] / p_lic_ref["nu_ni"]) / AU_CM
    l_ion_au = (p_lic_ref["v_Ai"] / p_lic_ref["nu_in"]) / AU_CM
    rg4_lic = r_g_cm(4000.0, p_lic_ref["B"])
    rg200_lic = r_g_cm(200.0, p_lic_ref["B"])
    r_bend_4T = two_fluid_in_root(1.0 / rg4_lic, p_lic_ref)
    r_bend_200 = two_fluid_in_root(1.0 / rg200_lic, p_lic_ref)
    g_bend_4T_omAtot = (-r_bend_4T.imag) / ((1.0 / rg4_lic) * p_lic_ref["v_Atot"])
    g_bend_200_omAtot = (-r_bend_200.imag) / ((1.0 / rg200_lic) * p_lic_ref["v_Atot"])
    print(f"  LIC decoupling scales: l_dec = v_Ai/nu_ni = {l_dec_au:.1f} AU, l_ion = v_Ai/nu_in = {l_ion_au:.1f} AU")
    print(f"  Sharp constant-B bend (k_par = 1/r_g) in LIC:")
    print(f"    4 TV  (r_g={rg4_lic/AU_CM:5.1f} AU): -w_i/w_r = {-r_bend_4T.imag/r_bend_4T.real:.3f}, Gamma_IN/(k_par*v_Atot) = {g_bend_4T_omAtot:.4f}")
    print(f"    200 GV(r_g={rg200_lic/AU_CM:5.1f} AU): -w_i/w_r = {-r_bend_200.imag/r_bend_200.real:.3f}, Gamma_IN/(k_par*v_Atot) = {g_bend_200_omAtot:.4f}")
    print(f"\n  {'L(pc)':>5} {'M_A':>4} {'l_c_IN(AU)':>11} {'rg(4TV)':>8} {'G_IN/cas(fast)':>15} {'GS95(k_par) 4TV':>16} {'GS95(k_par) 200GV':>18}")
    for L_pc, M_A in [(1.0, 0.5), (1.0, 1.0), (5.0, 0.5), (10.0, 0.5), (10.0, 1.0)]:
        p_lic = plasma_params("LIC", T=7500.0, n_i=0.09, B_uG=2.93, L_pc=L_pc, M_A=M_A, n_H=0.154)
        k_min = 1.0 / p_lic["L"]
        rg4 = r_g_cm(4000.0, p_lic["B"])
        rg200 = r_g_cm(200.0, p_lic["B"])
        k4 = 1.0 / rg4
        ks = np.geomspace(k_min, k4 * 10.0, 500)
        kc_in = k_min
        for k in ks:
            if gamma_ion_neutral_fast(k, p_lic) >= ((k / p_lic["L"]) ** 0.5) * (M_A ** 2) * p_lic["v_Atot"]:
                kc_in = k
                break
        g_fast_rat = gamma_ion_neutral_fast(k4, p_lic) / (((k4 / p_lic["L"]) ** 0.5) * (M_A ** 2) * p_lic["v_Ai"])
        kpar_4 = (p_lic["L"] ** (-1.0 / 3.0)) * (rg4 ** (-2.0 / 3.0)) * (M_A ** (4.0 / 3.0))
        kpar_200 = (p_lic["L"] ** (-1.0 / 3.0)) * (rg200 ** (-2.0 / 3.0)) * (M_A ** (4.0 / 3.0))
        g_gs_4 = gamma_ion_neutral_fast(kpar_4, p_lic) / (kpar_4 * p_lic["v_Atot"])
        g_gs_200 = gamma_ion_neutral_fast(kpar_200, p_lic) / (kpar_200 * p_lic["v_Atot"])
        print(f"  {L_pc:5.1f} {M_A:4.1f} {1.0/kc_in/AU_CM:11.0f} {rg4/AU_CM:8.1f} {g_fast_rat:15.1f} {g_gs_4:16.4f} {g_gs_200:18.4f}")
        assert (1.0 / kc_in) > 5.0 * rg4 and g_fast_rat > 5.0 and g_gs_4 < 0.25

    mag_param_wim = p_wim10["Omega_p0"] * p_wim10["tau_i"]
    print(f"  WIM magnetization parameter Omega_p0 * tau_i = {mag_param_wim:.2e} => perp viscosity suppressed by {(mag_param_wim**2):.2e}x")
    print(f"  Halo thermal proton gyroscale r_cp = {p_halo05['r_cp']/AU_CM:.2e} AU << r_g(200 GV) = {r_g_cm(200.0, p_halo05['B'])/AU_CM:.1f} AU")
    assert mag_param_wim > 1.0e5 and g_bend_4T_omAtot > 0.35

    # ==================================================================================
    # CHECK 5A: STANDALONE SELF-CONFINEMENT & GS95 ALFVENIC BOUND
    # ==================================================================================
    print("\n[CHECK 5A] Standalone Self-Confinement (Streaming Instability) & GS95 Alfvenic Bound")
    H_CR = 5.0e3 * PC_CM
    D_obs_4T = 2.0e29 * ((4000.0 / 200.0) ** 0.4)
    for label, B_uG, n_i, T, L_pc, ma_fg in [
        ("Halo (L=100pc, MA_fg=0.5, FG04+NLLD)", 2.0, 0.002, 1.0e6, 100.0, 0.5),
        ("Halo (pure NLLD, MA_fg=0)",            2.0, 0.002, 1.0e6, 100.0, 0.0),
        ("WIM  (pure NLLD, MA_fg=0)",            p_wim10["B_uG"], 0.1, 7500.0, 10.0, 0.0),
    ]:
        R_si = np.array([200.0, 1000.0, 4000.0])
        D_si = D_SI_model(R_si, ma_fg=ma_fg, B_uG=B_uG, n_i=n_i, T=T, L_pc=L_pc)
        d_si = np.log(D_si[1] / D_si[0]) / np.log(R_si[1] / R_si[0])
        print(f"  {label:<38}: D_SI(200GV)={D_si[0]:.2e}, D_SI(4TV)={D_si[2]:.2e} ({D_si[2]/D_obs_4T:.1f}x D_obs), delta[0.2-1T]={d_si:+.3f}")
        assert d_si > 0.65 and D_si[2] > 3.0 * D_obs_4T

    for label, B_uG, L_pc, M_A in [("Halo (2uG, 100pc, MA=0.5)", 2.0, 100.0, 0.5),
                                   ("WIM  (5.7uG, 10pc, MA=0.5)", 5.7, 10.0, 0.5)]:
        B = B_uG * 1.0e-6
        L = L_pc * PC_CM
        rg4 = r_g_cm(4000.0, B)
        D_alf_4T = (np.pi / 3.0) * C_LIGHT * L * (M_A ** (-28.0 / 3.0)) * ((L / rg4) ** 1.5)
        print(f"  GS95 Alfvenic lower bound {label} at 4 TV: D_par >= {D_alf_4T:.2e} cm^2/s")
        assert D_alf_4T > 1.0e38

    # ==================================================================================
    # CHECK 5B: SYMMETRIC HYBRID CONFRONTATION AGAINST DAMPE B/C & B/O AND ANISOTROPY
    # ==================================================================================
    print("\n[CHECK 5B] Symmetric Apples-to-Apples Hybrid Confrontation vs DAMPE B/C & B/O (26 GV - 12 TV) & Anisotropy")
    mp_gev = 0.938272
    E_k = DAMPE_TABLE1[:, 0]
    beta_nuc = np.sqrt(E_k ** 2 + 2.0 * mp_gev * E_k) / (E_k + mp_gev)
    R_eff = np.sqrt(2.0 * (10.7 / 5.0)) * np.sqrt(E_k ** 2 + 2.0 * mp_gev * E_k)
    bc_val = DAMPE_TABLE1[:, 3]
    bc_err = np.hypot(DAMPE_TABLE1[:, 4], DAMPE_TABLE1[:, 5])
    bo_val = DAMPE_TABLE1[:, 6]
    bo_err = np.hypot(DAMPE_TABLE1[:, 7], DAMPE_TABLE1[:, 8])
    MU_GAS = 2.4e-3  # g cm^-2 disk surface density
    X_B = 9.9        # g cm^-2 inelastic destruction grammage of Boron

    # Full 2D-NLT D_fast(R) curves across 20 GV - 100 TV for Halo & WIM-BGK
    R_dense_nlt = np.geomspace(20.0, 1.0e5, 20)
    D_h100_w_arr = eval_fast_nlt(p_halo10, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", R_grid=R_dense_nlt)["Dpars"]
    D_h50_w_arr = eval_fast_nlt(p_halo50, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", R_grid=R_dense_nlt)["Dpars"]
    D_h100_k_arr = eval_fast_nlt(p_halo10, thetas, w_th, w_vl_halo, mode="bgk", cascade="kolm", R_grid=R_dense_nlt)["Dpars"]
    p_wim50 = plasma_params("WIM50", T=7500.0, n_i=0.1, beta=0.16, L_pc=50.0, M_A=0.5)
    D_w10_bgk_arr = eval_fast_nlt(p_wim10, thetas, w_th, w_vl_wim, mode="bgk", cascade="weak", R_grid=R_dense_nlt, bgk_cache=bgk_cache_wim)["Dpars"]
    D_w50_bgk_arr = eval_fast_nlt(p_wim50, thetas, w_th, w_vl_wim, mode="bgk", cascade="weak", R_grid=R_dense_nlt, bgk_cache=bgk_cache_wim)["Dpars"]

    interp_log = lambda arr: (lambda R, cs=interpolate.CubicSpline(np.log(R_dense_nlt), np.log(arr)): np.exp(cs(np.log(R))))
    D_h100_w_fn = interp_log(D_h100_w_arr)
    D_h50_w_fn = interp_log(D_h50_w_arr)
    D_h100_k_fn = interp_log(D_h100_k_arr)
    D_w10_bgk_fn = interp_log(D_w10_bgk_arr)
    D_w50_bgk_fn = interp_log(D_w50_bgk_arr)

    def D_bpl(R, D200, Rb, d1, d2, sh):
        f = ((R / 200.0) ** d1) * ((1.0 + (R / Rb) ** ((d1 - d2) / sh)) ** (-sh))
        f0 = (1.0 + (200.0 / Rb) ** ((d1 - d2) / sh)) ** (-sh)
        return D200 * f / f0

    def eval_hybrid_row(label, D_fn, D_si_fn=None, D_ext_fn=None):
        Dm = D_fn(R_eff)
        Xm = MU_GAS * (beta_nuc * C_LIGHT) * H_CR / (2.0 * Dm)
        f_raw = Xm / (1.0 + Xm / X_B)
        A_bc = np.sum(bc_val * f_raw / (bc_err ** 2)) / np.sum((f_raw / bc_err) ** 2)
        chi2_bc = np.sum(((bc_val - A_bc * f_raw) / bc_err) ** 2)
        A_bo = np.sum(bo_val * f_raw / (bo_err ** 2)) / np.sum((f_raw / bo_err) ** 2)
        chi2_bo = np.sum(((bo_val - A_bo * f_raw) / bo_err) ** 2)

        R_pts = np.array([30.0, 200.0, 1000.0, 2000.0, 4000.0, 10000.0, 100000.0])
        Dp = D_fn(R_pts)
        sl = lambda i, j: np.log(Dp[j] / Dp[i]) / np.log(R_pts[j] / R_pts[i])

        # Crossover rigidity R_x where D_SI(R_x) = D_ext(R_x), and max-curvature R_b in [30, 5000] GV
        Rd = np.geomspace(25.0, 5000.0, 400)
        d2 = np.gradient(np.gradient(np.log(D_fn(Rd)), np.log(Rd)), np.log(Rd))
        Rb = Rd[int(np.argmin(d2))]
        Rx_str = "   ---"
        if D_si_fn is not None and D_ext_fn is not None:
            R_scan = np.geomspace(10.0, 5.0e4, 600)
            diff_x = np.log(D_si_fn(R_scan) / D_ext_fn(R_scan))
            cross = np.where(np.diff(np.sign(diff_x)) != 0)[0]
            if len(cross) > 0:
                j = cross[0]
                frac = -diff_x[j] / (diff_x[j + 1] - diff_x[j])
                Rx = np.exp(np.log(R_scan[j]) + frac * np.log(R_scan[j + 1] / R_scan[j]))
                Rx_str = f"{Rx:6.0f}"
        A1_10 = 3.0 * Dp[5] / (C_LIGHT * H_CR)
        A1_100 = 3.0 * Dp[6] / (C_LIGHT * H_CR)
        print(f"  {label:<39} | {chi2_bc:5.1f} {chi2_bo:5.1f} {A_bc:.3f} | {Rx_str} {Rb:5.0f} | "
              f"{sl(0,1):+5.2f} {sl(1,2):+5.2f} {sl(3,5):+5.2f} {sl(5,6):+5.2f} | {Dp[1]:.2e} {A1_10:.1e} {A1_100:.1e}")
        return dict(chi2_bc=chi2_bc, chi2_bo=chi2_bo, A_bc=A_bc, Rb=Rb, D200=Dp[1],
                    d_low=sl(0, 1), d_02_1=sl(1, 2), d_2_10=sl(3, 5), d_10_100=sl(5, 6),
                    A1_10=A1_10, A1_100=A1_100)

    print(f"  {'Model (13 DAMPE bins, 26 GV - 12 TV)':<39} | {'c2BC':>5} {'c2BO':>5} {'A_BC':>5} | {'Rx(GV)':>6} {'Rb':>5} | "
          f"{'30-.2':>5} {'.2-1T':>5} {'2-10T':>5} {'10-100':>6} | {'D(200GV)':>8} {'A1(10T)':>7} {'A1(100)':>7}")
    # Benchmarks & standalone
    eval_hybrid_row("Bench: DAMPE GALPROP BPL (0.48->0.20)", lambda R: D_bpl(R, 1.9e29, 200.0, 0.477, 0.20, 0.05))
    eval_hybrid_row("Bench: Genolini19 BIG BPL (0.48->0.30)", lambda R: D_bpl(R, 1.9e29, 247.0, 0.48, 0.30, 0.04))
    eval_hybrid_row("Bench: Single PL Kolmogorov (d=0.333)", lambda R: 1.9e29 * ((R / 200.0) ** (1.0 / 3.0)))
    r_p_si = eval_hybrid_row("Pure SI Halo (MA_fg=0)", lambda R: D_SI_model(R, 0.0))
    r_p_hf = eval_hybrid_row("Pure Halo Fast (weak, L=100, MA=1)", D_h100_w_fn)
    r_p_cv = eval_hybrid_row("Pure Curv-Lem (C=3.5, lc=100, d=0.30)", lambda R: (C_LIGHT / 3.0) * 3.5 * (r_g_cm(R, 2.0e-6) ** 0.3) * ((100.0 * PC_CM) ** 0.7))
    assert r_p_si["chi2_bc"] > 150.0 and r_p_hf["chi2_bc"] > 300.0

    # Symmetric hybrid grid over identical M_A^FG in {0.0, 0.10, 0.15, 0.20, 0.50}
    hyb_res = {}
    for ma in [0.0, 0.10, 0.15, 0.20, 0.50]:
        dsi = lambda R, m=ma: D_SI_model(R, ma_fg=m)
        dcurv_lem5 = lambda R: (C_LIGHT / 3.0) * 5.0 * (r_g_cm(R, 2.0e-6) ** 0.3) * ((100.0 * PC_CM) ** 0.7)
        dcurv_lem10 = lambda R: (C_LIGHT / 3.0) * 10.0 * (r_g_cm(R, 2.0e-6) ** 0.3) * ((100.0 * PC_CM) ** 0.7)
        dcurv_k25 = lambda R: np.full_like(R, 0.07 * C_LIGHT * 100.0 * PC_CM, dtype=float)
        hyb_res[(ma, "fast100")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + HaloFast(weak,L=100)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / D_h100_w_fn(R)), dsi, D_h100_w_fn)
        hyb_res[(ma, "fast50")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + HaloFast(weak,L=50)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / D_h50_w_fn(R)), dsi, D_h50_w_fn)
        hyb_res[(ma, "fastK100")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + HaloFast(kolm,L=100)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / D_h100_k_fn(R)), dsi, D_h100_k_fn)
        hyb_res[(ma, "wim50")] = eval_hybrid_row(f"2ph SI(MA={ma:.2f}) + WIM-BGK(L=50)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 0.1 / D_w50_bgk_fn(R)), dsi, lambda R: 10.0 * D_w50_bgk_fn(R))
        hyb_res[(ma, "curvLem5")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + Curv-Lem(C=5,d=0.3)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / dcurv_lem5(R)), dsi, dcurv_lem5)
        hyb_res[(ma, "curvLem10")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + Curv-Lem(C=10,d=0.3)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / dcurv_lem10(R)), dsi, dcurv_lem10)
        hyb_res[(ma, "curvK25")] = eval_hybrid_row(f"SI(MA={ma:.2f}) + Curv-K25(0.07cL)", lambda R, f=dsi: 1.0 / (1.0 / f(R) + 1.0 / dcurv_k25(R)), dsi, dcurv_k25)
    # Also check two-phase WIM-BGK L=10pc sensitivity at MA=0.10 to demonstrate fine-tuning
    dsi01 = lambda R: D_SI_model(R, ma_fg=0.10)
    r_w10_01 = eval_hybrid_row("2ph SI(MA=0.10) + WIM-BGK(L=10) [FT]", lambda R: 1.0 / (1.0 / dsi01(R) + 0.1 / D_w10_bgk_fn(R)), dsi01, lambda R: 10.0 * D_w10_bgk_fn(R))
    # Alternative lower-v_A Halo with identical beta=3.47 (n_i=0.005, T=4e5 K, B=2 uG -> v_A=61.7 km/s; identical D_fast!)
    dsi_alt = lambda R: D_SI_model(R, ma_fg=0.15, B_uG=2.0, n_i=0.005, T=4.0e5)
    r_alt_f = eval_hybrid_row("Alt Halo(b=3.47,n=.005) SI+Fast(L=50)", lambda R: 1.0 / (1.0 / dsi_alt(R) + 1.0 / D_h50_w_fn(R)), dsi_alt, D_h50_w_fn)
    r_alt_c = eval_hybrid_row("Alt Halo(b=3.47,n=.005) SI+Curv(C=5)", lambda R: 1.0 / (1.0 / dsi_alt(R) + 1.0 / ((C_LIGHT / 3.0) * 5.0 * (r_g_cm(R, 2.0e-6) ** 0.3) * ((100.0 * PC_CM) ** 0.7))), dsi_alt, lambda R: (C_LIGHT / 3.0) * 5.0 * (r_g_cm(R, 2.0e-6) ** 0.3) * ((100.0 * PC_CM) ** 0.7))

    # Assert symmetric key findings (Request 1):
    # 1. Streaming + Halo fast (L=50pc, MA_fg=0.15) fits DAMPE B/C & B/O BETTER than Streaming + Lemoine Curv at same MA_fg!
    assert hyb_res[(0.15, "fast50")]["chi2_bc"] < 6.0 and hyb_res[(0.15, "fast50")]["chi2_bo"] < 6.0
    assert hyb_res[(0.15, "fast50")]["chi2_bc"] < hyb_res[(0.15, "curvLem5")]["chi2_bc"]
    assert hyb_res[(0.15, "fast50")]["chi2_bc"] < hyb_res[(0.15, "curvLem10")]["chi2_bc"]
    assert hyb_res[(0.15, "curvK25")]["chi2_bc"] < 6.5
    # 2. Both hybrids suffer the same FG04 collapse at MA_fg = 0.50 (R_b < 80 GV)
    assert hyb_res[(0.50, "fast100")]["Rb"] < 80.0 and hyb_res[(0.50, "curvLem5")]["Rb"] < 80.0
    # 3. Two-phase WIM-BGK shows extreme fine-tuning between L=50pc and L=10pc
    assert hyb_res[(0.10, "wim50")]["chi2_bc"] < 10.0 and r_w10_01["chi2_bc"] > 150.0
    assert r_alt_f["chi2_bc"] < 15.0 and r_alt_f["chi2_bc"] < r_alt_c["chi2_bc"]

    # ==================================================================================
    # CHECK 5C: CONDITIONAL CURVATURE-SCATTERING SENSITIVITY ANALYSIS
    # ==================================================================================
    print("\n[CHECK 5C] Conditional Curvature-Scattering Sensitivity Table (Request 2)")
    print(f"  {'Case':<44} | {'D(200GV)':>9} {'D(4TV)':>9} {'lam4T(pc)':>9} {'A1(4T)':>8} {'A1(10T)':>8} {'delta':>6}")
    curv_cases = [
        ("Fiducial Halo (Ck=3.5, lc=100, B=2, MA=1)",  3.5, 100.0, 2.0, 2.05, 1.0, 1.0),
        ("Low prefactor (Ck=1.0, lc=100, B=2, MA=1)",  1.0, 100.0, 2.0, 2.05, 1.0, 1.0),
        ("High prefactor(Ck=10., lc=100, B=2, MA=1)", 10.0, 100.0, 2.0, 2.05, 1.0, 1.0),
        ("Smaller lc    (Ck=3.5, lc=30,  B=2, MA=1)",  3.5,  30.0, 2.0, 2.05, 1.0, 1.0),
        ("Local params  (Ck=3.5, lc=30,  B=3, MA=1)",  3.5,  30.0, 3.0, 2.05, 1.0, 1.0),
        ("Sub-Alf Lem3  (Ck=3.5, lc=100, MA=0.5, g=1)",3.5, 100.0, 2.0, 2.05, 0.5, 1.0),
        ("Sub-Alf YL20  (Ck=3.5, lc=100, MA=0.5,1.67)",3.5, 100.0, 2.0, 2.05, 0.5, 1.67),
        ("Sub-Alf YL20  (Ck=3.5, lc=100, MA=0.3,1.67)",3.5, 100.0, 2.0, 2.05, 0.3, 1.67),
        ("Steeper tail  (Ck=3.5, lc=100, ak=2.30)",    3.5, 100.0, 2.0, 2.30, 1.0, 1.0),
        ("Flatter tail  (Ck=3.5, lc=100, ak=1.80)",    3.5, 100.0, 2.0, 1.80, 1.0, 1.0),
        ("Kempski+25 0.07cL (L=100pc, delta=0)",       0.0, 100.0, 2.0, 0.00, 1.0, 1.0),
    ]
    D200_curv_list = []
    for lbl, Ck, lc_pc, B_uG, ak, ma_eff, gamma_ma in curv_cases:
        if ak == 0.0:
            D200 = D4 = D10 = 0.07 * C_LIGHT * (lc_pc * PC_CM)
            delta = 0.0
        else:
            delta = 1.0 + (2.0 / 3.0) * (1.0 - ak)
            ma_fac = (ma_eff ** gamma_ma) ** (1.0 - ak)
            D_c = lambda R: (C_LIGHT / 3.0) * Ck * ma_fac * (r_g_cm(R, B_uG * 1.0e-6) ** delta) * ((lc_pc * PC_CM) ** (1.0 - delta))
            D200, D4, D10 = D_c(200.0), D_c(4000.0), D_c(10000.0)
        D200_curv_list.append(D200)
        lam4_pc = 3.0 * D4 / C_LIGHT / PC_CM
        A1_4 = lam4_pc / 5000.0
        A1_10 = (3.0 * D10 / C_LIGHT / PC_CM) / 5000.0
        print(f"  {lbl:<44} | {D200:9.2e} {D4:9.2e} {lam4_pc:9.2f} {A1_4:8.2e} {A1_10:8.2e} {delta:+6.3f}")
    assert max(D200_curv_list) / min(D200_curv_list) > 50.0  # >1.7 decades sensitivity to unconstrained parameters

    elapsed = time.time() - t0
    print("\n" + "=" * 104)
    print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {elapsed:.2f} s.")
    print("=" * 104)


if __name__ == "__main__":
    main()
