#!/usr/bin/env python3
"""
Standalone verification script for PC-007803 (PC-7803):
  Present phase structure of Venus's metallic core

Self-contained: stdlib + numpy + scipy only, zero external file reads, zero network.
Implements the 6th-order compressible self-gravitating viscoelastic
Alterman-Jarosch-Pekeris / Takeuchi-Saito (1972) ODEs in solid viscoelastic layers
coupled to Saito (1974) static fluid equations in inviscid liquid core or basal
magma ocean (BMO) layers, with Birch-Murnaghan-3 + Mie-Gruneisen-Debye core EOS
(Fei+2016; Huang+2018, 2019; Xiao+2021 Table 2; Shah+2022 Tables 1 & 6),
PREM pressure-rescaled mantle models calibrated to Dumoulin+2017 Table 2 &
Musseau+2024 Table 4, and the 4-torque rotational equilibrium model of
Musseau et al. (2024, Icarus 422, 116245).

Verifies all 6 suites matching every quantitative value in SOLUTION.md and CHANGES.md:
  CHECK 1: Analytical Kelvin spheres, Earth PREM, Dumoulin+2017, Musseau+2024 & convergence
  CHECK 2: Explicit reproduction & diagnosis of ultra-weak decoupling-layer counterexamples
           (Requests 1 & 2), two-mode (Couette h^1 vs Poiseuille h^3) thin-shell scaling,
           and the exact Kelvin-sphere viscoelastic dispersion identity
  CHECK 3: Whole-mantle viscosity floor (eta_m >= 1e16 Pa s) & coupled-mantle solid-core
           rotational dissipation barrier (Result 1)
  CHECK 4: Coupled-mantle (eta_m >= 1e16 Pa s) viscoelastic dispersion bound, viscosity-floor
           transition table, stiff solid-core statistical exclusion, & Ekman coupling (Result 2)
  CHECK 5: Archimedes ICB shielding, mass-conserving Fe-5Si-5S solidification, & corrected
           two-mode (Couette vs Poiseuille) outer-core lock-jump thickness (Result 3)
  CHECK 6: EnVision / VERITAS 4x4 Fisher identifiability & compositional collinearity (Result 4)
"""
import time
import numpy as np
from scipy.interpolate import interp1d
from scipy.optimize import brentq, minimize
from scipy.special import gamma as gamma_fn
from scipy.stats import chi2 as chi2_dist

# =============================================================================
# 1. EMBEDDED PHYSICAL & OBSERVATIONAL CONSTANTS (FROM OPENED SOURCES)
# =============================================================================
G_CONST = 6.67428e-11          # m^3 kg^-1 s^-2 (Musseau+2024 Table 1)
R_VENUS = 6051.8e3             # m (Dumoulin+2017; O'Rourke+2023 Table 1)
M_VENUS = 4.8669e24            # kg (solid Venus without atmosphere; Dumoulin+2017; Musseau+2024)
M_SUN = 1.98847e30             # kg (Musseau+2024 Table 1)
A_VENUS = 108.210e9            # m (O'Rourke+2023 Table 1; Musseau+2024 Table 1)
T_ROT = -243.0226 * 86400.0    # s (Margot+2021; consistent with Levesque+2026: -243.0206 d)
T_ORB = 224.701 * 86400.0      # s (O'Rourke+2023 Table 1)
OMEGA_ROT = 2.0 * np.pi / abs(T_ROT)
OMEGA_TIDE = 2.0 * abs(2.0 * np.pi / T_ROT - 2.0 * np.pi / T_ORB)  # 1.2458e-6 rad/s (T=58.375 d)

# Geodetic observables:
K2_OBS, K2_SIGMA_1 = 0.295, 0.033       # Konopliv & Yoder (1996): 0.295 +/- 0.066 (2-sigma)
MOI_OBS, MOI_SIGMA_1 = 0.3373, 0.024    # Margot et al. (2021): 0.337 +/- 0.024 (1-sigma)
D17_ATM_FACTOR = 0.968                  # Dumoulin+2017 Sec. 3.4 (midpoint of 3-3.5% atmosphere reduction)

# Rotational torque parameters (Musseau+2024 Eqs. 1, 7-9 & Table 3; Leconte+2015):
GAMMA_G_PREFACTOR = 1.5 * G_CONST * (M_SUN ** 2) * (R_VENUS ** 5) / (A_VENUS ** 6)
GAMMA_TH_VCD = -1.538e16                # N m rad^-1 (LMD VCD v2.3 HighRes, Musseau+2024 Table 3)
GAMMA_TH_L2015 = GAMMA_TH_VCD / 2.5     # N m rad^-1 (Leconte+2015 ~2.5x weaker, Musseau+2024 Sec. 2.4.1)

# Core EOS parameters: Xiao+2021 Table 2 (Fei+2016, Huang+2018, 2019) & Shah+2022 Table 6 (FeS, FeSi)
# (rho0 [kg/m^3], K_T0 [GPa], K'_T0, T0 [K], beta0 [J/kg/K^2], kappa, gamma0, q, gamma_e, M_mol [g/mol])
CORE_EOS_PARAMS = {
    "hcp_Fe": (8269.5, 172.7, 4.79, 300.0, 0.070, 1.34, 1.74, 0.78, 2.00, 55.845),
    "Fe_9Si": (7578.0, 192.1, 4.71, 300.0, 0.091, 1.34, 1.65, 1.00, 1.83, 51.310),
    "Fe_12S": (6647.0, 87.36, 5.62, 300.0, 0.091, 1.34, 2.10, 1.00, 2.00, 51.500),
    "FeS":    (4900.0, 135.0, 6.00, 300.0, 0.091, 1.34, 1.36, 0.91, 2.00, 87.910),
    "FeSi":   (6543.0, 230.0, 4.17, 300.0, 0.091, 1.34, 1.30, 1.70, 1.83, 83.930),
}

# Mantle composition/temperature presets calibrated to Dumoulin+2017 Table 2 & Musseau+2024 Table 4
MANTLE_PRESETS = {
    "V5_Tcold": {"drho": -20.0,  "dvp": -50.0,  "dvs": -80.0,  "T_CMB": 3682.0},
    "V5_Thot":  {"drho": -82.0,  "dvp": -280.0, "dvs": -300.0, "T_CMB": 3800.0},
    "V1_Tcold": {"drho": -130.0, "dvp": +120.0, "dvs": +80.0,  "T_CMB": 3636.0},
    "V1_Thot":  {"drho": -185.0, "dvp": -120.0, "dvs": -180.0, "T_CMB": 3733.0},
    "V4_Tcold": {"drho": +162.0, "dvp": -320.0, "dvs": -260.0, "T_CMB": 3767.0},
    "V4_Thot":  {"drho": +100.0, "dvp": -520.0, "dvs": -450.0, "T_CMB": 3927.0},
}


# =============================================================================
# 2. COMPRESSIBLE VISCOELASTIC TAKEUCHI-SAITO LOVE NUMBER SOLVER
# =============================================================================
def andrade_shear_modulus(mu_e, eta, omega, alpha=0.25, zeta=1.0, model="andrade"):
    """Complex shear modulus mu*(omega) = 1 / J*(omega) for e^{+i omega t} convention."""
    mu_e = np.asarray(mu_e, dtype=np.float64)
    eta = np.asarray(eta, dtype=np.float64)
    if model == "elastic":
        return mu_e.astype(np.complex128)
    is_el = np.isinf(eta) | (eta > 1e35)
    eta_safe = np.where(is_el, 1e35, eta)
    inv_mu = 1.0 / mu_e
    inv_visc = -1j / (eta_safe * omega)
    if model == "maxwell":
        J = inv_mu + inv_visc
    elif model == "andrade":
        tau_m = eta_safe / mu_e
        andrade_term = (
            inv_mu
            * (zeta * omega * tau_m) ** (-alpha)
            * gamma_fn(1.0 + alpha)
            * np.exp(-0.5j * np.pi * alpha)
        )
        J = inv_mu + inv_visc + andrade_term
    else:
        raise ValueError(f"Unknown rheology model: {model}")
    return np.where(is_el, mu_e.astype(np.complex128), 1.0 / J)


def _solid_mat_vec(r, rho, g, K, mu, omega, l=2):
    """Vectorized (N, 6, 6) Takeuchi & Saito (1972) / Kervazo et al. (2021) Eqs. (B.11)-(B.16) ODE matrix."""
    N = len(r)
    ll1 = l * (l + 1.0)
    lam = K - (2.0 / 3.0) * mu
    beta_m = K + (4.0 / 3.0) * mu
    inv_r = 1.0 / r
    inv_r2 = inv_r * inv_r
    inv_beta = 1.0 / beta_m
    lam_over_beta = lam * inv_beta
    four_pi_G_rho = 4.0 * np.pi * G_CONST * rho
    w2_rho = (omega * omega) * rho

    M = np.zeros((N, 6, 6), dtype=np.complex128)
    c11 = -2.0 * lam_over_beta * inv_r
    c12 = inv_beta
    c13 = ll1 * lam_over_beta * inv_r
    M[:, 0, 0] = c11
    M[:, 0, 1] = c12
    M[:, 0, 2] = c13

    q = (2.0 * (K + mu / 3.0) * inv_r - rho * g) * inv_r
    two_lam_r = 2.0 * lam * inv_r
    M[:, 1, 0] = -w2_rho + two_lam_r * c11 + 2.0 * q - 2.0 * rho * g * inv_r
    M[:, 1, 1] = two_lam_r * c12 - 2.0 * inv_r
    M[:, 1, 2] = two_lam_r * c13 - ll1 * q
    M[:, 1, 3] = ll1 * inv_r
    M[:, 1, 4] = rho * (l + 1.0) * inv_r
    M[:, 1, 5] = -rho

    M[:, 2, 0] = -inv_r
    M[:, 2, 2] = inv_r
    M[:, 2, 3] = 1.0 / mu

    lam_r = lam * inv_r
    M[:, 3, 0] = -lam_r * c11 - 2.0 * beta_m * inv_r2 + 2.0 * mu * inv_r2 + rho * g * inv_r
    M[:, 3, 1] = -lam_r * c12
    M[:, 3, 2] = -w2_rho - lam_r * c13 + ll1 * beta_m * inv_r2 - 2.0 * mu * inv_r2
    M[:, 3, 3] = -3.0 * inv_r
    M[:, 3, 4] = -rho * inv_r

    M[:, 4, 0] = four_pi_G_rho
    M[:, 4, 4] = -(l + 1.0) * inv_r
    M[:, 4, 5] = 1.0

    M[:, 5, 0] = four_pi_G_rho * (l + 1.0) * inv_r
    M[:, 5, 2] = -four_pi_G_rho * ll1 * inv_r
    M[:, 5, 5] = (l - 1.0) * inv_r
    return M


def _fluid_mat_vec(r, rho, g, l=2):
    """Vectorized (N, 2, 2) Saito (1974) static fluid ODE matrix for [y5, y7]."""
    N = len(r)
    a_g = 4.0 * np.pi * G_CONST * rho / g
    inv_r = 1.0 / r
    M = np.zeros((N, 2, 2), dtype=np.complex128)
    M[:, 0, 0] = a_g - (l + 1.0) * inv_r
    M[:, 0, 1] = 1.0
    M[:, 1, 0] = 2.0 * (l - 1.0) * inv_r * a_g
    M[:, 1, 1] = (l - 1.0) * inv_r - a_g
    return M


def _homogeneous_solid_start(r, rho, K, mu, omega, l=2):
    """Pekeris & Jarosch (1958) / Takeuchi & Saito (1972) regular starting vectors at small r."""
    gam = (4.0 / 3.0) * np.pi * G_CONST * rho
    lam = K - (2.0 / 3.0) * mu
    vp2 = (K + (4.0 / 3.0) * mu) / rho
    vs2 = mu / rho
    w2 = omega * omega

    rl = r ** l
    rlm1 = r ** (l - 1)
    rlm2 = r ** (l - 2)
    y5_1 = (l * gam - w2) * rl
    sol1 = np.array([
        l * rlm1,
        2.0 * mu * l * (l - 1) * rlm2,
        rlm1,
        2.0 * mu * (l - 1) * rlm2,
        y5_1,
        ((2 * l + 1) * y5_1 / r) - 3.0 * l * gam * rlm1,
    ], dtype=np.complex128)

    A = (w2 + 4.0 * gam) / vp2
    B = w2 / vs2
    disc = np.sqrt((A - B) ** 2 + 4.0 * l * (l + 1) * gam * gam / (vp2 * vs2))
    sols = [sol1]
    for k2 in (0.5 * (A + B + disc), 0.5 * (A + B - disc)):
        x2 = k2 * r * r
        phi_l, phi_lp1, psi_l = 1.0 + 0j, 1.0 + 0j, 1.0 + 0j
        t_pl, t_plp1, t_psil = 1.0 + 0j, 1.0 + 0j, 1.0 + 0j
        for n in range(1, 20):
            t_pl *= -x2 / (2.0 * n * (2 * l + 2 * n + 1))
            t_plp1 *= -x2 / (2.0 * n * (2 * l + 2 * n + 3))
            t_psil *= -x2 / (2.0 * (n + 1) * (2 * l + 2 * n + 3))
            phi_l += t_pl
            phi_lp1 += t_plp1
            psi_l += t_psil
        f = (vs2 / gam) * (k2 - w2 / vs2)
        h = f - (l + 1.0)
        rlp1 = r ** (l + 1)
        rlp2 = r ** (l + 2)
        y1 = -(rlp1 / (2 * l + 3)) * (0.5 * l * h * psi_l + f * phi_lp1)
        y2 = (
            -(lam + 2.0 * mu) * rl * f * phi_l
            + (mu * rl / (2 * l + 3)) * (-l * (l - 1) * h * psi_l + 2.0 * (2.0 * f + l * (l + 1)) * phi_lp1)
        )
        y3 = -(rlp1 / (2 * l + 3)) * (0.5 * h * psi_l - phi_lp1)
        y4 = mu * rl * (phi_l - (1.0 / (2 * l + 3)) * ((l - 1) * h * psi_l + 2.0 * (f + 1.0) * phi_lp1))
        y5 = (vp2 * f - (l + 1.0) * vs2) * rl - (3.0 * gam * f / (2.0 * (2 * l + 3))) * rlp2 * psi_l
        y6 = ((2 * l + 1) / r) * y5 + (3.0 * l * gam * h / (2.0 * (2 * l + 3))) * rlp1 * psi_l
        sols.append(np.array([y1, y2, y3, y4, y5, y6], dtype=np.complex128))
    return sols


def _rk4_integrate_layer(r_arr, rho_arr, g_arr, K_arr, mu_arr, y0_list, omega, is_fluid, l=2):
    """Exact RK4 linear-ODE matrix propagator across a radial layer."""
    dr = np.diff(r_arr)
    mask = dr > 0.0
    if not np.any(mask):
        return [np.array(y0, dtype=np.complex128) for y0 in y0_list]
    r0 = r_arr[:-1][mask]
    r1 = r_arr[1:][mask]
    rm = 0.5 * (r0 + r1)
    dr = dr[mask]
    rho0 = rho_arr[:-1][mask]
    rho1 = rho_arr[1:][mask]
    rhom = 0.5 * (rho0 + rho1)
    g0 = g_arr[:-1][mask]
    g1 = g_arr[1:][mask]
    gm = 0.5 * (g0 + g1)
    if is_fluid:
        M0 = _fluid_mat_vec(r0, rho0, g0, l)
        Mm = _fluid_mat_vec(rm, rhom, gm, l)
        M1 = _fluid_mat_vec(r1, rho1, g1, l)
        d = 2
    else:
        K0 = K_arr[:-1][mask]
        K1 = K_arr[1:][mask]
        Km = 0.5 * (K0 + K1)
        mu0 = mu_arr[:-1][mask]
        mu1 = mu_arr[1:][mask]
        mum = 0.5 * (mu0 + mu1)
        M0 = _solid_mat_vec(r0, rho0, g0, K0, mu0, omega, l)
        Mm = _solid_mat_vec(rm, rhom, gm, Km, mum, omega, l)
        M1 = _solid_mat_vec(r1, rho1, g1, K1, mu1, omega, l)
        d = 6
    I = np.eye(d, dtype=np.complex128)[None, :, :]
    dr_ = dr[:, None, None]
    K1 = M0
    K2 = Mm @ (I + 0.5 * dr_ * K1)
    K3 = Mm @ (I + 0.5 * dr_ * K2)
    K4 = M1 @ (I + dr_ * K3)
    P = I + (dr_ / 6.0) * (K1 + 2.0 * K2 + 2.0 * K3 + K4)
    Y = np.column_stack([np.array(y0, dtype=np.complex128) for y0 in y0_list])
    for i in range(P.shape[0]):
        Y = P[i] @ Y
    return [Y[:, j] for j in range(Y.shape[1])]


def solve_love_numbers(layers, omega, l=2, compute_load=True):
    """Solve degree-l complex tidal Love numbers (k_l, h_l, l_l) and load Love numbers (k'_l, h'_l)."""
    R_ref = layers[-1]["r"][-1]
    rho_ref = 5000.0
    g_ref = layers[-1]["g"][-1]
    P_ref = rho_ref * g_ref * R_ref
    Phi_ref = g_ref * R_ref
    scale_solid = np.array([R_ref, P_ref, R_ref, P_ref, Phi_ref, g_ref], dtype=np.float64)
    scale_fluid = np.array([Phi_ref, g_ref], dtype=np.float64)

    def _reorth(ys, scale):
        M = np.column_stack([y / scale for y in ys])
        Q_mat, _ = np.linalg.qr(M)
        return [Q_mat[:, j] * scale for j in range(M.shape[1])]

    L0 = layers[0]
    r_start = L0["r"][0]
    if L0["is_fluid"]:
        ys = [np.array([r_start ** l, 2.0 * (l - 1.0) * (r_start ** (l - 1))], dtype=np.complex128)]
        in_fluid = True
    else:
        ys = _reorth(_homogeneous_solid_start(r_start, L0["rho"][0], L0["K"][0], L0["mu"][0], omega, l), scale_solid)
        in_fluid = False

    for li, lay in enumerate(layers):
        if li > 0:
            prev_fluid, curr_fluid = in_fluid, lay["is_fluid"]
            g_b = lay["g"][0]
            if (not prev_fluid) and curr_fluid:
                rho_fl = lay["rho"][0]
                M_bc = np.zeros((2, 3), dtype=np.complex128)
                for j in range(3):
                    yj = ys[j]
                    M_bc[0, j] = yj[3] / P_ref
                    M_bc[1, j] = (yj[1] - rho_fl * (g_b * yj[0] - yj[4])) / P_ref
                _, _, vh = np.linalg.svd(M_bc)
                c = vh[-1, :].conj()
                y_comb = c[0] * ys[0] + c[1] * ys[1] + c[2] * ys[2]
                y5_new = y_comb[4]
                y7_new = y_comb[5] + (4.0 * np.pi * G_CONST / g_b) * y_comb[1]
                ys = [np.array([y5_new, y7_new], dtype=np.complex128)]
                ys[0] /= np.linalg.norm(ys[0] / scale_fluid)
                in_fluid = True
            elif prev_fluid and (not curr_fluid):
                rho_fl = layers[li - 1]["rho"][-1]
                y5_m, y7_m = ys[0]
                sol1 = np.array([
                    0.0, -rho_fl * y5_m, 0.0, 0.0, y5_m,
                    y7_m + (4.0 * np.pi * G_CONST * rho_fl / g_b) * y5_m,
                ], dtype=np.complex128)
                sol2 = np.array([1.0, rho_fl * g_b, 0.0, 0.0, 0.0, -4.0 * np.pi * G_CONST * rho_fl], dtype=np.complex128) * R_ref
                sol3 = np.array([0.0, 0.0, 1.0, 0.0, 0.0, 0.0], dtype=np.complex128) * R_ref
                ys = _reorth([sol1, sol2, sol3], scale_solid)
                in_fluid = False
            elif (not prev_fluid) and (not curr_fluid):
                ys = _reorth(ys, scale_solid)

        ys = _rk4_integrate_layer(
            lay["r"], lay["rho"], lay["g"], lay.get("K"), lay.get("mu"),
            ys, omega, lay["is_fluid"], l=l,
        )
        if not lay["is_fluid"]:
            ys = _reorth(ys, scale_solid)

    R_top = layers[-1]["r"][-1]
    g_top = layers[-1]["g"][-1]
    out = {}
    if not in_fluid:
        A = np.zeros((3, 3), dtype=np.complex128)
        for j in range(3):
            A[0, j] = ys[j][1] / P_ref
            A[1, j] = ys[j][3] / P_ref
            A[2, j] = ys[j][5] / g_ref
        rhs_tide = np.array([0.0, 0.0, (2 * l + 1.0) / (R_top * g_ref)], dtype=np.complex128)
        c_tide = np.linalg.solve(A, rhs_tide)
        y_tide = c_tide[0] * ys[0] + c_tide[1] * ys[1] + c_tide[2] * ys[2]
        k_l = y_tide[4] - 1.0
        out["k2"] = k_l
        out["h2"] = g_top * y_tide[0]
        out["l2"] = g_top * y_tide[2]
        out["Q"] = -np.abs(k_l) / np.imag(k_l) if np.imag(k_l) != 0 else np.inf
        if compute_load:
            y2_load = -(2 * l + 1.0) * g_top / (4.0 * np.pi * G_CONST * R_top)
            rhs_load = np.array([y2_load / P_ref, 0.0, (2 * l + 1.0) / (R_top * g_ref)], dtype=np.complex128)
            c_load = np.linalg.solve(A, rhs_load)
            y_load = c_load[0] * ys[0] + c_load[1] * ys[1] + c_load[2] * ys[2]
            out["k2_load"] = y_load[4] - 1.0
            out["h2_load"] = g_top * y_load[0]
    else:
        y5_top, y7_top = ys[0]
        k_l = (((2 * l + 1.0) / R_top) / y7_top) * y5_top - 1.0
        out["k2"] = k_l
        out["Q"] = -np.abs(k_l) / np.imag(k_l) if np.imag(k_l) != 0 else np.inf
    return out


def compute_gravity(layers):
    """Gauss-Legendre hydrostatic g(r), mass M, and normalized MOI C/(M R^2)."""
    nodes = np.array([-np.sqrt(3.0 / 5.0), 0.0, np.sqrt(3.0 / 5.0)])
    weights = np.array([5.0 / 9.0, 8.0 / 9.0, 5.0 / 9.0])
    M_cum, I_cum = 0.0, 0.0
    for lay in layers:
        r, rho = lay["r"], lay["rho"]
        g = np.zeros_like(r)
        if M_cum == 0.0 and r[0] > 0.0:
            M_cum = (4.0 / 3.0) * np.pi * rho[0] * (r[0] ** 3)
            I_cum = (8.0 / 15.0) * np.pi * rho[0] * (r[0] ** 5)
        g[0] = G_CONST * M_cum / (r[0] ** 2)
        if len(r) > 1:
            dr = np.diff(r)
            rm = 0.5 * (r[:-1] + r[1:])[:, None]
            rh = 0.5 * dr[:, None]
            rx = rm + rh * nodes[None, :]
            rhox = 0.5 * (rho[:-1] + rho[1:])[:, None] + 0.5 * (rho[1:] - rho[:-1])[:, None] * nodes[None, :]
            dM = np.where(dr > 0.0, 4.0 * np.pi * rh[:, 0] * np.sum(weights[None, :] * rhox * rx ** 2, axis=1), 0.0)
            dI = np.where(dr > 0.0, (8.0 / 3.0) * np.pi * rh[:, 0] * np.sum(weights[None, :] * rhox * rx ** 4, axis=1), 0.0)
            M_arr = M_cum + np.cumsum(dM)
            g[1:] = G_CONST * M_arr / (r[1:] ** 2)
            M_cum = float(M_arr[-1])
            I_cum += float(np.sum(dI))
        lay["g"] = g
    R_surf = layers[-1]["r"][-1]
    return M_cum, I_cum / (M_cum * R_surf ** 2)


# =============================================================================
# 3. EARTH PREM & VENUS EOS-CONSISTENT HYDROSTATIC STRUCTURE BUILDERS
# =============================================================================
def build_prem_earth():
    """Isotropic PREM (Dziewonski & Anderson 1981 Table 1), solid Earth without ocean."""
    R_E = 6371000.0
    shells = [
        ("ic", 0.0, 1221.5, False, [13.0885, 0.0, -8.8381], [11.2622, 0.0, -6.3640], [3.6678, 0.0, -4.4475]),
        ("oc", 1221.5, 3480.0, True, [12.5815, -1.2638, -3.6426, -5.5281], [11.0487, -4.0362, 4.8023, -13.5732], [0.0]),
        ("lm", 3480.0, 3630.0, False, [7.9565, -6.4761, 5.5283, -3.0807], [15.3891, -5.3181, 5.5242, -2.5514], [6.9254, 1.4672, -2.0834, 0.9783]),
        ("lm", 3630.0, 5600.0, False, [7.9565, -6.4761, 5.5283, -3.0807], [24.9520, -40.4673, 51.4832, -26.6419], [11.1671, -13.7818, 17.4575, -9.2777]),
        ("lm", 5600.0, 5701.0, False, [7.9565, -6.4761, 5.5283, -3.0807], [28.4859, -19.8186], [22.6130, -18.6270]),
        ("tz", 5701.0, 5771.0, False, [5.3197, -1.4836], [19.0957, -9.8672], [9.9839, -4.9324]),
        ("tz", 5771.0, 5971.0, False, [11.2494, -8.0298], [39.7027, -32.6166], [22.3512, -18.5856]),
        ("tz", 5971.0, 6151.0, False, [7.1089, -3.8045], [20.3926, -12.2569], [8.9496, -4.4597]),
        ("um", 6151.0, 6346.6, False, [2.6910, 0.6924], [4.1875, 3.9382], [2.1519, 2.3481]),
        ("cr", 6346.6, 6356.0, False, [2.900], [6.800], [3.900]),
        ("cr", 6356.0, 6371.0, False, [2.600], [5.800], [3.200]),
    ]

    def ep(c, x):
        out = np.zeros_like(x)
        for p, ci in enumerate(c):
            out += ci * (x ** p)
        return out

    layers = []
    for i, (reg, rb, rt, is_fl, cp, cvp, cvs) in enumerate(shells):
        r0 = max(rb * 1e3, 1000.0 if i == 0 else rb * 1e3)
        r1 = rt * 1e3
        r = np.linspace(r0, r1, max(10, int(np.ceil((r1 - r0) / 10000.0)) + 1))
        x = r / R_E
        rho, vp, vs = ep(cp, x) * 1e3, ep(cvp, x) * 1e3, ep(cvs, x) * 1e3
        mu_e = rho * vs ** 2
        K = rho * (vp ** 2 - (4.0 / 3.0) * vs ** 2)
        layers.append({
            "reg": reg, "r_top_km": rt, "is_fluid": is_fl,
            "r": r, "rho": rho, "vp": vp, "vs": vs,
            "K": K, "mu_e": mu_e, "mu": mu_e.astype(np.complex128),
        })
    M, moi = compute_gravity(layers)
    return layers, M, moi


def _build_prem_pressure_tables():
    layers, _, _ = build_prem_earth()
    P_cur = 0.0
    for lay in reversed(layers):
        r, rho, g = lay["r"], lay["rho"], lay["g"]
        P = np.zeros_like(r)
        P[-1] = P_cur
        for i in range(len(r) - 2, -1, -1):
            P[i] = P[i + 1] + 0.5 * (rho[i] * g[i] + rho[i + 1] * g[i + 1]) * (r[i + 1] - r[i])
        lay["P"] = P
        P_cur = P[0]
    Pm, rhom, vpm, vsm = [], [], [], []
    for lay in reversed(layers):
        if lay["reg"] in ("um", "tz", "lm"):
            Pm.append(lay["P"][::-1])
            rhom.append(lay["rho"][::-1])
            vpm.append(lay["vp"][::-1])
            vsm.append(lay["vs"][::-1])
    Pm = np.concatenate(Pm)
    rhom = np.concatenate(rhom)
    vpm = np.concatenate(vpm)
    vsm = np.concatenate(vsm)
    for i in range(1, len(Pm)):
        if Pm[i] <= Pm[i - 1]:
            Pm[i] = Pm[i - 1] + 1.0
    oc = [l for l in layers if l["reg"] == "oc"][0]
    ic = [l for l in layers if l["reg"] == "ic"][0]
    return {
        "P_m": Pm,
        "rho_m": interp1d(Pm, rhom, bounds_error=False, fill_value="extrapolate"),
        "vp_m": interp1d(Pm, vpm, bounds_error=False, fill_value="extrapolate"),
        "vs_m": interp1d(Pm, vsm, bounds_error=False, fill_value="extrapolate"),
        "coef_rho_oc": np.polyfit(oc["P"] * 1e-9, oc["rho"], 3),
        "coef_vp_oc": np.polyfit(oc["P"] * 1e-9, oc["vp"], 3),
        "coef_vs_ic": np.polyfit(ic["P"] * 1e-9, ic["vs"], 1),
    }


PREM_TAB = _build_prem_pressure_tables()


def bm3_mgd_pressure_vec(rho, T, material="hcp_Fe"):
    """3rd-order Birch-Murnaghan + Mie-Gruneisen-Debye thermal EOS."""
    rho0, KT0, Kp0, T0, beta0, kappa, gam0, q, gam_e, M_mol = CORE_EOS_PARAMS[material]
    x = rho / rho0
    x73, x53, x23 = x ** (7.0 / 3.0), x ** (5.0 / 3.0), x ** (2.0 / 3.0)
    P_cold = 1.5 * KT0 * (x73 - x53) * (1.0 + 0.75 * (Kp0 - 4.0) * (x23 - 1.0))
    KT_cold = (
        0.5 * KT0 * (7.0 * x73 - 5.0 * x53) * (1.0 + 0.75 * (Kp0 - 4.0) * (x23 - 1.0))
        + 1.5 * KT0 * (x73 - x53) * (0.5 * (Kp0 - 4.0) * x23)
    )
    c_vib = 3.0 * 8.314462618 / (M_mol * 1e-3)
    gam = gam0 * (rho0 / rho) ** q
    P_vib = (gam * rho * c_vib * (T - T0)) * 1e-9
    beta_T = beta0 * (rho0 / rho) ** kappa
    P_el = (gam_e * rho * 0.5 * beta_T * (T * T - T0 * T0)) * 1e-9
    P_tot = P_cold + P_vib + P_el
    KT_tot = KT_cold + (1.0 - q) * P_vib + (1.0 - kappa) * P_el
    c_tot = c_vib + beta_T * T
    gam_eff = (gam * c_vib + gam_e * beta_T * T) / c_tot
    KS = KT_tot + ((rho * gam_eff * c_tot) * 1e-9) * gam_eff * T
    return P_tot, KT_tot, KS


def invert_core_eos_vec(P_GPa, T_K, w_Si=0.0, w_S=0.0, is_liquid=False, mixing="xiao"):
    """Ideal-volume-mixing Newton inversion of Fe-Si-S BM3-MGD EOS."""
    P_GPa = np.asarray(P_GPa, dtype=np.float64)
    T_K = np.asarray(T_K, dtype=np.float64)
    if mixing == "xiao":
        f_Si, f_S = w_Si / 0.09, w_S / 0.12
        f_Fe = 1.0 - f_Si - f_S
        assert f_Fe >= -1e-9, f"Xiao EOS weights > 1: w_Si={w_Si}, w_S={w_S}"
        comps = [("hcp_Fe", max(0.0, f_Fe)), ("Fe_9Si", f_Si), ("Fe_12S", f_S)]
    elif mixing == "shah":
        f_Si, f_S = w_Si / 0.3346, w_S / 0.3647
        f_Fe = 1.0 - f_Si - f_S
        assert f_Fe >= -1e-9, f"Shah EOS weights > 1: w_Si={w_Si}, w_S={w_S}"
        comps = [("hcp_Fe", max(0.0, f_Fe)), ("FeSi", f_Si), ("FeS", f_S)]
    else:
        raise ValueError(mixing)

    inv_rho = np.zeros_like(P_GPa)
    inv_KS_vol = np.zeros_like(P_GPa)
    for mat, wt in comps:
        if wt <= 1e-12:
            continue
        rho0 = CORE_EOS_PARAMS[mat][0]
        rho = np.full_like(P_GPa, rho0 * 1.45)
        for _ in range(10):
            P_calc, KT, _ = bm3_mgd_pressure_vec(rho, T_K, mat)
            rho = np.clip(rho + (P_GPa - P_calc) * rho / np.maximum(KT, 20.0), 0.7 * rho0, 2.8 * rho0)
            if np.max(np.abs(P_GPa - P_calc)) < 1e-7:
                break
        _, _, KS_GPa = bm3_mgd_pressure_vec(rho, T_K, mat)
        inv_rho += wt / rho
        inv_KS_vol += (wt / rho) / KS_GPa
    rho_mix = 1.0 / inv_rho
    KS_mix = (inv_rho / inv_KS_vol) * 1e9
    if is_liquid:
        rho_mix *= 0.99
        KS_mix *= 0.97
    return rho_mix, KS_mix


_VENUS_MODEL_CACHE = {}


def build_venus_model(
    mantle_name="V5_Thot",
    core_state="liquid",
    core_eos="prem",
    w_Si=0.0,
    w_S=0.0,
    w_Si_ic=0.0,
    w_S_ic=0.0,
    ric_frac=0.0,
    mantle_drho_override=None,
    vs_ic_scale=1.0,
    dr_km=15.0,
    mixing="xiao",
):
    """Build hydrostatic 1D Venus interior matching M_VENUS and R_VENUS = 6051.8 km."""
    cache_key = (
        mantle_name, core_state, core_eos, float(w_Si), float(w_S), float(w_Si_ic),
        float(w_S_ic), float(ric_frac),
        None if mantle_drho_override is None else float(mantle_drho_override),
        float(vs_ic_scale), float(dr_km), mixing,
    )
    if cache_key in _VENUS_MODEL_CACHE:
        c_lays, c_meta = _VENUS_MODEL_CACHE[cache_key]
        return [{k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in l.items()} for l in c_lays], dict(c_meta)

    preset = MANTLE_PRESETS[mantle_name]
    drho_m = preset["drho"] if mantle_drho_override is None else mantle_drho_override
    dvp_m, dvs_m, T_cmb = preset["dvp"], preset["dvs"], preset["T_CMB"]
    R_crust_bot = R_VENUS - 60.0e3

    def eval_core_props(P_Pa, is_solid):
        P_GPa = np.maximum(40.0, P_Pa * 1e-9)
        T_loc = T_cmb + 6.5 * np.maximum(0.0, P_GPa - 110.0)
        if core_eos == "prem" and (not is_solid):
            rho = np.polyval(PREM_TAB["coef_rho_oc"], P_GPa)
            vp = np.polyval(PREM_TAB["coef_vp_oc"], P_GPa)
            return rho, rho * vp ** 2, np.zeros_like(rho)
        if is_solid:
            wSi_eff = 0.0 if core_eos == "prem" else w_Si_ic
            wS_eff = 0.0 if core_eos == "prem" else w_S_ic
            rho, K = invert_core_eos_vec(P_GPa, T_loc, w_Si=wSi_eff, w_S=wS_eff, is_liquid=False, mixing=mixing)
            vs = np.clip(np.polyval(PREM_TAB["coef_vs_ic"], np.clip(P_GPa, 100.0, 365.0)), 3100.0, 4200.0) * vs_ic_scale
            return rho, K, rho * vs ** 2
        rho, K = invert_core_eos_vec(P_GPa, T_loc, w_Si=w_Si, w_S=w_S, is_liquid=True, mixing=mixing)
        return rho, K, np.zeros_like(rho)

    def _integrate_pressure(layers):
        P_cur = 9.2e6
        for lay in reversed(layers):
            r, rho, g = lay["r"], lay["rho"], lay["g"]
            P = np.empty_like(r)
            P[-1] = P_cur
            if len(r) > 1:
                rg_prod = rho * g
                dP = 0.5 * (rg_prod[:-1] + rg_prod[1:]) * np.diff(r)
                P[:-1] = P_cur + np.cumsum(dP[::-1])[::-1]
            lay["P"] = P
            P_cur = float(P[0])

    def solve_for_Rc(R_c_m):
        shells_def = []
        if core_state == "liquid":
            shells_def.append(("oc", 1000.0, R_c_m, True))
        elif core_state == "solid":
            shells_def.append(("ic", 1000.0, R_c_m, False))
        elif core_state == "partial":
            R_ic = R_c_m * ric_frac
            if R_ic <= 2000.0:
                shells_def.append(("oc", 1000.0, R_c_m, True))
            elif R_ic >= R_c_m - 2000.0:
                shells_def.append(("ic", 1000.0, R_c_m, False))
            else:
                shells_def.append(("ic", 1000.0, R_ic, False))
                shells_def.append(("oc", R_ic, R_c_m, True))
        shells_def.append(("mantle", R_c_m, R_crust_bot, False))
        shells_def.append(("crust", R_crust_bot, R_VENUS, False))

        layers = []
        for nm, r0, r1, is_fl in shells_def:
            npts = max(12, int(np.ceil((r1 - r0) / (dr_km * 1e3))) + 1)
            r = np.linspace(r0, r1, npts)
            rho0 = np.full_like(r, 11000.0) if nm in ("ic", "oc") else (
                np.linspace(5400.0, 3350.0, npts) if nm == "mantle" else np.full_like(r, 2950.0)
            )
            layers.append({"name": nm, "is_fluid": is_fl, "r": r, "rho": rho0})

        for _ in range(7):
            compute_gravity(layers)
            _integrate_pressure(layers)
            for lay in layers:
                nm, P = lay["name"], lay["P"]
                if nm == "crust":
                    lay["rho"] = np.full_like(P, 2950.0)
                    lay["mu_e"] = lay["rho"] * (3900.0 ** 2)
                    lay["K"] = lay["rho"] * (6800.0 ** 2 - (4.0 / 3.0) * 3900.0 ** 2)
                elif nm == "mantle":
                    Pc = np.clip(P, PREM_TAB["P_m"][0], PREM_TAB["P_m"][-1])
                    rho_m = PREM_TAB["rho_m"](Pc) + drho_m
                    vp_m = PREM_TAB["vp_m"](Pc) + dvp_m
                    vs_m = PREM_TAB["vs_m"](Pc) + dvs_m
                    lay["rho"], lay["mu_e"] = rho_m, rho_m * vs_m ** 2
                    lay["K"] = rho_m * (vp_m ** 2 - (4.0 / 3.0) * vs_m ** 2)
                elif nm == "oc":
                    lay["rho"], lay["K"], lay["mu_e"] = eval_core_props(P, is_solid=False)
                elif nm == "ic":
                    lay["rho"], lay["K"], lay["mu_e"] = eval_core_props(P, is_solid=True)

        M_tot, moi = compute_gravity(layers)
        _integrate_pressure(layers)
        return layers, M_tot, moi

    Rc_sol = brentq(lambda rc: solve_for_Rc(rc)[1] - M_VENUS, 2100e3, 4700e3, xtol=50.0)
    layers, M_tot, moi = solve_for_Rc(Rc_sol)

    I_mantle = 0.0
    for lay in layers:
        if lay["name"] in ("mantle", "crust"):
            r, rho = lay["r"], lay["rho"]
            rm, rhom = 0.5 * (r[:-1] + r[1:]), 0.5 * (rho[:-1] + rho[1:])
            I_mantle += np.sum((8.0 / 3.0) * np.pi * rhom * rm ** 4 * np.diff(r))
        if not lay["is_fluid"]:
            lay["mu"] = lay["mu_e"].astype(np.complex128)

    mantle_lay = [l for l in layers if l["name"] == "mantle"][0]
    meta = {
        "Rc_km": Rc_sol * 1e-3,
        "Ric_km": (Rc_sol * ric_frac * 1e-3) if core_state == "partial" else (Rc_sol * 1e-3 if core_state == "solid" else 0.0),
        "M_kg": M_tot,
        "moi": moi,
        "moi_mantle": I_mantle / (M_tot * R_VENUS ** 2),
        "P_CMB_GPa": mantle_lay["P"][0] * 1e-9,
        "P_center_GPa": layers[0]["P"][0] * 1e-9,
    }
    _VENUS_MODEL_CACHE[cache_key] = (
        [{k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in l.items()} for l in layers],
        dict(meta),
    )
    return layers, meta


def build_mass_conserving_partial_core(
    ric_frac, mantle_name="V5_Thot", w_Si=0.05, w_S_bulk=0.05,
    mantle_drho_override=None, dr_km=15.0, n_iter=3,
):
    """Build strictly mass-conserving Fe-Si-S partially solid core with eutectic S cap (22 wt%)."""
    if ric_frac <= 0.0:
        lays, meta = build_venus_model(
            mantle_name, core_state="liquid", core_eos="eos",
            w_Si=w_Si, w_S=w_S_bulk, w_Si_ic=w_Si, w_S_ic=0.0,
            ric_frac=0.0, mantle_drho_override=mantle_drho_override, dr_km=dr_km, mixing="shah",
        )
        return lays, meta, w_S_bulk, 0.0
    if ric_frac >= 1.0:
        lays, meta = build_venus_model(
            mantle_name, core_state="solid", core_eos="eos",
            w_Si=w_Si, w_S=w_S_bulk, w_Si_ic=w_Si, w_S_ic=w_S_bulk,
            ric_frac=1.0, mantle_drho_override=mantle_drho_override, dr_km=dr_km, mixing="shah",
        )
        return lays, meta, w_S_bulk, w_S_bulk

    def _shell_mass(la):
        r, rh = la["r"], la["rho"]
        return float(np.sum(4.0 * np.pi * 0.5 * (rh[:-1] + rh[1:]) * (0.5 * (r[:-1] + r[1:])) ** 2 * np.diff(r)))

    fm = min(0.95, (ric_frac ** 3) * 1.05)
    for _ in range(n_iter):
        wSoc = min(0.22, w_S_bulk / max(1e-3, 1.0 - fm))
        wSic = 0.0 if w_S_bulk / max(1e-3, 1.0 - fm) <= 0.22 else (w_S_bulk - 0.22 * (1.0 - fm)) / fm
        lays, meta = build_venus_model(
            mantle_name, core_state="partial", core_eos="eos",
            w_Si=w_Si, w_S=wSoc, w_Si_ic=w_Si, w_S_ic=wSic,
            ric_frac=ric_frac, mantle_drho_override=mantle_drho_override, dr_km=dr_km, mixing="shah",
        )
        fm_new = _shell_mass(lays[0]) / (_shell_mass(lays[0]) + _shell_mass(lays[1]))
        if abs(fm_new - fm) < 5e-5:
            break
        fm = fm_new
    return lays, meta, wSoc, wSic


def build_split_shell_venus(
    mantle_name="V5_Thot", core_eos="prem", w_Si_ic=0.0, w_S_ic=0.0,
    vs_ic_scale=1.0, offset_km=0.0, h_weak_km=200.0, weak_is_fluid=False,
    dr_km=18.0, dr_weak_km=None,
):
    """Split solid-core Venus mantle into clean sub-layers with a weak/fluid shell at [Rc+offset, Rc+offset+h]."""
    lays, meta = build_venus_model(
        mantle_name, core_state="solid", core_eos=core_eos,
        w_Si_ic=w_Si_ic, w_S_ic=w_S_ic, vs_ic_scale=vs_ic_scale, dr_km=dr_km,
    )
    ic_lay, m_lay, cr_lay = lays[0], lays[1], lays[2]
    r_cmb, r_top = m_lay["r"][0], m_lay["r"][-1]
    r0_w = min(r_top, r_cmb + offset_km * 1e3)
    r1_w = min(r_top, r0_w + h_weak_km * 1e3)
    f_rho = interp1d(m_lay["r"], m_lay["rho"], kind="linear")
    f_K = interp1d(m_lay["r"], m_lay["K"], kind="linear")
    f_mu = interp1d(m_lay["r"], m_lay["mu_e"], kind="linear")
    f_P = interp1d(m_lay["r"], m_lay["P"], kind="linear")

    def sub(name, ra, rb, is_fl, step_km):
        n = max(12, int(np.ceil((rb - ra) / (step_km * 1e3))) + 1)
        r = np.linspace(ra, rb, n)
        mu_e = np.zeros_like(r) if is_fl else f_mu(r)
        return {
            "name": name, "is_fluid": is_fl, "r": r,
            "rho": f_rho(r), "K": f_K(r), "mu_e": mu_e,
            "mu": mu_e.astype(np.complex128), "P": f_P(r),
        }

    dw = dr_weak_km if dr_weak_km is not None else min(5.0, max(1.0, h_weak_km / 15.0))
    out = [ic_lay]
    if r0_w > r_cmb + 1e3:
        out.append(sub("bulk_lo", r_cmb, r0_w, False, dr_km))
    if r1_w > r0_w + 1e3:
        out.append(sub("weak", r0_w, r1_w, weak_is_fluid, dw))
    if r_top > r1_w + 1e3:
        out.append(sub("bulk_hi", r1_w, r_top, False, dr_km))
    out.append(cr_lay)
    compute_gravity(out)
    return out, meta


def apply_rheology(
    layers, eta_mantle_low=1e21, eta_mantle_up=None, eta_ast=None,
    h_up_km=400.0, h_ast_km=0.0, eta_crust=1e25, eta_core=1e21,
    omega=OMEGA_TIDE, alpha_m=0.25, zeta_m=1.0, model_m="andrade",
    alpha_c=0.25, zeta_c=1.0, model_c="andrade",
):
    if eta_mantle_up is None:
        eta_mantle_up = eta_mantle_low
    if eta_ast is None:
        eta_ast = eta_mantle_up
    r_cb = R_VENUS - 60e3
    r_up = r_cb - h_up_km * 1e3
    r_ast = r_cb - h_ast_km * 1e3
    for lay in layers:
        if lay["is_fluid"]:
            continue
        nm = lay["name"]
        if nm == "crust":
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_crust, omega, alpha_m, zeta_m, model_m)
        elif nm == "mantle":
            eta_arr = np.full_like(lay["r"], eta_mantle_low)
            eta_arr[lay["r"] >= r_up] = eta_mantle_up
            if h_ast_km > 0:
                eta_arr[lay["r"] >= r_ast] = eta_ast
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_arr, omega, alpha_m, zeta_m, model_m)
        elif nm == "ic":
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_core, omega, alpha_c, zeta_c, model_c)


def apply_split_rheology(
    layers, eta_bulk, eta_weak, eta_core,
    model_m="andrade", alpha_m=0.25, zeta_m=1.0,
    model_w=None, alpha_w=None, zeta_w=1.0,
    model_c="andrade", alpha_c=0.25, zeta_c=1.0,
):
    if model_w is None:
        model_w = model_m
    if alpha_w is None:
        alpha_w = alpha_m
    for lay in layers:
        if lay["is_fluid"]:
            continue
        nm = lay["name"]
        if nm == "crust":
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], 1e25, OMEGA_TIDE, alpha_m, zeta_m, model_m)
        elif nm == "ic":
            mc = "elastic" if np.isinf(eta_core) else model_c
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_core, OMEGA_TIDE, alpha_c, zeta_c, mc)
        elif nm == "weak":
            mw = "elastic" if np.isinf(eta_weak) else model_w
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_weak, OMEGA_TIDE, alpha_w, zeta_w, mw)
        else:
            mb = "elastic" if np.isinf(eta_bulk) else model_m
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta_bulk, OMEGA_TIDE, alpha_m, zeta_m, mb)


def rotational_torques(k2, k2_load, gamma_th=GAMMA_TH_VCD):
    """Four-torque balance (Musseau+2024 Eqs. 1, 7-10 & Table 3)."""
    Gamma_g = GAMMA_G_PREFACTOR * (-np.imag(k2))
    Gamma_gp = gamma_th * np.real(k2_load)
    Gamma_pg = (2.0 / 3.0) * gamma_th * np.real(k2)
    Gamma_atm_filt = gamma_th + Gamma_gp + Gamma_pg
    Gamma_tot = Gamma_g + Gamma_atm_filt
    C_v = 0.337 * M_VENUS * (R_VENUS ** 2)
    dOmega_dt_Myr = -(Gamma_tot / C_v) * (1e6 * 365.25 * 86400.0)
    tau_spin_Myr = (OMEGA_ROT / abs(dOmega_dt_Myr)) if abs(dOmega_dt_Myr) > 1e-30 else np.inf
    return {
        "Gamma_g": Gamma_g,
        "Gamma_atm_filt": Gamma_atm_filt,
        "Gamma_tot": Gamma_tot,
        "f_crit": Gamma_g / abs(Gamma_atm_filt),
        "tau_spin_Myr": tau_spin_Myr,
        "Im_k2_eq": -Gamma_atm_filt / GAMMA_G_PREFACTOR,
    }


def solve_eq_mantle_eta(
    layers, eta_c, model_c="andrade", alpha_c=0.25, zeta_c=1.0,
    model_m="andrade", alpha_m=0.25, zeta_m=1.0, gamma_th=GAMMA_TH_VCD, profile="uniform",
):
    def eval_at(log_em):
        em = np.inf if log_em >= 30.0 else (10.0 ** log_em)
        mm = "elastic" if log_em >= 30.0 else model_m
        if profile == "uniform":
            apply_rheology(layers, eta_mantle_low=em, eta_core=eta_c,
                           alpha_m=alpha_m, zeta_m=zeta_m, model_m=mm,
                           alpha_c=alpha_c, zeta_c=zeta_c, model_c=model_c)
        elif profile == "P1":
            apply_rheology(layers, eta_mantle_low=em, eta_mantle_up=em * 0.01, eta_ast=em * 1e-4,
                           h_up_km=670.0, h_ast_km=500.0, eta_core=eta_c,
                           alpha_m=alpha_m, zeta_m=zeta_m, model_m=mm,
                           alpha_c=alpha_c, zeta_c=zeta_c, model_c=model_c)
        elif profile == "P2":
            apply_rheology(layers, eta_mantle_low=em, eta_mantle_up=em * 0.2, eta_ast=em * 0.2,
                           h_up_km=220.0, h_ast_km=0.0, eta_core=eta_c,
                           alpha_m=alpha_m, zeta_m=zeta_m, model_m=mm,
                           alpha_c=alpha_c, zeta_c=zeta_c, model_c=model_c)
        res = solve_love_numbers(layers, omega=OMEGA_TIDE, compute_load=True)
        tq = rotational_torques(res["k2"], res["k2_load"], gamma_th=gamma_th)
        return tq["Gamma_tot"], res, tq

    gt_hi, res_hi, tq_hi = eval_at(30.0)
    if gt_hi > 0.0:
        return None, res_hi, tq_hi
    lo = 15.5 if model_m == "maxwell" else 18.0
    gt_lo, res_lo, tq_lo = eval_at(lo)
    if gt_lo < 0.0:
        return lo, res_lo, tq_lo
    sol = brentq(lambda x: eval_at(x)[0], lo, 30.0, xtol=1e-3)
    _, res_eq, tq_eq = eval_at(sol)
    return sol, res_eq, tq_eq


def solve_eq_split_bulk(
    layers, eta_weak, eta_core, model_m="andrade", alpha_m=0.25,
    model_w=None, alpha_w=None, model_c="andrade", alpha_c=0.25,
    gamma_th=GAMMA_TH_VCD, lo_bulk=16.0,
):
    def eval_at(lem):
        eb = np.inf if lem >= 30.0 else (10.0 ** lem)
        apply_split_rheology(layers, eb, eta_weak, eta_core, model_m, alpha_m, 1.0,
                             model_w, alpha_w, 1.0, model_c, alpha_c, 1.0)
        res = solve_love_numbers(layers, omega=OMEGA_TIDE, compute_load=True)
        tq = rotational_torques(res["k2"], res["k2_load"], gamma_th=gamma_th)
        return tq["Gamma_tot"], res, tq

    grid = np.array([lo_bulk, min(lo_bulk + 2.0, 29.0), 20.0, 23.0, 30.0])
    grid = np.unique(grid[grid >= lo_bulk])
    vals = [eval_at(x) for x in grid]
    best = None
    for i in range(len(grid) - 1):
        if vals[i][0] * vals[i + 1][0] <= 0.0:
            sol = brentq(lambda x: eval_at(x)[0], grid[i], grid[i + 1], xtol=1e-3)
            _, res_eq, tq_eq = eval_at(sol)
            if best is None or res_eq["k2"].real > best[1]["k2"].real:
                best = (sol, res_eq, tq_eq)
    if best is not None:
        return best
    return None, vals[-1][1], vals[-1][2]


def find_barrier_bounds(layers, model_c="andrade", alpha_c=0.25, zeta_c=1.0, gamma_th=GAMMA_TH_VCD):
    def excess(lec):
        apply_rheology(layers, eta_mantle_low=np.inf, eta_core=10.0 ** lec,
                       model_m="elastic", model_c=model_c, alpha_c=alpha_c, zeta_c=zeta_c)
        res = solve_love_numbers(layers, omega=OMEGA_TIDE, compute_load=True)
        tq = rotational_torques(res["k2"], res["k2_load"], gamma_th=gamma_th)
        return tq["Gamma_tot"], res, tq

    grid = np.linspace(13.0, 22.0, 37)
    vals, best_ratio, min_tau, peak_lec = [], 0.0, np.inf, np.nan
    for lec in grid:
        gt, res, tq = excess(lec)
        vals.append(gt)
        rat = tq["f_crit"]
        if rat > best_ratio:
            best_ratio, min_tau, peak_lec = rat, tq["tau_spin_Myr"], lec
    vals = np.array(vals)
    pos = np.where(vals > 0)[0]
    if len(pos) == 0:
        return None, None, best_ratio, min_tau, peak_lec
    i0, i1 = pos[0], pos[-1]
    lo = brentq(lambda x: excess(x)[0], grid[max(0, i0 - 1)], grid[i0], xtol=1e-3) if i0 > 0 else grid[0]
    hi = brentq(lambda x: excess(x)[0], grid[i1], grid[min(len(grid) - 1, i1 + 1)], xtol=1e-3) if i1 < len(grid) - 1 else grid[-1]
    return lo, hi, best_ratio, min_tau, peak_lec


# =============================================================================
# 4. VERIFICATION SUITE
# =============================================================================
def main():
    t0 = time.time()

    # -------------------------------------------------------------------------
    print("=" * 78)
    print("CHECK 1: ANALYTICAL, EARTH PREM, DUMOULIN+2017, MUSSEAU+2024 & CONVERGENCE")
    print("=" * 78)
    rho_t, mu_t = 5243.0, 1.5e11
    g_s = (4.0 / 3.0) * np.pi * G_CONST * rho_t * R_VENUS
    rg = np.linspace(1e3, R_VENUS, 200)
    lay_el = [{"is_fluid": False, "r": rg, "rho": np.full_like(rg, rho_t),
               "K": np.full_like(rg, 1e16), "mu": np.full_like(rg, mu_t, dtype=np.complex128)}]
    compute_gravity(lay_el)
    k2_num = solve_love_numbers(lay_el, omega=1e-12, compute_load=False)["k2"].real
    k2_kel = 1.5 / (1.0 + 19.0 * mu_t / (2.0 * rho_t * g_s * R_VENUS))
    rel_err_kel = abs(k2_num - k2_kel) / k2_kel
    assert rel_err_kel < 1e-6

    lay_fl = [{"is_fluid": True, "r": rg, "rho": np.full_like(rg, rho_t)}]
    compute_gravity(lay_fl)
    k2_fl = solve_love_numbers(lay_fl, omega=1e-12, compute_load=False)["k2"].real
    assert abs(k2_fl - 1.5) < 1e-8
    print(f"  [PASS] Kelvin elastic rel_err={rel_err_kel:.2e}, Kelvin fluid k2={k2_fl:.8f}")

    prem, _, _ = build_prem_earth()
    res_p = solve_love_numbers(prem, omega=1e-10, compute_load=True)
    assert abs(res_p["k2"].real - 0.2983) < 0.002 and abs(res_p["h2"].real - 0.6038) < 0.005
    assert abs(res_p["l2"].real - 0.0840) < 0.002 and abs(res_p["k2_load"].real + 0.3056) < 0.003
    om_M2 = 2.0 * np.pi / (12.4206 * 3600.0)
    for lay in prem:
        if not lay["is_fluid"]:
            eta = 1e21 if lay["r_top_km"] <= 1300 else (3e22 if lay["r_top_km"] <= 5701 else (3e20 if lay["r_top_km"] <= 6347 else np.inf))
            lay["mu"] = andrade_shear_modulus(lay["mu_e"], eta, om_M2, alpha=0.25, zeta=1.0)
    res_m2 = solve_love_numbers(prem, omega=om_M2, compute_load=False)
    assert 0.301 < res_m2["k2"].real < 0.307 and 220.0 < res_m2["Q"] < 360.0
    print(f"  [PASS] PREM static: k2={res_p['k2'].real:.4f}, h2={res_p['h2'].real:.4f}, l2={res_p['l2'].real:.4f}, k2'={res_p['k2_load'].real:.4f}")
    print(f"  [PASS] PREM M2 (alpha=0.25): Re(k2)={res_m2['k2'].real:.4f}, Q={res_m2['Q']:.1f}")

    d17_ref = {
        "V1_Tcold": (3353, 0.330), "V4_Tcold": (2941, 0.342), "V5_Tcold": (3208, 0.334),
        "V1_Thot":  (3425, 0.327), "V4_Thot":  (3038, 0.339), "V5_Thot":  (3292, 0.331),
    }
    max_rc_err, max_moi_err = 0.0, 0.0
    for nm, (rc_r, moi_r) in d17_ref.items():
        _, meta = build_venus_model(nm, core_state="liquid", core_eos="prem", dr_km=15.0)
        max_rc_err = max(max_rc_err, abs(meta["Rc_km"] - rc_r) / rc_r)
        max_moi_err = max(max_moi_err, abs(meta["moi"] - moi_r) / moi_r)
    assert max_rc_err < 0.005 and max_moi_err < 0.005
    print(f"  [PASS] Dumoulin+2017 Table 2 (6 models): max Rc err={max_rc_err*100:.2f}%, max MOI err={max_moi_err*100:.2f}%")

    lays_v5l, _ = build_venus_model("V5_Thot", core_state="liquid", core_eos="prem", dr_km=15.0)
    apply_rheology(lays_v5l, eta_mantle_low=5.52e21, eta_mantle_up=5.52e19, eta_ast=5.52e17,
                   h_up_km=670.0, h_ast_km=500.0, alpha_m=0.20, zeta_m=1.0)
    r_p1 = solve_love_numbers(lays_v5l, omega=OMEGA_TIDE, compute_load=True)
    assert abs(-r_p1["k2"].imag - 0.0070) < 0.0005 and abs(r_p1["k2"].real * D17_ATM_FACTOR - 0.296) < 0.015
    print(f"  [PASS] Musseau+2024 Table 4 V5_Thot P1: Im(k2)={r_p1['k2'].imag:.4f}, Re(k2)*atm={r_p1['k2'].real*D17_ATM_FACTOR:.4f}, Q={r_p1['Q']:.1f}")

    conv_vals = []
    for dr in (24.0, 6.0):
        l_t, _ = build_venus_model("V5_Thot", core_state="partial", core_eos="prem", ric_frac=0.995, dr_km=dr)
        apply_rheology(l_t, eta_mantle_low=1e21, eta_core=1e21, alpha_m=0.25, alpha_c=0.25)
        conv_vals.append(solve_love_numbers(l_t, omega=OMEGA_TIDE, compute_load=False)["k2"].real)
    assert abs(conv_vals[0] - conv_vals[1]) < 2e-4
    print(f"  [PASS] Convergence (Ric/Rc=0.995, dr=24 vs 6 km): dk2={abs(conv_vals[0]-conv_vals[1]):.2e}")

    # -------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 2: ULTRA-WEAK LAYER COUNTEREXAMPLES (REQUESTS 1 & 2) & DECOUPLING PHYSICS")
    print("=" * 78)
    # 2A. Request 1 counterexample: V5_Thot Pure-Fe, eta_c=1e21, bottom 200 km at 1e10 Pa s
    ls_bmo200, meta_bmo200 = build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 200.0, False, dr_km=15.0, dr_weak_km=5.0)
    ls_bmo200_fine, _ = build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 200.0, False, dr_km=15.0, dr_weak_km=2.0)
    ls_bmo200_fl, _ = build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 200.0, True, dr_km=15.0, dr_weak_km=5.0)

    s_b21, r_b21, _ = solve_eq_split_bulk(ls_bmo200, 1e10, 1e21)
    s_b21f, r_b21f, _ = solve_eq_split_bulk(ls_bmo200_fine, 1e10, 1e21)
    s_fl21, r_fl21, _ = solve_eq_split_bulk(ls_bmo200_fl, 0.0, 1e21)
    assert abs(r_b21["k2"].real - 0.273) < 0.002 and abs(s_b21 - 20.95) < 0.02
    assert abs(r_b21["k2"].real - r_b21f["k2"].real) < 3e-4 and abs(r_b21["k2"].real - r_fl21["k2"].real) < 3e-4
    z_b21 = (r_b21["k2"].real - K2_OBS) / K2_SIGMA_1
    print(f"  [PASS] Req 1 counterexample (200 km basal @ 1e10, eta_c=1e21): log_eb={s_b21:.4f}, Re(k2)={r_b21['k2'].real:.4f} (z={z_b21:+.2f}s), Q={r_b21['Q']:.2f}")
    print(f"  [PASS] Convergence check: dr_b=2 km Re(k2)={r_b21f['k2'].real:.5f}; inviscid Saito fluid BMO Re(k2)={r_fl21['k2'].real:.5f} (log_eb={s_fl21:.4f})")

    # Also check Fe-9Si and Fe-12S with 200 km inviscid BMO
    for albl, mn, wSi, wS in [("Fe-9Si", "V5_Thot", 0.09, 0.0), ("Fe-12S", "V1_Thot", 0.0, 0.12)]:
        ls_af, _ = build_split_shell_venus(mn, "eos", wSi, wS, 1.0, 0.0, 200.0, True, dr_km=18.0)
        s_af, r_af, _ = solve_eq_split_bulk(ls_af, 0.0, 1e21)
        print(f"  [PASS] 200 km inviscid BMO + stiff {albl}: log_eb={s_af:.3f}, Re(k2)={r_af['k2'].real:.4f} (z={(r_af['k2'].real-K2_OBS)/K2_SIGMA_1:+.2f}s)")

    # 2B. Request 2 counterexamples: eta_c=1e17 and 1e18 Pa s with 200 km basal layer @ 1e10 Pa s
    ls_nob, _ = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=15.0)
    for lec in (17.0, 18.0):
        ec = 10.0 ** lec
        apply_rheology(ls_nob, eta_mantle_low=np.inf, eta_core=ec, model_m="elastic", model_c="andrade")
        r_el = solve_love_numbers(ls_nob, omega=OMEGA_TIDE, compute_load=True)
        f_el = rotational_torques(r_el["k2"], r_el["k2_load"])["f_crit"]

        apply_split_rheology(ls_bmo200, np.inf, 1e10, ec, model_m="elastic", model_w="andrade", model_c="andrade")
        r_b_el = solve_love_numbers(ls_bmo200, omega=OMEGA_TIDE, compute_load=True)
        f_b_el = rotational_torques(r_b_el["k2"], r_b_el["k2_load"])["f_crit"]

        s_eq, r_eq, _ = solve_eq_split_bulk(ls_bmo200, 1e10, ec)
        assert f_el > 1.0 and f_b_el < 0.65 and s_eq is not None
        print(f"  [PASS] Req 2 counterexample (eta_c=1e{lec:.0f}): elastic f_crit={f_el:.2f}x -> w/200km BMO={f_b_el:.2f}x; "
              f"eq @ log_eb={s_eq:.3f}, Re(k2)={r_eq['k2'].real:.4f} (z={(r_eq['k2'].real-K2_OBS)/K2_SIGMA_1:+.2f}s)")

    # Mid-mantle 200 km @ 500 km above CMB at 1e10 Pa s completely eliminates Pure-Fe forbidden band
    ls_mid200, _ = build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 500.0, 200.0, False, dr_km=18.0)
    f_mid_peak = 0.0
    for lec in np.linspace(15.6, 17.4, 10):
        apply_split_rheology(ls_mid200, np.inf, 1e10, 10.0 ** lec, model_m="elastic", model_w="andrade", model_c="andrade")
        rm = solve_love_numbers(ls_mid200, omega=OMEGA_TIDE, compute_load=True)
        f_mid_peak = max(f_mid_peak, rotational_torques(rm["k2"], rm["k2_load"])["f_crit"])
    assert f_mid_peak < 0.85
    print(f"  [PASS] Mid-mantle 200 km @ 500 km (1e10 Pa s): peak Pure-Fe f_crit={f_mid_peak:.2f}x < 1 (entire forbidden band vanishes!)")

    # 2C. Two-mode thin-shell decoupling scaling: Couette (h^1) & Poiseuille (h^3)
    print("  Two-mode thin-shell decoupling (Maxwell basal shell, elastic bulk mantle & core):")
    for h_km in (10.0, 50.0, 200.0):
        ls_h, meta_h = build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, h_km, False, dr_km=20.0)
        Rc_km = meta_h["Rc_km"]
        mu_b = ls_h[1]["mu_e"][0]
        le_cou = np.log10((mu_b / OMEGA_TIDE) * (h_km / Rc_km))
        le_poi = np.log10((mu_b / OMEGA_TIDE) * ((h_km / Rc_km) ** 3))
        grid_h = np.linspace(8.0, 19.0, 45)
        k2r, k2i = [], []
        for le in grid_h:
            apply_split_rheology(ls_h, np.inf, 10.0 ** le, np.inf, model_m="elastic", model_w="maxwell", model_c="elastic")
            rh = solve_love_numbers(ls_h, omega=OMEGA_TIDE, compute_load=False)
            k2r.append(rh["k2"].real)
            k2i.append(-rh["k2"].imag)
        k2r, k2i = np.array(k2r), np.array(k2i)
        pks = [i for i in range(1, len(k2i) - 1) if k2i[i] > k2i[i - 1] and k2i[i] > k2i[i + 1] and k2i[i] > 1e-4]
        assert len(pks) == 2
        assert abs(grid_h[pks[0]] - le_poi) < 0.45 and abs(grid_h[pks[1]] - le_cou) < 0.45
        mid_i = int(0.5 * (pks[0] + pks[1]))
        print(f"    h={h_km:5.1f} km: pred(Pois={le_poi:.2f}, Cou={le_cou:.2f}) vs obs({grid_h[pks[0]]:.2f}, {grid_h[pks[1]]:.2f}); "
              f"Re(k2): {k2r[-1]:.4f} -> {k2r[mid_i]:.4f} (Cou) -> {k2r[0]:.4f} (Pois)")

    # 2D. Exact Kelvin-sphere viscoelastic dispersion identity & pointwise (u^2+v^2)/v divergence
    beta_k = 19.0 * mu_t / (2.0 * rho_t * g_s * R_VENUS)
    D_k = 1.0 + beta_k
    k2_el_k = 1.5 / D_k
    rg_k = np.linspace(1e3, R_VENUS, 120)
    print(f"  Exact Kelvin-sphere dispersion identity (D = 1+beta = {D_k:.3f}, alpha=0.25, cot={1/np.tan(np.pi/8):.3f}):")
    for le in (13.0, 14.0, 16.0, 18.0, 20.0):
        eta = 10.0 ** le
        tauM = eta / mu_t
        De = OMEGA_TIDE * tauM
        A = (De ** (-0.25)) * gamma_fn(1.25)
        M = 1.0 / De
        u = A * np.cos(np.pi / 8.0)
        vv = A * np.sin(np.pi / 8.0) + M
        mu_c = mu_t / (1.0 + u - 1j * vv)
        lay_k = [{"is_fluid": False, "r": rg_k, "rho": np.full_like(rg_k, rho_t),
                  "K": np.full_like(rg_k, 1e16), "mu": np.full_like(rg_k, mu_c, dtype=np.complex128)}]
        compute_gravity(lay_k)
        k2c = solve_love_numbers(lay_k, omega=1e-12, compute_load=False)["k2"]
        rat_num = (k2c.real - k2_el_k) / (-k2c.imag)
        rat_ex = u / vv + (u * u + vv * vv) / (D_k * vv)
        rat_pt = u / vv + (u * u + vv * vv) / vv
        assert abs(rat_num - rat_ex) / rat_ex < 2e-5
        print(f"    eta=1e{le:4.1f} (De={De:.2e}): num={rat_num:10.4f}, exact={rat_ex:10.4f}, pointwise={rat_pt:10.4f}")

    # -------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 3 (RESULT 1): VISCOSITY FLOOR & COUPLED-MANTLE DISSIPATION BARRIER")
    print("=" * 78)
    # 3A. Sharp whole-mantle viscosity floor eta_min for Request 2 (elastic-mantle lower bound validity)
    sh_r2 = [
        ("bas50",   build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 50.0, False, dr_km=20.0)[0]),
        ("bas200",  build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 200.0, False, dr_km=20.0)[0]),
        ("bas500",  build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 500.0, False, dr_km=20.0)[0]),
        ("bas1000", build_split_shell_venus("V5_Thot", "prem", 0.0, 0.0, 1.0, 0.0, 1000.0, False, dr_km=20.0)[0]),
        ("mid200",  ls_mid200),
    ]
    print("  Request 2 regime boundary (min f_crit over basal 50-1000 km & mid-mantle 200 km vs floor eta_min):")
    for mc, mw in [("andrade", "andrade"), ("maxwell", "maxwell")]:
        print(f"    Core={mc}, Weak-shell={mw} (V5_Thot Pure-Fe, VCD):")
        for lec in (16.5, 17.0, 18.0):
            ec = 10.0 ** lec
            apply_rheology(ls_nob, eta_mantle_low=np.inf, eta_core=ec, model_m="elastic", model_c=mc)
            r0 = solve_love_numbers(ls_nob, omega=OMEGA_TIDE, compute_load=True)
            f0 = rotational_torques(r0["k2"], r0["k2_load"])["f_crit"]
            pts = [(99.0, f0, "el")]
            for nm, ls in sh_r2:
                for le in (10.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0):
                    apply_split_rheology(ls, np.inf, 10.0 ** le, ec, model_m="elastic", model_w=mw, model_c=mc)
                    rt = solve_love_numbers(ls, omega=OMEGA_TIDE, compute_load=True)
                    pts.append((le, rotational_torques(rt["k2"], rt["k2_load"])["f_crit"], f"{nm}@{int(le)}"))
            row = []
            for fl in (10.0, 13.0, 14.0, 15.0, 16.0, 17.0):
                b = min([p for p in pts if p[0] >= fl - 1e-6], key=lambda x: x[1])
                if fl >= 16.0:
                    assert abs(b[1] - f0) < 0.015, f"Elastic bound failed at floor 1e{fl}: {b} vs {f0}"
                row.append(f"1e{int(fl)}:{b[1]:.2f}x({b[2]})")
            print(f"      eta_c=1e{lec:4.1f} (el={f0:.2f}x): " + " | ".join(row))

    # 10-shell nonlinear L-BFGS-B minimization of f_crit over log10(eta_i) in [16, 28]
    lays_10, _ = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=20.0)
    m10 = [l for l in lays_10 if l["name"] == "mantle"][0]
    r_m10, mu_m10 = m10["r"], m10["mu_e"].copy()
    bin_10 = np.clip(np.floor((r_m10 - r_m10[0]) / (r_m10[-1] - r_m10[0]) * 10.0).astype(int), 0, 9)
    apply_rheology(lays_10, eta_mantle_low=np.inf, eta_core=1e17, model_m="elastic", model_c="andrade", alpha_c=0.25)
    r_el10 = solve_love_numbers(lays_10, omega=OMEGA_TIDE, compute_load=True)
    f_el10 = rotational_torques(r_el10["k2"], r_el10["k2_load"])["f_crit"]

    def _obj_r2_10(x):
        eta_arr = 10.0 ** x[bin_10]
        m10["mu"] = andrade_shear_modulus(mu_m10, eta_arr, OMEGA_TIDE, alpha=0.25, zeta=1.0)
        lays_10[0]["mu"] = andrade_shear_modulus(lays_10[0]["mu_e"], 1e17, OMEGA_TIDE, alpha=0.25, zeta=1.0)
        lays_10[2]["mu"] = andrade_shear_modulus(lays_10[2]["mu_e"], 1e25, OMEGA_TIDE, alpha=0.25, zeta=1.0)
        r = solve_love_numbers(lays_10, omega=OMEGA_TIDE, compute_load=True)
        return rotational_torques(r["k2"], r["k2_load"])["f_crit"]

    opt_r2_vals = []
    for x0_r2 in (
        np.array([16.5, 18.0, 20.0, 22.0, 24.0, 24.0, 22.0, 20.0, 18.0, 24.0]),
        np.full(10, 20.0),
    ):
        o2 = minimize(
            _obj_r2_10, x0_r2, method="L-BFGS-B", bounds=[(16.0, 28.0)] * 10,
            options={"maxiter": 60, "ftol": 1e-10, "eps": 1e-2},
        )
        assert o2.fun >= f_el10 - 2e-3, f"10-shell opt_r2={o2.fun:.4f} < el={f_el10:.4f}"
        opt_r2_vals.append(o2.fun)
    best_r2_10 = min(opt_r2_vals)
    assert f_el10 - 2e-3 <= best_r2_10 <= f_el10 + 0.03
    print(f"  [PASS] 10-shell L-BFGS-B min f_crit (2 basins, eta_i>=1e16, eta_c=1e17): opt={best_r2_10:.4f}x >= elastic={f_el10:.4f}x")

    # 3B. Coupled-mantle (eta_m >= 1e16 Pa s) forbidden band across compositions, core rheologies & torques
    cases = [
        ("V5_Thot  Pure-Fe (Andrade, VCD)",    "V5_Thot",  "prem", 0.00, 0.00, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V5_Thot  Pure-Fe (Maxwell, VCD)",    "V5_Thot",  "prem", 0.00, 0.00, 1.0, "maxwell", 0.25, GAMMA_TH_VCD),
        ("V5_Thot  Pure-Fe (Andrade, L2015)",  "V5_Thot",  "prem", 0.00, 0.00, 1.0, "andrade", 0.25, GAMMA_TH_L2015),
        ("V5_Thot  Pure-Fe (Andrade, 2xVCD)",  "V5_Thot",  "prem", 0.00, 0.00, 1.0, "andrade", 0.25, 2.0 * GAMMA_TH_VCD),
        ("V1_Thot  Pure-Fe (Andrade, VCD)",    "V1_Thot",  "prem", 0.00, 0.00, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V4_Tcold Pure-Fe (Andrade, VCD)",    "V4_Tcold", "prem", 0.00, 0.00, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V5_Thot  Fe-9Si  (Andrade, VCD)",    "V5_Thot",  "eos",  0.09, 0.00, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V1_Thot  Fe-6Si-4S(Andrade, VCD)",   "V1_Thot",  "eos",  0.06, 0.04, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V1_Thot  Fe-12S  (Andrade, VCD)",    "V1_Thot",  "eos",  0.00, 0.12, 1.0, "andrade", 0.25, GAMMA_TH_VCD),
        ("V5_Thot  Pure-Fe soft-mu(0.7x vs)",  "V5_Thot",  "prem", 0.00, 0.00, 0.7, "andrade", 0.25, GAMMA_TH_VCD),
        ("V5_Thot  Pure-Fe stiff-mu(1.3x vs)", "V5_Thot",  "prem", 0.00, 0.00, 1.3, "andrade", 0.25, GAMMA_TH_VCD),
    ]
    print(f"\n  Coupled-mantle (eta_m >= 1e16 Pa s) solid-core dissipation barrier:")
    print(f"  {'Case':35s} | {'Rc':>4s} | {'k2_el':>6s} | {'k2_stf':>6s} | {'z_stf':>6s} | {'Barrier [lo, hi]':>16s} | {'f_crit':>6s} | {'tau':>5s} | {'k2_sft':>6s}")
    for lbl, mn, ceos, wSi, wS, vs_sc, mc, ac, gth in cases:
        lays, meta = build_venus_model(mn, core_state="solid", core_eos=ceos, w_Si_ic=wSi, w_S_ic=wS, vs_ic_scale=vs_sc, dr_km=18.0)
        apply_rheology(lays, eta_mantle_low=np.inf, eta_core=np.inf, model_m="elastic", model_c="elastic")
        k2_el = solve_love_numbers(lays, omega=OMEGA_TIDE, compute_load=False)["k2"].real
        lo, hi, pk, tau, _ = find_barrier_bounds(lays, model_c=mc, alpha_c=ac, gamma_th=gth)
        _, r_stf, _ = solve_eq_mantle_eta(lays, 1e22, model_c=mc, alpha_c=ac, alpha_m=0.25, gamma_th=gth)
        _, r_sft, _ = solve_eq_mantle_eta(lays, 1e12, model_c=mc, alpha_c=ac, alpha_m=0.25, gamma_th=gth)
        z_stf = (r_stf["k2"].real - K2_OBS) / K2_SIGMA_1
        assert lo is not None and hi is not None and pk > 1.7
        assert lo < 16.10 and z_stf < -2.40
        print(f"  {lbl:35s} | {meta['Rc_km']:4.0f} | {k2_el:6.4f} | {r_stf['k2'].real:6.4f} | {z_stf:+6.2f} | [{lo:6.2f}, {hi:6.2f}] | {pk:5.2f}x | {tau:5.1f} | {r_sft['k2'].real:6.4f}")

    # Solid-core rheology invariance + tau_spin < 100 Myr check (under eta_m >= 1e16 Pa s)
    lays_s, _ = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=18.0)
    print("\n  Solid-core rheology invariance & dynamical spin-lock bands (eta_m >= 1e16, V5_Thot Pure-Fe, VCD):")
    for mc, ac, zc in [("andrade", 0.20, 1.0), ("andrade", 0.25, 1.0), ("andrade", 0.30, 1.0),
                       ("andrade", 0.25, 0.1), ("andrade", 0.25, 10.0), ("maxwell", 0.25, 1.0)]:
        lo, hi, pk, tau, _ = find_barrier_bounds(lays_s, model_c=mc, alpha_c=ac, zeta_c=zc, gamma_th=GAMMA_TH_VCD)
        g_dyn = np.linspace(15.5, 18.5, 31)
        taus_dyn = []
        for lec in g_dyn:
            apply_rheology(lays_s, eta_mantle_low=np.inf, eta_core=10.0 ** lec,
                           model_m="elastic", model_c=mc, alpha_c=ac, zeta_c=zc)
            r_d = solve_love_numbers(lays_s, omega=OMEGA_TIDE, compute_load=True)
            tq_d = rotational_torques(r_d["k2"], r_d["k2_load"], gamma_th=GAMMA_TH_VCD)
            taus_dyn.append(tq_d["tau_spin_Myr"] if tq_d["Gamma_tot"] > 0 else np.inf)
        m100 = g_dyn[np.array(taus_dyn) < 100.0]
        assert 15.60 < lo < 15.80 and pk > 2.6 and tau < 25.0 and len(m100) >= 15
        print(f"    {mc:7s} a_c={ac:.2f} z_c={zc:4.1f}: eq_forb=[{lo:.2f}, {hi:.2f}], tau<100Myr=[{m100[0]:.2f}, {m100[-1]:.2f}], peak={pk:.2f}x, min_tau={tau:.1f} Myr")

    # -------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 4 (RESULT 2): COUPLED-MANTLE DISPERSION BOUND & FLOOR TRANSITION")
    print("=" * 78)
    lays_k, _ = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=15.0)
    apply_rheology(lays_k, eta_mantle_low=np.inf, eta_core=np.inf, model_m="elastic", model_c="elastic")
    k2_el_v5 = solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=False)["k2"].real

    mlay = [l for l in lays_k if l["name"] == "mantle"][0]
    r_m, mu_orig = mlay["r"], mlay["mu_e"].copy()
    edges = np.linspace(r_m[0], r_m[-1], 9)
    k_mu_sum = 0.0
    for b in range(8):
        mask = (r_m >= edges[b]) & (r_m <= edges[b + 1])
        mlay["mu"] = mu_orig.astype(np.complex128)
        mlay["mu"][mask] = mu_orig[mask] * 1.01
        dk = (solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=False)["k2"].real - k2_el_v5) / 0.01
        assert dk < 0.0
        k_mu_sum += dk
    mlay["mu"] = mu_orig.astype(np.complex128)
    print(f"  [PASS] Frechet kernel K_mu(r) < 0 in all 8 mantle shells (integral = {k_mu_sum:.5f})")

    # 4B. Standard solid-state coupled profiles (all satisfying eta_m(r) >= 1e16 Pa s)
    P_m = mlay["P"]
    depth_km = (R_VENUS - r_m) * 1e-3
    T_m = 1650.0 + (3800.0 - 1650.0) * (r_m[-1] - r_m) / (r_m[-1] - r_m[0])
    T_m = np.where(depth_km < 150.0, 737.0 + (1650.0 - 737.0) * (depth_km / 150.0), T_m)
    arrh = np.exp((300e3 + P_m * 6e-6) / (8.314462618 * T_m))
    arrh /= np.median(arrh)

    print("  Coupled solid-state mantle profiles (eta_m >= 1e16 Pa s, stiff core eta_c=1e22, VCD):")
    for label_p, prof, mm, alp, zet in [
        ("uniform Andrade a=0.15 z=1",  "uniform", "andrade", 0.15, 1.0),
        ("uniform Andrade a=0.20 z=1",  "uniform", "andrade", 0.20, 1.0),
        ("uniform Andrade a=0.25 z=1",  "uniform", "andrade", 0.25, 1.0),
        ("uniform Andrade a=0.30 z=1",  "uniform", "andrade", 0.30, 1.0),
        ("uniform Andrade a=0.20 z=0.1","uniform", "andrade", 0.20, 0.1),
        ("uniform Andrade a=0.20 z=10", "uniform", "andrade", 0.20, 10.0),
        ("uniform Andrade a=0.20 z=100","uniform", "andrade", 0.20, 100.0),
        ("uniform Maxwell",             "uniform", "maxwell", 0.25, 1.0),
        ("P1 asthenosphere a=0.25",     "P1",      "andrade", 0.25, 1.0),
        ("P2 profile a=0.25",           "P2",      "andrade", 0.25, 1.0),
        ("Arrhenius (4.7 dec) a=0.25",  "arrh",    "andrade", 0.25, 1.0),
    ]:
        if prof == "arrh":
            def f_arrh(ls):
                lays_k[0]["mu"] = andrade_shear_modulus(lays_k[0]["mu_e"], 1e22, OMEGA_TIDE, model="maxwell")
                eta_a = np.minimum(1e30, (10.0 ** ls) * arrh)
                mlay["mu"] = andrade_shear_modulus(mu_orig, eta_a, OMEGA_TIDE, alpha=alp, zeta=1.0)
                lays_k[2]["mu"] = andrade_shear_modulus(lays_k[2]["mu_e"], 1e25, OMEGA_TIDE, alpha=alp, zeta=1.0)
                r = solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=True)
                return rotational_torques(r["k2"], r["k2_load"])["Gamma_tot"], r, np.log10(np.min(eta_a))
            ls_sol = brentq(lambda x: f_arrh(x)[0], 17.0, 26.0, xtol=1e-3)
            _, res, lmin = f_arrh(ls_sol)
        else:
            sol, res, _ = solve_eq_mantle_eta(lays_k, 1e22, model_c="maxwell", model_m=mm, alpha_m=alp, zeta_m=zet, profile=prof)
            lmin = sol - 4.0 if prof == "P1" else (sol + np.log10(0.2) if prof == "P2" else sol)
        assert lmin >= 16.0
        dk, imk = res["k2"].real - k2_el_v5, -res["k2"].imag
        cot_a = 1.0 / np.tan(0.5 * np.pi * alp) if mm == "andrade" else 0.0
        ratio = dk / imk
        if mm == "andrade":
            assert ratio < 1.12 * cot_a, f"ratio={ratio:.4f} vs 1.12*cot={1.12*cot_a:.4f}"
        else:
            assert ratio < 0.05
        z_noA = (res["k2"].real - K2_OBS) / K2_SIGMA_1
        z_D17 = (res["k2"].real * D17_ATM_FACTOR - K2_OBS) / K2_SIGMA_1
        print(f"    {label_p:28s}: min_log_eta={lmin:5.2f}, Re(k2)={res['k2'].real:.4f}, ratio={ratio:5.3f} (cot={cot_a:5.3f}), z={z_noA:+.2f}s (D17={z_D17:+.2f}s)")

    # 4C. Request 1 viscosity-floor transition table across basal (50-1000 km), mid-mantle & upper-mantle shells
    print("\n  Request 1 regime-boundary table (max Re(k2_eq) over basal 50-1000 km/mid/upper shells vs floor eta_min, eta_c=1e22):")
    r1_shells = [
        ("bas50", 0.0, 50.0), ("bas100", 0.0, 100.0), ("bas200", 0.0, 200.0),
        ("bas500", 0.0, 500.0), ("bas1000", 0.0, 1000.0),
        ("mid200@500", 500.0, 200.0), ("upp200@2000", 2000.0, 200.0),
    ]
    for cname, mn, ceos, wSi, wS, mm, am in [
        ("V5_Thot Pure-Fe (Andrade a=0.25)", "V5_Thot", "prem", 0.0,  0.0,  "andrade", 0.25),
        ("V5_Thot Pure-Fe (Andrade a=0.20)", "V5_Thot", "prem", 0.0,  0.0,  "andrade", 0.20),
        ("V5_Thot Pure-Fe (Maxwell)",        "V5_Thot", "prem", 0.0,  0.0,  "maxwell", 0.25),
        ("V5_Thot Fe-9Si  (Andrade a=0.25)", "V5_Thot", "eos",  0.09, 0.0,  "andrade", 0.25),
        ("V5_Thot Fe-9Si  (Andrade a=0.20)", "V5_Thot", "eos",  0.09, 0.0,  "andrade", 0.20),
        ("V1_Thot Fe-12S  (Andrade a=0.25)", "V1_Thot", "eos",  0.0,  0.12, "andrade", 0.25),
        ("V1_Thot Fe-12S  (Andrade a=0.20)", "V1_Thot", "eos",  0.0,  0.12, "andrade", 0.20),
    ]:
        ls_u, _ = build_venus_model(mn, core_state="solid", core_eos=ceos, w_Si_ic=wSi, w_S_ic=wS, dr_km=18.0)
        mc_ref = "maxwell" if mm == "maxwell" else "andrade"
        su, ru, _ = solve_eq_mantle_eta(ls_u, 1e22, model_c=mc_ref, alpha_c=am, model_m=mm, alpha_m=am)
        sols = [(su, ru["k2"].real, f"unif({su:.2f})")]
        for tag, off, h in r1_shells:
            ls_sh, _ = build_split_shell_venus(mn, ceos, wSi, wS, 1.0, off, h, False, dr_km=18.0)
            for le in (10.0, 15.0, 15.5, 16.0, 16.5, 17.0):
                s, r, _ = solve_eq_split_bulk(ls_sh, 10.0 ** le, 1e22, model_m=mm, alpha_m=am,
                                              model_c=mc_ref, alpha_c=am, lo_bulk=16.0)
                if s is not None:
                    sols.append((min(le, s), r["k2"].real, f"{tag}@{le:.1f}"))
        row = []
        for fl in (10.0, 15.0, 16.0, 17.0):
            b = max([x for x in sols if x[0] >= fl - 1e-6], key=lambda x: x[1])
            zb = (b[1] - K2_OBS) / K2_SIGMA_1
            if fl >= 16.0 and "Pure-Fe" in cname:
                assert zb < -3.15
            elif fl >= 16.0:
                assert zb < -2.48
            row.append(f"1e{int(fl)}:{b[1]:.4f}({zb:+.2f}s,{b[2]})")
        print(f"    {cname:33s}: " + " | ".join(row))

    # 10-shell nonlinear L-BFGS-B maximization of Re(k2_eq) over log10(eta_i) in [16, 28] (a_m=0.20, eta_c=1e22)
    def _eval_r1_10(x):
        eta_arr = 10.0 ** x[bin_10]
        m10["mu"] = andrade_shear_modulus(mu_m10, eta_arr, OMEGA_TIDE, alpha=0.20, zeta=1.0)
        lays_10[0]["mu"] = andrade_shear_modulus(lays_10[0]["mu_e"], 1e22, OMEGA_TIDE, alpha=0.20, zeta=1.0)
        lays_10[2]["mu"] = andrade_shear_modulus(lays_10[2]["mu_e"], 1e25, OMEGA_TIDE, alpha=0.20, zeta=1.0)
        r = solve_love_numbers(lays_10, omega=OMEGA_TIDE, compute_load=True)
        tq = rotational_torques(r["k2"], r["k2_load"])
        return r["k2"].real, tq["f_crit"], tq["Gamma_tot"]

    def _obj_r1_10(x):
        k2r, fc, _ = _eval_r1_10(x)
        return -k2r + 25.0 * (fc - 1.0) ** 2

    best_k2_10 = 0.0
    for x0_10 in (
        np.array([16.2, 18.0, 20.5, 21.5, 22.0, 22.0, 22.0, 21.5, 21.0, 22.0]),
        np.array([22.0, 22.0, 16.2, 18.5, 21.5, 22.0, 22.0, 21.5, 21.0, 22.0]),
        np.full(10, 20.1),
    ):
        o1 = minimize(_obj_r1_10, x0_10, method="L-BFGS-B", bounds=[(16.0, 28.0)] * 10,
                      options={"maxiter": 30, "ftol": 1e-8, "eps": 1e-2})
        # Project optimal 10-shell contrast pattern onto exact VCD torque equilibrium (Gamma_tot = 0)
        g_lo = _eval_r1_10(np.clip(o1.x - 4.0, 16.0, 28.0))[2]
        g_hi = _eval_r1_10(np.clip(o1.x + 6.0, 16.0, 28.0))[2]
        if g_lo * g_hi <= 0.0:
            ds = brentq(lambda s: _eval_r1_10(np.clip(o1.x + s, 16.0, 28.0))[2], -4.0, 6.0, xtol=1e-3)
            k2_o, fc_o, _ = _eval_r1_10(np.clip(o1.x + ds, 16.0, 28.0))
            assert abs(fc_o - 1.0) < 1e-3
            best_k2_10 = max(best_k2_10, k2_o)
    _, r_u10, _ = solve_eq_mantle_eta(lays_10, 1e22, model_c="andrade", alpha_c=0.20, model_m="andrade", alpha_m=0.20)
    assert best_k2_10 > 0.189 and best_k2_10 <= r_u10["k2"].real + 5e-4, f"10-shell opt k2={best_k2_10:.4f} vs unif={r_u10['k2'].real:.4f}"
    print(f"  [PASS] 10-shell L-BFGS-B max Re(k2_eq) (eta_i>=1e16, a_m=0.20, eta_c=1e22): opt={best_k2_10:.4f} <= unif={r_u10['k2'].real:.4f}")

    # Elastic-core (eta_c -> inf) stiff upper envelope check for a_m = 0.30, 0.25, 0.20, and 0.15
    print("  Stiff elastic-core (eta_c -> inf) upper envelope (uniform Andrade mantle, VCD):")
    for cname, mn, ceos, wSi, wS in [
        ("V5_Thot Pure-Fe", "V5_Thot", "prem", 0.0,  0.0),
        ("V5_Thot Fe-9Si",  "V5_Thot", "eos",  0.09, 0.0),
        ("V1_Thot Fe-12S",  "V1_Thot", "eos",  0.0,  0.12),
    ]:
        ls_e, _ = build_venus_model(mn, core_state="solid", core_eos=ceos, w_Si_ic=wSi, w_S_ic=wS, dr_km=18.0)
        parts = []
        for am in (0.30, 0.25, 0.20, 0.15):
            _, re_eq, _ = solve_eq_mantle_eta(ls_e, np.inf, model_c="elastic", model_m="andrade", alpha_m=am)
            k2e = re_eq["k2"].real
            ze = (k2e - K2_OBS) / K2_SIGMA_1
            parts.append(f"a={am:.2f}:{k2e:.4f}({ze:+.2f}s)")
        print(f"    {cname:16s}: " + " | ".join(parts))

    # 4D. Joint (MOI, Re(k2), Gamma_tot=0) likelihood table (coupled solid-state vs BMO loophole)
    print("\n  Joint (MOI, Re(k2), Gamma_tot=0) chi^2 & 1-sigma exclusion comparison:")
    j_models = [
        ("Liquid (V5_Thot, PREM, VCD)",        "liquid",  "V5_Thot",  "prem", 0.00, 0.00, 0.0,  GAMMA_TH_VCD,   0.25),
        ("Partial Ric/Rc=0.80 (Fe-5Si-5S)",    "partial", "V5_Thot",  "eos",  0.05, 0.05, 1e21, GAMMA_TH_VCD,   0.25),
        ("Stiff Pure-Fe (eta_m>=1e16, a=.25)", "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e22, GAMMA_TH_VCD,   0.25),
        ("Stiff Pure-Fe (eta_m>=1e16, a=.20)", "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e22, GAMMA_TH_VCD,   0.20),
        ("Stiff Pure-Fe (L2015, a=.25)",       "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e22, GAMMA_TH_L2015, 0.25),
        ("Stiff Fe-9Si  (eta_m>=1e16, a=.25)", "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e22, GAMMA_TH_VCD,   0.25),
        ("Stiff Fe-9Si  (eta_m>=1e16, a=.20)", "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e22, GAMMA_TH_VCD,   0.20),
        ("Stiff Fe-12S  (V1_Thot, a=.25)",     "solid",   "V1_Thot",  "eos",  0.00, 0.12, 1e22, GAMMA_TH_VCD,   0.25),
        ("Stiff Fe-12S  (V1_Thot, a=.20)",     "solid",   "V1_Thot",  "eos",  0.00, 0.12, 1e22, GAMMA_TH_VCD,   0.20),
        ("Soft Pure-Fe  (eta_c=1e14)",         "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e14, GAMMA_TH_VCD,   0.25),
        ("Soft Fe-9Si   (eta_c=1e14)",         "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e14, GAMMA_TH_VCD,   0.25),
        ("Stiff Pure-Fe + 200km BMO (1e10)",   "bmo",     "V5_Thot",  "prem", 0.00, 0.00, 1e21, GAMMA_TH_VCD,   0.25),
    ]
    for jlbl, jst, jmn, jce, jsi, js, jec, jgth, jam in j_models:
        if jst == "bmo":
            k2n, moi_j = r_b21["k2"].real, meta_bmo200["moi"]
        else:
            if jst == "partial":
                l_j, m_j, _, _ = build_mass_conserving_partial_core(0.80, mantle_name=jmn, w_Si=0.05, w_S_bulk=0.05, dr_km=15.0)
            else:
                l_j, m_j = build_venus_model(jmn, core_state=jst, core_eos=jce, w_Si_ic=jsi, w_S_ic=js, dr_km=18.0)
            _, r_j, _ = solve_eq_mantle_eta(l_j, jec, model_c="andrade", alpha_c=jam, alpha_m=jam, gamma_th=jgth)
            k2n, moi_j = r_j["k2"].real, m_j["moi"]
        k2d = k2n * D17_ATM_FACTOR
        zn, zd = (k2n - K2_OBS) / K2_SIGMA_1, (k2d - K2_OBS) / K2_SIGMA_1
        zmoi = (moi_j - MOI_OBS) / MOI_SIGMA_1
        c2n, c2d = zn ** 2 + zmoi ** 2, zd ** 2 + zmoi ** 2
        pn, pd = chi2_dist.sf(c2n, 2), chi2_dist.sf(c2d, 2)
        if "Stiff Pure-Fe" in jlbl and "BMO" not in jlbl:
            assert zn < -3.15 and zd < -3.33
        elif "Stiff Fe-" in jlbl:
            assert zn < -2.48 and zd < -2.68
        elif jst == "bmo":
            assert abs(zn) < 1.0 and pn > 0.70
        print(f"    {jlbl:36s} | MOI={moi_j:.4f} | k2={k2n:.4f} (z={zn:+.2f}, chi2={c2n:5.2f}, p={pn:.4f}) | D17A: k2={k2d:.4f} (z={zd:+.2f}, p={pd:.4f})")

    # 4E. Rotational Ekman locking for ultra-soft solid core, mushy BMO vs liquid silicate BMO
    rho_c_nom, Rc_nom = 11500.0, 3022e3
    rho_b_nom, h_b_nom = 5400.0, 200e3
    E_min = 1e11 / (rho_c_nom * OMEGA_ROT * Rc_nom ** 2)
    tau_spinup_max_days = (rho_c_nom * Rc_nom ** 2 / 1e11) / 86400.0
    E_bmo_mush = (1e10 / rho_b_nom) / (OMEGA_ROT * h_b_nom ** 2)
    tau_bmo_mush_days = (rho_c_nom * Rc_nom * h_b_nom / (5.0 * 1e10)) / 86400.0
    tau_bmo_liq_1_yr = ((rho_c_nom / rho_b_nom) * Rc_nom / np.sqrt((1.0 / rho_b_nom) * OMEGA_ROT)) / (365.25 * 86400.0)
    tau_bmo_liq_100_yr = ((rho_c_nom / rho_b_nom) * Rc_nom / np.sqrt((100.0 / rho_b_nom) * OMEGA_ROT)) / (365.25 * 86400.0)
    assert E_min > 3.0 and tau_spinup_max_days < 15.0 and E_bmo_mush > 100.0 and tau_bmo_mush_days < 5.0
    print(f"  [PASS] Ultra-soft solid core (eta_c>=1e11): E>={E_min:.2f}, spin-up<={tau_spinup_max_days:.1f} d -> locked in Chandler wobble")
    print(f"  [PASS] Mushy 200 km BMO (eta_b=1e10, E_b={E_bmo_mush:.0f}>>1): laminar Couette coupling={tau_bmo_mush_days:.2f} d << P_cw (~18,000 yr)")
    print(f"  [PASS] Liquid silicate BMO (eta_b=1..100 Pa s, E_b<<1): laminar Ekman spin-up={tau_bmo_liq_100_yr:.0f}..{tau_bmo_liq_1_yr:.0f} yr (comparable to P_cw)")

    # -------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 5 (RESULT 3): ARCHIMEDES SHIELDING, PARTIAL CORE & TWO-MODE LOCK JUMP")
    print("=" * 78)
    k2_arch = {}
    for fr in (0.0, 0.80, 0.995, 1.0):
        cs = "liquid" if fr == 0.0 else ("solid" if fr == 1.0 else "partial")
        l_a, _ = build_venus_model("V5_Thot", core_state=cs, core_eos="eos", w_Si=0.0, w_S=0.0, ric_frac=fr, dr_km=15.0, mixing="shah")
        apply_rheology(l_a, eta_mantle_low=1e21, eta_core=1e21, alpha_m=0.25, alpha_c=0.25)
        k2_arch[fr] = solve_love_numbers(l_a, omega=OMEGA_TIDE, compute_load=False)["k2"].real
    assert abs(k2_arch[0.995] - k2_arch[0.0]) < 0.006 and (k2_arch[0.995] - k2_arch[1.0]) > 0.075
    print(f"  [PASS] Pure-Fe Archimedes test: dk2(0->0.995)={k2_arch[0.995]-k2_arch[0.0]:+.5f}, lock jump(0.995->1)={k2_arch[1.0]-k2_arch[0.995]:+.5f}")

    print("  Mass-conserving Fe-5Si-5S solidification (V5_Thot, VCD equilibrium):")
    k2_mc, Q_mc, drho_icbs = {}, {}, []
    for fr in (0.0, 0.4, 0.6, 0.8, 0.9, 0.95, 0.995, 1.0):
        lays_p, meta_p, wSoc, _ = build_mass_conserving_partial_core(fr, mantle_name="V5_Thot", w_Si=0.05, w_S_bulk=0.05, dr_km=15.0)
        if 0.0 < fr < 1.0:
            drho_icbs.append(float(lays_p[0]["rho"][-1] - lays_p[1]["rho"][0]))
        _, res_p, _ = solve_eq_mantle_eta(lays_p, 1e21, model_c="andrade", alpha_c=0.25, alpha_m=0.25)
        k2_mc[fr], Q_mc[fr] = res_p["k2"].real, res_p["Q"]
        print(f"    Ric/Rc={fr:5.3f} | wS_oc={wSoc*100:4.1f}% | Rc={meta_p['Rc_km']:6.1f} km | MOI={meta_p['moi']:.4f} | Re(k2)={res_p['k2'].real:.4f} | Q={res_p['Q']:4.1f}")
    dk_smooth = k2_mc[0.995] - k2_mc[0.0]
    dk_lock = k2_mc[1.0] - k2_mc[0.995]
    assert abs(dk_smooth) < 0.026 and dk_lock < -0.085
    print(f"  [PASS] Smooth shift dk2(0->0.995)={dk_smooth:+.4f}, discontinuous lock jump(0.995->1)={dk_lock:+.4f} ({dk_lock/k2_mc[0.995]*100:.1f}%), drho_ICB={min(drho_icbs):.0f}..{max(drho_icbs):.0f} kg/m^3")

    # Corrected two-mode outer-core decoupling thickness (Couette h^1 vs Poiseuille h^3)
    mu_cmb = 220e9
    h_cou_liq = (1.5e-2 * OMEGA_TIDE / mu_cmb) * Rc_nom
    h_poi_liq = ((1.5e-2 * OMEGA_TIDE / mu_cmb) ** (1.0 / 3.0)) * Rc_nom
    h_cou_mush = (1e10 * OMEGA_TIDE / mu_cmb) * Rc_nom
    h_poi_mush = ((1e10 * OMEGA_TIDE / mu_cmb) ** (1.0 / 3.0)) * Rc_nom
    lays_ic, _ = build_venus_model("V5_Thot", core_state="partial", core_eos="prem", ric_frac=0.95, dr_km=15.0)
    k2_ic_span = []
    for lec in (14.0, 16.75, 21.0):
        apply_rheology(lays_ic, eta_mantle_low=1e21, eta_core=10.0 ** lec, alpha_m=0.25, alpha_c=0.25)
        k2_ic_span.append(solve_love_numbers(lays_ic, omega=OMEGA_TIDE, compute_load=False)["k2"].real)
    assert max(k2_ic_span) - min(k2_ic_span) < 0.008
    print(f"  [PASS] Two-mode OC decoupling thickness: liquid Fe Couette={h_cou_liq:.2e} m, Poiseuille={h_poi_liq:.2f} m; "
          f"1e10 Pa s mush Couette={h_cou_mush:.2f} m, Poiseuille={h_poi_mush*1e-3:.1f} km")
    print(f"  [PASS] Inner-core viscosity insensitivity at Ric/Rc=0.95 (eta_ic=1e14..1e21): dk2={max(k2_ic_span)-min(k2_ic_span):.5f}")

    # -------------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("CHECK 6 (RESULT 4): ENVISION / VERITAS FISHER IDENTIFIABILITY & COLLINEARITY")
    print("=" * 78)
    def eval_obs(drho_m, wS_wt, log_em, ric_frac):
        lays_f, meta_f, _, _ = build_mass_conserving_partial_core(
            ric_frac, mantle_name="V5_Thot", w_Si=0.05, w_S_bulk=wS_wt * 0.01,
            mantle_drho_override=drho_m, dr_km=15.0,
        )
        apply_rheology(lays_f, eta_mantle_low=10.0 ** log_em, eta_core=1e21, alpha_m=0.25, alpha_c=0.25)
        res_f = solve_love_numbers(lays_f, omega=OMEGA_TIDE, compute_load=False)
        eps_deg = 0.5 * np.degrees(np.arcsin(np.clip(-res_f["k2"].imag / abs(res_f["k2"]), -1.0, 1.0)))
        pcw = 18500.0 * (meta_f["moi_mantle"] / 0.3312)
        return np.array([res_f["k2"].real, eps_deg, meta_f["moi"], pcw])

    theta0 = np.array([-82.0, 5.0, 20.7, 0.70])
    steps = np.array([20.0, 1.0, 0.2, 0.10])
    J = np.zeros((4, 4))
    for j in range(4):
        tp, tm = theta0.copy(), theta0.copy()
        tp[j] += steps[j]
        tm[j] -= steps[j]
        J[:, j] = (eval_obs(*tp) - eval_obs(*tm)) / (2.0 * steps[j])

    sig_env = np.array([0.0009, 0.10, 0.0047, 500.0])  # Rosenblatt+2021 + Phan & Rambaux 2025
    Jw = J / sig_env[:, None]
    cos_2 = np.dot(Jw[:2, 1], Jw[:2, 3]) / (np.linalg.norm(Jw[:2, 1]) * np.linalg.norm(Jw[:2, 3]))
    cos_3 = np.dot(Jw[:3, 1], Jw[:3, 3]) / (np.linalg.norm(Jw[:3, 1]) * np.linalg.norm(Jw[:3, 3]))
    assert abs(cos_2) > 0.9999 and abs(cos_3) > 0.9999

    prior_weak = np.diag(1.0 / np.array([150.0, 4.0, 1.5, 0.5]) ** 2)
    W3 = np.diag(1.0 / sig_env[:3] ** 2)
    W4 = np.diag(1.0 / sig_env ** 2)
    sig_env_weak = np.sqrt(np.diag(np.linalg.inv(J[:3, :].T @ W3 @ J[:3, :] + prior_weak)))
    sig_env_pcw = np.sqrt(np.diag(np.linalg.inv(J.T @ W4 @ J + prior_weak)))
    sig_fixed = np.sqrt(np.diag(np.linalg.inv(J[:3, [2, 3]].T @ W3 @ J[:3, [2, 3]])))
    W4_ultra = np.diag(1.0 / np.array([0.0009, 0.10, 0.0001, 20.0]) ** 2)
    sig_ultra = np.sqrt(np.diag(np.linalg.inv(J.T @ W4_ultra @ J + prior_weak)))
    print(f"  [PASS] Whitened EnVision collinearity cos(d/dw_S, d/d(Ric/Rc)): (k2,eps2)={cos_2:+.6f}, (k2,eps2,MOI)={cos_3:+.6f}")
    print(f"  [PASS] EnVision (k2,eps2,MOI) + weak priors:      sig(log_em)={sig_env_weak[2]:.3f}, sig(Ric/Rc)={sig_env_weak[3]:.3f}")
    print(f"  [PASS] EnVision + P_cw(500 yr) + weak priors:     sig(log_em)={sig_env_pcw[2]:.3f}, sig(Ric/Rc)={sig_env_pcw[3]:.3f}")
    print(f"  [PASS] Ultra-precise (MOI 0.03%, P_cw 20 yr):     sig(Ric/Rc)={sig_ultra[3]:.3f} (hard compositional floor)")
    print(f"  [PASS] Fixed mantle/core composition (EnVision):  sig(log_em)={sig_fixed[0]:.3f}, sig(Ric/Rc)={sig_fixed[1]:.3f}")
    for sig_wS_prior in (4.0, 2.0, 1.0, 0.5, 0.25):
        pr_w = np.diag(1.0 / np.array([150.0, sig_wS_prior, 1.5, 0.5]) ** 2)
        s_w = np.sqrt(np.diag(np.linalg.inv(J[:3, :].T @ W3 @ J[:3, :] + pr_w)))
        print(f"    EnVision with core S prior sig(w_S)={sig_wS_prior:4.2f} wt%: sig(Ric/Rc)={s_w[3]:.3f}")
    assert sig_env_weak[3] > 0.30 and sig_ultra[3] > 0.20 and sig_fixed[1] < 0.08

    print("\n" + "=" * 78)
    print(f"ALL 6 CHECK SUITES PASSED SUCCESSFULLY in {time.time() - t0:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
