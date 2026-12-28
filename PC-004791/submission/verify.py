#!/usr/bin/env python3
"""
Verification script for PC-004791:
Microphysical MHD turbulence modes governing high-energy Galactic cosmic-ray
pitch-angle scattering (200 GV - 100 TV).

Self-contained Python 3 script using ONLY stdlib, numpy, and scipy.
Verifies and reproduces every analytical and numerical claim in SOLUTION.md:
  Check 1: Collisionality audit of Yan, Zhao & Zhang (2026, arXiv:2605.24143)
           WIM/LISM parameters + 2-species conserving-BGK drift-kinetic dispersion
           (smooth Braginskii <-> Vlasov-Maxwell crossover) + Braginskii electron
           thermal-conduction dominance over ion viscosity + finite e-i equilibration.
  Check 2: Full 2D (k, theta) Yan & Lazarian (2008) NLT fast-mode scattering in the
           WIM/LISM across the full (L, M_A) box under both YZZ26 additive damping
           and self-consistent BGK damping, plus sensitivity checks (c_br, k0=2pi/L,
           cascades s=3/2, 5/3, 2) and break-sign inversion theorem.
  Check 3: Arbitrary-beta Vlasov-Maxwell kinetic damping, closed-form lower bound
           on R_damp, and converged 2D NLT fast-mode transport in the Galactic Halo
           and HIM (beta = 3.47-3.86, Kn >> 1), including grid-convergence verification.
  Check 4: Two-fluid ion-neutral damping in the pristine IBEX LIC
           (Zirnstein et al. 2016) comparing isotropic fast-mode destruction against
           anisotropic Alfvénic field-line bend survival.
  Check 5: Self-consistent streaming-instability equilibrium D_SI(R)
           (Kulsrud & Pearce 1969 + NLLD + Farmer-Goldreich 2004 turbulent damping),
           Goldreich-Sridhar anisotropic Alfvénic bound, and intermittent curvature
           scattering (Lemoine 2023; Kempski et al. 2023, 2025) confronted with
           AMS-02 / DAMPE / CALET B/C and Tibet ASgamma / HAWC+IceCube / LHAASO
           anisotropy.
"""

import time
import warnings
import numpy as np
from scipy import special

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


def coulomb_log(n_e, T):
    """NRL Plasma Formulary ion-ion Coulomb logarithm (Z=1, T_i = T_e = T in K, n_e in cm^-3)."""
    T_eV = K_B * T / EV_ERG
    return 23.0 - np.log(np.sqrt(2.0 * n_e) / (T_eV ** 1.5))


def plasma_params(name, T, n_i, B_uG=None, beta=None, L_pc=10.0, M_A=0.5, n_H=0.0):
    """Compute exact CGS plasma parameters for an ISM phase."""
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
    # Braginskii (1965) collision times (eqs. 2.5i, 2.5e):
    tau_i = (3.0 * np.sqrt(M_P) * (K_B * T) ** 1.5) / (4.0 * np.sqrt(np.pi) * n_i * (E_ESU ** 4) * lnL)
    tau_e = (3.0 * np.sqrt(M_E) * (K_B * T) ** 1.5) / (4.0 * np.sqrt(2.0 * np.pi) * n_i * (E_ESU ** 4) * lnL)

    l_mfpi = v_thi * tau_i
    l_mfpe = v_the * tau_e

    # Braginskii (1965) parallel viscosity eta_0 and parallel electron thermal diffusivity chi_par_e
    eta_0 = 0.96 * n_i * K_B * T * tau_i
    nu_par = eta_0 / rho_i
    chi_par_e = (3.16 / 1.5) * (K_B * T / M_E) * tau_e

    # Thermal proton gyrofrequency and gyroradius
    Omega_p0 = E_ESU * B / (M_P * C_LIGHT)
    r_cp = v_thi / Omega_p0

    # H+ - H momentum-transfer rate coefficient <sigma v>_in ~ 2.0e-9 cm^3 s^-1 at T ~ 7500 K
    sv_in = 2.0e-9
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
    """Exact ideal-MHD fast-mode phase speed v_f/v_A and unit velocity eigenvector (e_perp, e_par)."""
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
    """Exact arbitrary-beta Braginskii parallel ion viscous damping rate (s^-1)."""
    _, e_perp, e_par = fast_mode_mhd(theta, p["beta_ion"])
    S_over_k = (2.0 / 3.0) * np.cos(theta) * e_par - (1.0 / 3.0) * np.sin(theta) * e_perp
    return 1.5 * p["nu_par"] * (k ** 2) * (S_over_k ** 2)


def gamma_braginskii_cond_coupled(k, theta, p, nu_eq_scale=1.0):
    """
    Exact two-fluid Braginskii parallel electron thermal conduction damping rate with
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
    """Exact plasma dispersion function Z(zeta) = i * sqrt(pi) * w(zeta)."""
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
    """Exact 3x3 particle-, parallel-momentum-, and energy-conserving BGK drift-kinetic moments."""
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
    """Track the exact least-damped kinetic Vlasov-Maxwell fast-mode root w(theta)=omega/(k v_A)."""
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


def gamma_bgk_exact(k, theta, p, w_vlasov_hint):
    """Exact 2-species conserving-BGK kinetic fast-mode damping rate (s^-1)."""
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


def gamma_ion_neutral_fast(k, p):
    """Exact two-fluid ion-neutral fast-mode dispersion damping rate (Kulsrud & Pearce 1969; Xu & Lazarian 2017)."""
    if p["n_H"] <= 0.0:
        return 0.0
    chi = p["n_H"] / p["n_i"]
    nu_ni = p["nu_ni"]
    kv = k * p["v_Ai"]
    coeffs = [1.0, 1j * (1.0 + chi) * nu_ni, -(kv ** 2), -1j * nu_ni * (kv ** 2)]
    roots = np.roots(coeffs)
    prop = [r for r in roots if r.real > 0.0]
    if not prop:
        return max(0.0, -min(r.imag for r in roots))
    r_best = max(prop, key=lambda r: r.real)
    return max(0.0, -r_best.imag)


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
    """Log-clustered theta grid resolving narrow quasi-slab cones (theta ~ 0.01-15 deg) and oblique angles."""
    th_split = 0.25  # ~14.3 deg
    th1 = np.geomspace(1.0e-4, th_split, n_log, endpoint=False)
    th2 = np.linspace(th_split, 0.5 * np.pi - 1.0e-3, n_lin)
    thetas = np.concatenate([th1, th2])
    # Trapezoidal integration weights
    w = np.zeros_like(thetas)
    w[0] = 0.5 * (thetas[1] - thetas[0])
    w[-1] = 0.5 * (thetas[-1] - thetas[-2])
    w[1:-1] = 0.5 * (thetas[2:] - thetas[:-2])
    return thetas, w


def build_bgk_table(thetas, p, w_vl_arr, k_min_tab, k_max_tab, n_k_tab=140):
    """
    Precompute log10(Gamma_BGK(k, theta)) on a (n_theta, n_k_tab) grid for fixed
    plasma parameters (T, n_i, B0), independent of outer scale L and M_A.
    """
    logk_grid = np.linspace(np.log10(k_min_tab), np.log10(k_max_tab), n_k_tab)
    ks = 10.0 ** logk_grid
    tab = np.zeros((len(thetas), n_k_tab))
    for i, th in enumerate(thetas):
        for j, k in enumerate(ks):
            tab[i, j] = gamma_bgk_exact(k, th, p, w_vl_arr[i])
    return logk_grid, tab


def compute_kc_grid(thetas, p, w_vl_arr, mode="bgk", cascade="weak", bgk_cache=None):
    """Solve Gamma(k, theta) = tau_cas^-1(k) for cutoff wavenumber k_c(theta)."""
    k_min = 1.0 / p["L"]
    k_cap = 1.0 / p["r_cp"]
    k_c = np.zeros_like(thetas)

    # Fast analytical shortcut for purely collisionless high-Kn regime (Halo/HIM):
    pure_vlasov = (mode == "bgk") and (k_min * p["l_mfpi"] > 10.0)
    if pure_vlasov and cascade in ("weak", "shock", "kolm"):
        for i, th in enumerate(thetas):
            gam_over_kvA = max(0.0, -w_vl_arr[i].imag)
            if gam_over_kvA <= 1.0e-30:
                k_c[i] = k_cap
            elif cascade == "weak":
                kc = ((p["M_A"] ** 4) / (gam_over_kvA ** 2)) / p["L"]
                k_c[i] = np.clip(kc, k_min, k_cap)
            elif cascade == "shock":
                kc = ((p["M_A"] ** 2) / (gam_over_kvA ** 2)) / p["L"]
                k_c[i] = np.clip(kc, k_min, k_cap)
            elif cascade == "kolm":
                kc = ((p["M_A"] / gam_over_kvA) ** 3) / p["L"]
                k_c[i] = np.clip(kc, k_min, k_cap)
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
                # Linear interpolation in log10(k) of log(Gamma/tau_cas^-1) = 0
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
                gam = gamma_bgk_exact(k, th, p, w_vl_arr[i])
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
                        gm = gamma_bgk_exact(km, th, p, w_vl_arr[i])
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
    """
    2D (k, theta) Yan & Lazarian (2008) NLT pitch-angle diffusion D_mumu(mu, R)
    and parallel diffusion coefficient D_par(R) = (c^2/4) int_0^1 (1-mu^2)^2 / D_mumu dmu.
    """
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

    # Precompute k-grid per angle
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
    nu_4T = None
    shape_4T = np.nan

    sqrt_pi = np.sqrt(np.pi)
    for ir, R_GV in enumerate(R_grid):
        rg = r_g_cm(R_GV, p["B"])
        Omega = C_LIGHT / rg
        D_ttd = np.zeros(n_mu)
        D_gyro = np.zeros(n_mu)

        # Vectorized over (mu, k) for each angle
        mu_col = mus[:, None]
        smu_col = s_mus[:, None]
        dv_col = c_br * C_LIGHT * smu_col * np.sqrt(M_A)

        for k_par, k_perp, omega_w, spec_w in active_angles:
            w_arg = smu_col * (k_perp[None, :] * rg)
            J0p_sq = special.j1(w_arg) ** 2
            J1p_sq = (0.5 * (special.j0(w_arg) - special.jv(2, w_arg))) ** 2
            sigma = dv_col * k_par[None, :]

            kp_c_mu = (C_LIGHT * mu_col) * k_par[None, :]
            # TTD (n=0)
            a0p = (kp_c_mu - omega_w[None, :]) / sigma
            a0m = (kp_c_mu + omega_w[None, :]) / sigma
            # Clip exponent argument to avoid underflow RuntimeWarning
            res0 = (sqrt_pi / sigma) * (
                np.exp(-np.minimum(a0p * a0p, 700.0)) +
                np.exp(-np.minimum(a0m * a0m, 700.0))
            )
            # Gyroresonance (n=+-1)
            agp = (kp_c_mu - Omega) / sigma
            agm = (kp_c_mu + Omega) / sigma
            resg = (2.0 * sqrt_pi / sigma) * (
                np.exp(-np.minimum(agp * agp, 700.0)) +
                np.exp(-np.minimum(agm * agm, 700.0))
            )

            D_ttd += (J0p_sq * res0) @ spec_w
            D_gyro += (J1p_sq * resg) @ spec_w

        pref_mu = (Omega ** 2) * (1.0 - mus ** 2)
        D_ttd *= pref_mu
        D_gyro *= pref_mu
        Dtot = D_ttd + D_gyro
        integrand = ((1.0 - mus ** 2) ** 2) / np.maximum(Dtot, 1.0e-300)
        Dpars[ir] = 0.25 * (C_LIGHT ** 2) * np.trapezoid(integrand, mus)

        if abs(R_GV - 4000.0) < 1.0:
            nu_s = 2.0 * Dtot / (1.0 - mus ** 2)
            i01 = int(np.argmin(np.abs(mus - 0.1)))
            i07 = int(np.argmin(np.abs(mus - 0.7)))
            shape_4T = nu_s[i01] / nu_s[i07]
            nu_4T = (mus, nu_s, 2.0 * D_ttd / (1.0 - mus ** 2), 2.0 * D_gyro / (1.0 - mus ** 2))

    d1 = np.log(Dpars[2] / Dpars[0]) / np.log(R_grid[2] / R_grid[0])    # 0.2 - 2 TV
    d2 = np.log(Dpars[4] / Dpars[2]) / np.log(R_grid[4] / R_grid[2])    # 2 - 10 TV
    d3 = np.log(Dpars[6] / Dpars[4]) / np.log(R_grid[6] / R_grid[4])    # 10 - 100 TV
    return dict(
        R_grid=R_grid, Dpars=Dpars, D200=Dpars[0], D4T=Dpars[3], D100T=Dpars[6],
        lam4T=3.0 * Dpars[3] / C_LIGHT / PC_CM,
        d1=d1, d2=d2, d3=d3, shape_4T=shape_4T, nu_4T=nu_4T, kc_grid=kc_grid
    )


def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-004791 VERIFICATION SUITE")
    print("=" * 100)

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
    # Dimensionless collisionality ratios at 4 TV, theta=45 deg
    th45 = 0.25 * np.pi
    k_4T = 1.0 / rg_4T
    om_4T = k_4T * fast_mode_mhd(th45, p_wim10["beta_ion"])[0] * p_wim10["v_Ai"]
    om_over_nuii = om_4T * p_wim10["tau_i"]
    kpar_vthe_over_nuee = (k_4T * np.cos(th45)) * p_wim10["l_mfpe"]
    # Temperature required for Kn_i(4 TV) = 1 at fixed n_i = 0.1, beta = 0.16:
    T_kn1 = p_wim10["T"] * (kn_4T ** (-0.4))  # neglecting weak lnL change; check exact numerically!
    # Exact check with lnL included:
    T_lo, T_hi = 7500.0, 1.0e6
    for _ in range(40):
        Tm = 0.5 * (T_lo + T_hi)
        pm = plasma_params("tmp", T=Tm, n_i=0.1, beta=0.16)
        if pm["l_mfpi"] / r_g_cm(4000.0, pm["B"]) < 1.0:
            T_lo = Tm
        else:
            T_hi = Tm
    T_kn1_exact = 0.5 * (T_lo + T_hi)

    print(f"  YZZ26 WIM: B0 = {p_wim10['B_uG']:.2f} uG, v_A = {p_wim10['v_Ai']/1e5:.2f} km/s, "
          f"v_thi = {p_wim10['v_thi']/1e5:.2f} km/s, lnL = {p_wim10['lnL']:.2f}")
    print(f"  tau_i = {p_wim10['tau_i']:.3e} s, l_mfp_i = {p_wim10['l_mfpi']/AU_CM:.3f} AU, "
          f"l_mfp_e = {p_wim10['l_mfpe']/AU_CM:.3f} AU")
    print(f"  r_g(200 GV) = {rg_200/AU_CM:.2f} AU (Kn={kn_200:.3e}), "
          f"r_g(4 TV) = {rg_4T/AU_CM:.1f} AU (Kn={kn_4T:.3e}), "
          f"r_g(100 TV) = {rg_100T/AU_CM:.1f} AU (Kn={kn_100T:.3e})")
    print(f"  At 4 TV, 45 deg: omega/nu_ii = {om_over_nuii:.3e}, k_par*l_mfp_e = {kpar_vthe_over_nuee:.3e}")
    print(f"  Self-consistent T for Kn_i(4 TV)=1 (at n_i=0.1, beta=0.16): T = {T_kn1_exact:.2e} K (power-law est {T_kn1:.2e} K)")

    # Alternative n_i = 0.05 (if n_gas = n_i + n_e = 0.1) check:
    p_wim_half = plasma_params("WIM_half", T=7500.0, n_i=0.05, beta=0.16, L_pc=10.0, M_A=0.5)
    kn_4T_half = p_wim_half["l_mfpi"] / r_g_cm(4000.0, p_wim_half["B"])
    print(f"  Alt convention (n_i=0.05, n_i+n_e=0.1, beta=0.16): B0={p_wim_half['B_uG']:.2f} uG, Kn_i(4 TV)={kn_4T_half:.3e}")

    # Exact BGK vs Braginskii vs Vlasov table at theta=45 deg
    w_vl_45 = solve_vlasov_curve(np.array([th45]), p_wim10["beta_ion"])[0]
    print(f"\n  {'R(GV)':>9} {'Kn_i':>10} {'Gamma_BGK':>12} {'Brag(v+c)':>12} {'cond/visc':>10} {'Gamma_Vlas':>12} {'BGK/Vlas':>10} {'BGK/cas':>10}")
    bgk_ratios = {}
    for R_GV in [1.0e5, 4000.0, 1000.0, 300.0, 100.0, 30.0, 10.0, 1.0, 0.1]:
        k = 1.0 / r_g_cm(R_GV, p_wim10["B"])
        g_bgk = gamma_bgk_exact(k, th45, p_wim10, w_vl_45)
        gv = gamma_braginskii_visc(k, th45, p_wim10)
        gc = gamma_braginskii_cond_coupled(k, th45, p_wim10)
        g_vl = max(0.0, -w_vl_45.imag) * k * p_wim10["v_Ai"]
        tcas = tau_cas_inv(k, p_wim10, cascade="weak")
        bgk_ratios[R_GV] = (g_bgk, gv, gc, g_vl, g_bgk / g_vl, g_bgk / (gv + gc))
        print(f"  {R_GV:9.1f} {k*p_wim10['l_mfpi']:10.2e} {g_bgk:12.4e} {gv+gc:12.4e} {gc/gv:10.2f} {g_vl:12.4e} {g_bgk/g_vl:10.4f} {g_bgk/tcas:10.3e}")

    # Exact electron fraction of collisionless Vlasov damping at beta=0.16, 45 deg:
    inv_b = 2.0 / (0.16 * (np.cos(th45) ** 2))
    e_term = np.sqrt(M_E / M_P) * np.exp(-(M_E / M_P) * inv_b)
    i_term = 5.0 * np.exp(-inv_b)
    e_frac = e_term / (e_term + i_term)
    print(f"  Electron share of collisionless Vlasov damping at beta=0.16, 45 deg: {100*e_frac:.6f}%")

    # Assert Check 1 key claims:
    assert kn_4T < 3.0e-3 and kn_200 < 0.05 and kn_4T_half < 4.0e-3
    assert T_kn1_exact > 7.0e4
    assert e_frac > 0.999
    assert abs(bgk_ratios[4000.0][5] - 1.0) < 0.03     # BGK matches Braginskii (visc+cond) to <3% at 4 TV
    assert abs(bgk_ratios[1.0e5][5] - 1.0) < 0.03      # BGK matches Braginskii to <3% at 100 TV
    assert bgk_ratios[4000.0][4] < 0.05                # >20x collisional suppression at 4 TV (actual ~22.2x)
    assert bgk_ratios[1.0e5][4] < 0.002                # >500x collisional suppression at 100 TV (actual ~555x)
    assert bgk_ratios[4000.0][2] / bgk_ratios[4000.0][1] > 3.5  # e-conduction exceeds ion viscosity by 3.75x
    assert bgk_ratios[30.0][4] > 2.4                   # intermediate-Kn thermal-conduction overshoot peak
    assert abs(bgk_ratios[0.1][4] - 1.0) < 0.01        # BGK converges to Vlasov to <1% at Kn >> 1

    # Standard WIM e-conduction / ion viscosity check + exact low-beta asymptote check:
    p_std_wim = plasma_params("Std WIM", T=8000.0, n_i=0.1, B_uG=5.0, L_pc=100.0, M_A=0.5)
    k4_sw = 1.0 / r_g_cm(4000.0, p_std_wim["B"])
    ratio_sw = gamma_braginskii_cond_coupled(k4_sw, th45, p_std_wim) / gamma_braginskii_visc(k4_sw, th45, p_std_wim)
    # Exact analytical low-beta asymptote: (3.16 / (0.96*sqrt(2))) * (1/3) * sqrt(m_p/m_e) * beta * cos^2(theta)
    asymp_coeff = (3.16 / (0.96 * np.sqrt(2.0))) * (1.0 / 3.0) * np.sqrt(M_P / M_E)
    p_lowb = plasma_params("LowB", T=7500.0, n_i=0.1, beta=0.01, L_pc=10.0, M_A=0.5)
    k_lowb = 1.0 / r_g_cm(1.0e5, p_lowb["B"])
    ratio_lowb_num = gamma_braginskii_cond_coupled(k_lowb, th45, p_lowb) / gamma_braginskii_visc(k_lowb, th45, p_lowb)
    ratio_lowb_ana = asymp_coeff * 0.01 * (np.cos(th45) ** 2)
    print(f"  Standard WIM (T=8000 K, n=0.1, B=5 uG, beta={p_std_wim['beta']:.3f}): cond/visc at 4 TV, 45 deg = {ratio_sw:.2f}")
    print(f"  Exact low-beta asymptote coeff = {asymp_coeff:.2f}; at beta=0.01, 45 deg: num={ratio_lowb_num:.4f} vs ana={ratio_lowb_ana:.4f} (err={100*abs(ratio_lowb_num-ratio_lowb_ana)/ratio_lowb_ana:.2f}%)")
    # Finite e-i temperature equilibration check at 4 TV and 1 TV:
    k4_w = 1.0 / r_g_cm(4000.0, p_wim10["B"])
    k1_w = 1.0 / r_g_cm(1000.0, p_wim10["B"])
    eq_diff_4T = abs(gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 1.0) - gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 0.0)) / gamma_braginskii_cond_coupled(k4_w, th45, p_wim10, 1.0)
    eq_diff_1T = abs(gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 1.0) - gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 0.0)) / gamma_braginskii_cond_coupled(k1_w, th45, p_wim10, 1.0)
    print(f"  Finite e-i equilibration effect on cond damping (nu_eq vs 0): 4 TV={100*eq_diff_4T:.3f}%, 1 TV={100*eq_diff_1T:.3f}%")
    assert ratio_sw > 5.0
    assert abs(ratio_lowb_num - ratio_lowb_ana) / ratio_lowb_ana < 0.03
    assert eq_diff_4T < 0.005 and eq_diff_1T < 0.005

    # ==================================================================================
    # CHECK 2: FULL 2D NLT WIM/LISM PHASE-SPACE SCAN & BREAK-SIGN INVERSION THEOREM
    # ==================================================================================
    print("\n[CHECK 2] Full 2D NLT Fast-Mode Scan in YZZ26 WIM/LISM (T=7500 K, n=0.1, beta=0.16)")
    thetas, w_th = make_theta_grid(n_log=60, n_lin=60)
    w_vl_wim = solve_vlasov_curve(thetas, p_wim10["beta_ion"])
    i45 = int(np.argmin(np.abs(thetas - th45)))

    # Precompute Gamma_BGK(k, theta) table for fixed WIM plasma (T=7500 K, n_i=0.1, beta=0.16)
    bgk_cache_wim = build_bgk_table(thetas, p_wim10, w_vl_wim, 1.0 / (100.0 * PC_CM), 1.0 / p_wim10["r_cp"], n_k_tab=140)
    # Cross-check cached cutoff against direct bisection at L=10 pc, M_A=0.5:
    kc_direct = compute_kc_grid(thetas, p_wim10, w_vl_wim, mode="bgk", cascade="weak", bgk_cache=None)
    kc_cached = compute_kc_grid(thetas, p_wim10, w_vl_wim, mode="bgk", cascade="weak", bgk_cache=bgk_cache_wim)
    cache_rel = abs(kc_cached[i45] - kc_direct[i45]) / kc_direct[i45]
    print(f"  BGK cache check at 45 deg: direct kc={kc_direct[i45]:.4e} vs cached {kc_cached[i45]:.4e} (rel diff={100*cache_rel:.3f}%)")
    assert cache_rel < 0.005

    # Undamped benchmark
    res_und = eval_fast_nlt(p_wim10, thetas, w_th, w_vl_wim, mode="undamped", cascade="weak")
    print(f"  Undamped benchmark (L=10pc, MA=0.5, s=3/2): D(200GV)={res_und['D200']:.3e}, D(4TV)={res_und['D4T']:.3e}, "
          f"d1={res_und['d1']:+.4f}, d2={res_und['d2']:+.4f}, d3={res_und['d3']:+.4f}, nu(0.1)/nu(0.7)={res_und['shape_4T']:.2f}")
    assert abs(res_und["d1"] - 0.5) < 0.01 and abs(res_und["d2"] - 0.5) < 0.01

    # 20-point (L, M_A) grid for BOTH yzz26 and bgk damping
    L_list = [5.0, 10.0, 25.0, 50.0, 100.0]
    MA_list = [0.3, 0.5, 0.7, 0.9]
    for dmode in ("yzz26", "bgk"):
        print(f"\n  --- Damping mode: {dmode} (20-point scan: L in [5,100] pc, M_A in [0.3,0.9]) ---")
        print(f"  {'L(pc)':>5} {'M_A':>4} {'D(200GV)':>10} {'D(4TV)':>10} {'lam4T':>7} {'d[0.2-2T]':>9} {'d[2-10T]':>9} {'d2-d1':>8} {'nu.1/.7':>8} {'kc45/k4T':>9}")
        n_joint_pass = 0
        n_inverted = 0
        min_kc45_ratio = 1.0e99
        for L_pc in L_list:
            for M_A in MA_list:
                pw = plasma_params("WIM", T=7500.0, n_i=0.1, beta=0.16, L_pc=L_pc, M_A=M_A)
                res = eval_fast_nlt(pw, thetas, w_th, w_vl_wim, mode=dmode, cascade="weak",
                                    bgk_cache=(bgk_cache_wim if dmode == "bgk" else None))
                kc45_rat = res["kc_grid"][i45] / k_4T
                min_kc45_ratio = min(min_kc45_ratio, kc45_rat)
                br = res["d2"] - res["d1"]
                if br > 0.0:
                    n_inverted += 1
                if (0.8e29 <= res["D200"] <= 4.0e29) and (res["d1"] >= 0.25):
                    n_joint_pass += 1
                print(f"  {L_pc:5.0f} {M_A:4.1f} {res['D200']:10.2e} {res['D4T']:10.2e} {res['lam4T']:7.2f} "
                      f"{res['d1']:+9.3f} {res['d2']:+9.3f} {br:+8.3f} {res['shape_4T']:8.2f} {kc45_rat:9.2e}")
                if dmode == "bgk" and res["D200"] >= 0.9e29:
                    assert res["d1"] < -0.15
        print(f"  Summary ({dmode}): inverted break (d2-d1>0) = {n_inverted}/20, joint B/C pass = {n_joint_pass}/20, min(kc45/k4T) = {min_kc45_ratio:.2f}")
        assert n_inverted == 20
        assert n_joint_pass == 0
        if dmode == "bgk":
            assert min_kc45_ratio > 1.5

    # Sensitivity checks in WIM (c_br, k0=2pi/L, shock s=2, kolm s=5/3)
    print("\n  --- WIM sensitivity checks (L=10 pc, M_A=0.5 unless noted) ---")
    for label, pw, dmode, cas, c_br in [
        ("BGK c_br=0.5", p_wim10, "bgk", "weak", 0.5),
        ("BGK c_br=1.5", p_wim10, "bgk", "weak", 1.5),
        ("BGK k0=2pi/L (L=10pc)", plasma_params("w2p", 7500.0, 0.1, beta=0.16, L_pc=10.0/(2*np.pi), M_A=0.5), "bgk", "weak", 1.0),
        ("BGK k0=2pi/L (L=50pc)", plasma_params("w502p", 7500.0, 0.1, beta=0.16, L_pc=50.0/(2*np.pi), M_A=0.5), "bgk", "weak", 1.0),
        ("yzz26 k0=2pi/L (L=50pc)", plasma_params("y502p", 7500.0, 0.1, beta=0.16, L_pc=50.0/(2*np.pi), M_A=0.5), "yzz26", "weak", 1.0),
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
    print("\n[CHECK 3] Galactic Halo & HIM Arbitrary-beta Vlasov-Maxwell Fast-Mode Exclusion Bound")
    p_halo05 = plasma_params("Halo (MA=0.5)", T=1.0e6, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=0.5)
    p_halo10 = plasma_params("Halo (MA=1.0)", T=1.0e6, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=1.0)
    p_him05 = plasma_params("HIM/LB (MA=0.5)", T=1.0e6, n_i=0.005, B_uG=3.0, L_pc=100.0, M_A=0.5)
    p_him10 = plasma_params("HIM/LB (MA=1.0)", T=1.0e6, n_i=0.005, B_uG=3.0, L_pc=100.0, M_A=1.0)
    p_halolb = plasma_params("Halo low-b (b=0.69)", T=2.0e5, n_i=0.002, B_uG=2.0, L_pc=100.0, M_A=0.5)

    w_vl_halo = solve_vlasov_curve(thetas, p_halo05["beta_ion"])
    w_vl_him = solve_vlasov_curve(thetas, p_him05["beta_ion"])
    w_vl_hlb = solve_vlasov_curve(thetas, p_halolb["beta_ion"])

    # Closed-form minimum oblique damping rate across the oblique band (20 deg <= theta <= 88.6 deg)
    # Note: electron TTD peaks at theta ~ 87.4 deg (-wi = 0.172) and turns off exponentially only for theta > 88.6 deg.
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

    # Grid convergence check + verify perpendicular sliver theta > 88 deg contributes < 0.5% of scattering
    thetas_fine, w_th_fine = make_theta_grid(n_log=120, n_lin=120)
    w_vl_halo_fine = solve_vlasov_curve(thetas_fine, p_halo05["beta_ion"])
    res_h05_std = eval_fast_nlt(p_halo05, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", n_k=140, n_mu=36)
    res_h05_fine = eval_fast_nlt(p_halo05, thetas_fine, w_th_fine, w_vl_halo_fine, mode="bgk", cascade="weak", n_k=240, n_mu=48)
    res_h05_no88 = eval_fast_nlt(p_halo05, thetas, w_th, w_vl_halo, mode="bgk", cascade="weak", n_k=140, n_mu=36, theta_max=np.deg2rad(88.0))
    rel_err_D = abs(res_h05_std["D4T"] - res_h05_fine["D4T"]) / res_h05_fine["D4T"]
    abs_err_d = abs(res_h05_std["d1"] - res_h05_fine["d1"])
    sliver_frac = abs(res_h05_no88["D4T"] - res_h05_std["D4T"]) / res_h05_std["D4T"]
    sliver_dd = abs(res_h05_no88["d1"] - res_h05_std["d1"])
    print(f"  Grid convergence (Halo MA=0.5): std D4T={res_h05_std['D4T']:.4e} vs fine {res_h05_fine['D4T']:.4e} "
          f"(rel diff={100*rel_err_D:.3f}%, |dd1|={abs_err_d:.5f})")
    print(f"  Perpendicular sliver (theta>88 deg) impact on Halo D4T: {100*sliver_frac:.4f}% (|dd1|={sliver_dd:.2e})")
    assert rel_err_D < 0.01 and abs_err_d < 0.005 and sliver_frac < 0.005 and sliver_dd < 1.0e-4

    k4_h = 1.0 / r_g_cm(4000.0, p_halo05["B"])
    thc_h05_deg = np.rad2deg(thetas[(thetas < np.deg2rad(45.0)) & (res_h05_std["kc_grid"] >= k4_h)][-1])
    print(f"  Halo surviving quasi-slab cone at 4 TV (MA=0.5): theta_c = {thc_h05_deg:.2f} deg")

    print(f"\n  {'Halo / HIM model':<32} {'D(200GV)':>10} {'D(4TV)':>10} {'lam4T(pc)':>9} {'d[0.2-2T]':>9} {'d[2-10T]':>9} {'d[10-100T]':>10}")
    halo_models = [
        ("Halo b=3.47 L=100pc MA=0.5 weak", p_halo05, w_vl_halo, "weak"),
        ("Halo b=3.47 L=100pc MA=1.0 weak", p_halo10, w_vl_halo, "weak"),
        ("Halo b=3.47 L=100pc MA=0.5 shock", p_halo05, w_vl_halo, "shock"),
        ("Halo b=3.47 L=100pc MA=0.5 kolm", p_halo05, w_vl_halo, "kolm"),
        ("Halo b=3.47 L=100pc MA=1.0 kolm", p_halo10, w_vl_halo, "kolm"),
        ("Halo b=0.69 L=100pc MA=0.5 weak", p_halolb, w_vl_hlb, "weak"),
        ("HIM/LB b=3.86 L=100pc MA=0.5 weak", p_him05, w_vl_him, "weak"),
        ("HIM/LB b=3.86 L=100pc MA=1.0 weak", p_him10, w_vl_him, "weak"),
    ]
    halo_res_map = {}
    for label, pm, wvl, cas in halo_models:
        r = eval_fast_nlt(pm, thetas, w_th, wvl, mode="bgk", cascade=cas)
        halo_res_map[label] = r
        print(f"  {label:<32} {r['D200']:10.2e} {r['D4T']:10.2e} {r['lam4T']:9.1f} {r['d1']:+9.4f} {r['d2']:+9.4f} {r['d3']:+10.4f}")
        assert r["d1"] < 0.05 and r["d2"] < 0.05
        if cas == "shock":
            assert r["d1"] < -0.25 and r["d2"] < -0.25
    assert R_damp_MA1 > 7.5e4 and R_damp_MA05 > 1.2e6
    assert damp_ratio_1deg > 300.0

    # ==================================================================================
    # CHECK 4: IBEX PARTIALLY IONIZED LIC — ISOTROPIC FAST MODES vs ANISOTROPIC BENDS
    # ==================================================================================
    print("\n[CHECK 4] Pristine IBEX LIC (Zirnstein et al. 2016): Fast Modes vs Alfvénic Field-Line Bends")
    print(f"  {'L(pc)':>5} {'M_A':>4} {'l_c_IN(AU)':>11} {'rg(4TV)':>9} {'G_IN/cas(fast)':>15} {'G_IN/cas(Alf 4TV)':>18} {'G_IN/cas(Alf 200GV)':>20}")
    for L_pc, M_A in [(1.0, 0.5), (1.0, 1.0), (5.0, 0.5), (10.0, 0.5), (10.0, 1.0)]:
        p_lic = plasma_params("LIC", T=7500.0, n_i=0.09, B_uG=2.93, L_pc=L_pc, M_A=M_A, n_H=0.154)
        k_min = 1.0 / p_lic["L"]
        rg4 = r_g_cm(4000.0, p_lic["B"])
        rg200 = r_g_cm(200.0, p_lic["B"])
        k4 = 1.0 / rg4
        # Find fast-mode ion-neutral cutoff scale l_c_IN
        ks = np.geomspace(k_min, k4 * 10.0, 500)
        kc_in = k_min
        for k in ks:
            if gamma_ion_neutral_fast(k, p_lic) >= ((k / p_lic["L"]) ** 0.5) * (M_A ** 2) * p_lic["v_Atot"]:
                kc_in = k
                break
        g_fast_rat = gamma_ion_neutral_fast(k4, p_lic) / (((k4 / p_lic["L"]) ** 0.5) * (M_A ** 2) * p_lic["v_Ai"])

        # Anisotropic GS95 Alfvénic bend of perpendicular scale l_perp = r_g:
        # k_par = L^(-1/3) * l_perp^(-2/3) * M_A^(4/3); cascade rate tau_cas^-1 = k_par * v_Atot
        xi_n = p_lic["n_H"] / (p_lic["n_i"] + p_lic["n_H"])
        kpar_4 = (p_lic["L"] ** (-1.0 / 3.0)) * (rg4 ** (-2.0 / 3.0)) * (M_A ** (4.0 / 3.0))
        kpar_200 = (p_lic["L"] ** (-1.0 / 3.0)) * (rg200 ** (-2.0 / 3.0)) * (M_A ** (4.0 / 3.0))
        # Exact 2-fluid ion-neutral damping of Alfven wave at k_par:
        # (same cubic dispersion relation with k -> k_par!)
        g_alf_4 = gamma_ion_neutral_fast(kpar_4, p_lic) / (kpar_4 * p_lic["v_Atot"])
        g_alf_200 = gamma_ion_neutral_fast(kpar_200, p_lic) / (kpar_200 * p_lic["v_Atot"])

        print(f"  {L_pc:5.1f} {M_A:4.1f} {1.0/kc_in/AU_CM:11.0f} {rg4/AU_CM:9.1f} {g_fast_rat:15.1f} {g_alf_4:18.4f} {g_alf_200:20.4f}")
        assert (1.0 / kc_in) > 5.0 * rg4    # Fast modes destroyed well above r_g(4 TV)
        assert g_fast_rat > 5.0
        assert g_alf_4 < 0.25               # Anisotropic Alfvénic bends survive at 4 TV!

    # Also verify WIM perpendicular Braginskii viscosity suppression (Omega_p0 * tau_i)^2:
    mag_param_wim = p_wim10["Omega_p0"] * p_wim10["tau_i"]
    print(f"  WIM magnetization parameter Omega_p0 * tau_i = {mag_param_wim:.2e} => perp viscosity suppressed by {(mag_param_wim**2):.2e}x")
    print(f"  Halo thermal proton gyroscale r_cp = {p_halo05['r_cp']/AU_CM:.2e} AU << r_g(200 GV) = {r_g_cm(200.0, p_halo05['B'])/AU_CM:.1f} AU")
    assert mag_param_wim > 1.0e5

    # ==================================================================================
    # CHECK 5: STREAMING INSTABILITY, GS95 ALFVÉNIC BOUND & INTERMITTENT CURVATURE BENDS
    # ==================================================================================
    print("\n[CHECK 5] Self-Confinement (Streaming Instability), GS95 Alfvénic Bound & Curvature Scattering")
    H_CR = 5.0e3 * PC_CM  # Galactic halo height L_H = 5 kpc (Weinrich et al. 2020, arXiv:2004.00441)
    pref_si = (np.pi / 4.0) * (1.7 / 2.7)  # Kulsrud & Pearce (1969) for dN/dE ~ E^-2.7

    for label, p_si in [
        ("Halo (L=100pc, MA=0.5, FG04+NLLD)", p_halo05),
        ("Halo (pure NLLD, MA=0)", plasma_params("HaloN", 1.0e6, 0.002, B_uG=2.0, L_pc=100.0, M_A=0.0)),
        ("WIM  (pure NLLD, MA=0)", plasma_params("WIMN", 7500.0, 0.1, beta=0.16, L_pc=10.0, M_A=0.0)),
    ]:
        R_si = np.array([10.0, 50.0, 200.0, 300.0, 1000.0, 4000.0, 10000.0])
        D_si = np.zeros_like(R_si)
        for i, R_GV in enumerate(R_si):
            rg = r_g_cm(R_GV, p_si["B"])
            n_cr = 9.8e-14 * ((R_GV / 100.0) ** (-1.7))  # AMS-02 proton spectrum
            a_cr = pref_si * p_si["Omega_p0"] * (n_cr / p_si["n_i"])
            b_nl = (1.0 / (3.0 * np.sqrt(2.0 * np.pi))) * p_si["v_thi"] * C_LIGHT
            c_fg = (p_si["v_Ai"] / np.sqrt(rg * p_si["L"])) * (p_si["M_A"] ** 2)
            A_q = a_cr / (H_CR * p_si["v_Ai"])
            B_q = -(a_cr + c_fg)
            C_q = -b_nl
            D_si[i] = (-B_q + np.sqrt(B_q ** 2 - 4.0 * A_q * C_q)) / (2.0 * A_q)
        d_si = np.log(D_si[4] / D_si[2]) / np.log(R_si[4] / R_si[2])
        D_obs_4T = 2.0e29 * ((4000.0 / 200.0) ** 0.4)
        print(f"  {label:<35}: D_SI(200GV)={D_si[2]:.2e}, D_SI(4TV)={D_si[5]:.2e} "
              f"({D_si[5]/D_obs_4T:.1f}x D_obs), delta_SI[0.2-1TV]={d_si:+.3f}")
        assert d_si > 0.65              # Steep self-confinement slope (>0.65), incompatible with B/C above 300 GV
        assert D_si[5] > 3.0 * D_obs_4T # Self-confinement fails at 4 TV even with zero turbulent damping!

    # Goldreich-Sridhar anisotropic Alfvénic cascade lower bound
    for label, B_uG, L_pc, M_A in [("Halo (2uG, 100pc, MA=0.5)", 2.0, 100.0, 0.5),
                                   ("WIM  (5.7uG, 10pc, MA=0.5)", 5.7, 10.0, 0.5)]:
        B = B_uG * 1.0e-6
        L = L_pc * PC_CM
        rg4 = r_g_cm(4000.0, B)
        D_alf_4T = (np.pi / 3.0) * C_LIGHT * L * (M_A ** (-28.0 / 3.0)) * ((L / rg4) ** 1.5)
        print(f"  GS95 Alfvénic lower bound {label} at 4 TV: D_par >= {D_alf_4T:.2e} cm^2/s")
        assert D_alf_4T > 1.0e38

    # Intermittent sharp field-line curvature scattering (Lemoine 2023: P(kappa) ~ kappa^-2.5 => lambda = C_k r_g^0.3 l_c^0.7)
    B_h = 2.0e-6
    lc_h = 100.0 * PC_CM
    Ck_fit = 3.5  # O(1) dimensionless coefficient
    D_curv_200 = (C_LIGHT / 3.0) * Ck_fit * (r_g_cm(200.0, B_h) ** 0.3) * (lc_h ** 0.7)
    D_curv_4T = (C_LIGHT / 3.0) * Ck_fit * (r_g_cm(4000.0, B_h) ** 0.3) * (lc_h ** 0.7)
    D_curv_100T = (C_LIGHT / 3.0) * Ck_fit * (r_g_cm(1.0e5, B_h) ** 0.3) * (lc_h ** 0.7)
    lam_curv_4T_loc = Ck_fit * (r_g_cm(4000.0, 3.0e-6) ** 0.3) * ((30.0 * PC_CM) ** 0.7) / PC_CM
    # Diffusive dipole anisotropy estimate A_1 = (lambda_par / L_CR) * cos(psi_B), L_CR ~ 5 kpc
    A1_4T_est = lam_curv_4T_loc / 5000.0
    print(f"  Curvature scattering (Lemoine 2023, delta=0.30, Halo l_c=100pc, C_k={Ck_fit}):")
    print(f"    D(200GV)={D_curv_200:.2e}, D(4TV)={D_curv_4T:.2e}, D(100TV)={D_curv_100T:.2e} cm^2/s")
    print(f"    Local (B=3uG, l_c=30pc): lam(4TV)={lam_curv_4T_loc:.2f} pc => A_1(4TV, L_CR=5kpc) ~ {A1_4T_est:.2e}")
    assert 1.0e29 <= D_curv_200 <= 3.0e29
    assert 3.5e29 <= D_curv_4T <= 1.2e30

    # Hybrid check: self-confinement + Halo fast modes vs + Curvature bends across 0.2-100 TV
    R_hyb = np.array([200.0, 1000.0, 2000.0, 4000.0, 10000.0, 100000.0])
    D_fast_h10 = halo_res_map["Halo b=3.47 L=100pc MA=1.0 weak"]["D4T"]  # ~1.25e30 (constant within 0.7%)
    D_curv_hyb = (C_LIGHT / 3.0) * 5.0 * (r_g_cm(R_hyb, B_h) ** 0.3) * (lc_h ** 0.7)
    for h_label, ma_fg in [("Halo NLLD (MA_fg=0)", 0.0), ("Halo NLLD+FG (MA_fg=0.1)", 0.1)]:
        p_h = plasma_params("H", 1.0e6, 0.002, B_uG=2.0, L_pc=100.0, M_A=ma_fg)
        D_si_hyb = np.zeros_like(R_hyb)
        for i, R_GV in enumerate(R_hyb):
            rg = r_g_cm(R_GV, p_h["B"])
            n_cr = 9.8e-14 * ((R_GV / 100.0) ** (-1.7))
            a_cr = pref_si * p_h["Omega_p0"] * (n_cr / p_h["n_i"])
            b_nl = (1.0 / (3.0 * np.sqrt(2.0 * np.pi))) * p_h["v_thi"] * C_LIGHT
            c_fg = (p_h["v_Ai"] / np.sqrt(rg * p_h["L"])) * (p_h["M_A"] ** 2)
            A_q = a_cr / (H_CR * p_h["v_Ai"])
            B_q = -(a_cr + c_fg)
            C_q = -b_nl
            D_si_hyb[i] = (-B_q + np.sqrt(B_q ** 2 - 4.0 * A_q * C_q)) / (2.0 * A_q)
        D_hyb_fast = 1.0 / (1.0 / D_si_hyb + 1.0 / D_fast_h10)
        D_hyb_curv = 1.0 / (1.0 / D_si_hyb + 1.0 / D_curv_hyb)
        def sl(D_arr, i1, i2):
            return np.log(D_arr[i2] / D_arr[i1]) / np.log(R_hyb[i2] / R_hyb[i1])
        df_02_1, df_2_10, df_10_100 = sl(D_hyb_fast, 0, 1), sl(D_hyb_fast, 2, 4), sl(D_hyb_fast, 4, 5)
        dc_02_1, dc_2_10, dc_10_100 = sl(D_hyb_curv, 0, 1), sl(D_hyb_curv, 2, 4), sl(D_hyb_curv, 4, 5)
        print(f"  Hybrid {h_label} + Halo fast(MA=1): D(200GV)={D_hyb_fast[0]:.2e}, D(4TV)={D_hyb_fast[3]:.2e}, "
              f"d[0.2-1T]={df_02_1:+.3f}, d[2-10T]={df_2_10:+.3f}, d[10-100T]={df_10_100:+.3f}")
        print(f"  Hybrid {h_label} + Curv(C_k=5)    : D(200GV)={D_hyb_curv[0]:.2e}, D(4TV)={D_hyb_curv[3]:.2e}, "
              f"d[0.2-1T]={dc_02_1:+.3f}, d[2-10T]={dc_2_10:+.3f}, d[10-100T]={dc_10_100:+.3f}")
        assert df_10_100 < 0.10
        assert 0.28 <= dc_10_100 <= 0.36 and dc_10_100 < dc_02_1

    elapsed = time.time() - t0
    print("\n" + "=" * 100)
    print(f"ALL ASSERTIONS PASSED WITH ZERO WARNINGS in {elapsed:.2f} s.")
    print("=" * 100)


if __name__ == "__main__":
    main()
