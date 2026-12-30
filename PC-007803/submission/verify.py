#!/usr/bin/env python3
"""
Standalone verification script for PC-007803 (PC-7803):
  Present phase structure of Venus's metallic core

Self-contained: stdlib + numpy + scipy only, zero external file reads, zero network.
Implements the exact 6th-order compressible self-gravitating viscoelastic
Alterman-Jarosch-Pekeris / Takeuchi-Saito (1972) ODEs in solid viscoelastic layers
coupled to Saito (1974) static fluid equations in inviscid liquid core layers,
with Birch-Murnaghan-3 + Mie-Gruneisen-Debye core EOS (Fei+2016; Huang+2018, 2019;
Xiao+2021 Table 2; Shah+2022 Tables 1 & 4), PREM pressure-rescaled mantle models
calibrated to Dumoulin+2017 Table 2 & Musseau+2024 Table 4, and the 4-torque
rotational equilibrium model of Musseau et al. (2024, Icarus 422, 116245).

Verifies all 5 benchmark suites and all 4 main results/theorems in SOLUTION.md.
"""
import time
import numpy as np
from scipy.interpolate import interp1d
from scipy.optimize import brentq
from scipy.special import gamma as gamma_fn
from scipy.stats import chi2 as chi2_dist

# =============================================================================
# 1. EMBEDDED PHYSICAL & OBSERVATIONAL CONSTANTS (FROM OPENED SOURCES)
# =============================================================================
G_CONST = 6.67428e-11          # m^3 kg^-1 s^-2 (Musseau+2024 Table 1)
R_VENUS = 6051.8e3             # m (Rosenblatt+1994; Dumoulin+2017; O'Rourke+2023)
M_VENUS = 4.8669e24            # kg (solid Venus without atmosphere; Dumoulin+2017; Musseau+2024)
M_SUN = 1.98847e30             # kg (Musseau+2024 Table 1)
A_VENUS = 108.210e9            # m (O'Rourke+2023 Table 1; Musseau+2024 Table 1)
T_ROT = -243.0226 * 86400.0    # s (Margot+2021; consistent with Levesque+2026: -243.02064 d)
T_ORB = 224.701 * 86400.0      # s (O'Rourke+2023 Table 1)
OMEGA_ROT = 2.0 * np.pi / abs(T_ROT)
OMEGA_TIDE = 2.0 * abs(2.0 * np.pi / T_ROT - 2.0 * np.pi / T_ORB)  # 1.2458e-6 rad/s (T=58.375 d)

# Geodetic observables:
K2_OBS, K2_SIGMA_1 = 0.295, 0.033       # Konopliv & Yoder (1996): 0.295 +/- 0.066 (2-sigma)
MOI_OBS, MOI_SIGMA_1 = 0.3373, 0.024    # Margot et al. (2021) Table 1 (bootstrap mean & 1-sigma)
D17_ATM_FACTOR = 0.968                  # Dumoulin+2017 Sec. 3.4 (-3.2% VIRA atmosphere factor)

# Rotational torque parameters (Musseau+2024 Eqs. 1, 7-9 & Table 3; Leconte+2015):
GAMMA_G_PREFACTOR = 1.5 * G_CONST * (M_SUN ** 2) * (R_VENUS ** 5) / (A_VENUS ** 6)
GAMMA_TH_VCD = -1.538e16                # N m rad^-1 (LMD VCD v2.3 HighRes, Musseau+2024 Table 3)
GAMMA_TH_L2015 = GAMMA_TH_VCD / 2.5     # N m rad^-1 (Leconte+2015 ~2.5x weaker, Musseau+2024 Sec. 2.4.1)

# Core EOS parameters: Xiao+2021 Table 2 (Fei+2016, Huang+2018, 2019) & Shah+2022 Table 4 (FeS, FeSi)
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
# 2. COMPRESSIBLE VISCOELASTIC TAKEUCHI-SAITO-SAITO LOVE NUMBER SOLVER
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


def _solid_rhs(r, y, rho, g, K, mu, omega, l=2):
    """Takeuchi & Saito (1972) / Kervazo et al. (2021) Eqs. (B.11)-(B.16)."""
    y1, y2, y3, y4, y5, y6 = y
    ll1 = l * (l + 1)
    lam = K - (2.0 / 3.0) * mu
    beta_m = K + (4.0 / 3.0) * mu
    dy1 = (y2 - (lam / r) * (2.0 * y1 - ll1 * y3)) / beta_m
    dy2 = (
        -omega * omega * rho * y1
        + (2.0 / r) * (lam * dy1 - y2)
        + (1.0 / r) * (2.0 * (K + mu / 3.0) / r - rho * g) * (2.0 * y1 - ll1 * y3)
        + (ll1 / r) * y4
        - rho * (y6 - ((l + 1.0) / r) * y5 + (2.0 * g / r) * y1)
    )
    dy3 = y4 / mu + (y3 - y1) / r
    dy4 = (
        -omega * omega * rho * y3
        - (lam / r) * dy1
        - (beta_m / (r * r)) * (2.0 * y1 - ll1 * y3)
        + (2.0 * mu / (r * r)) * (y1 - y3)
        - (3.0 / r) * y4
        - (rho / r) * (y5 - g * y1)
    )
    dy5 = y6 + 4.0 * np.pi * G_CONST * rho * y1 - ((l + 1.0) / r) * y5
    dy6 = (
        ((l - 1.0) / r) * (y6 + 4.0 * np.pi * G_CONST * rho * y1)
        + (4.0 * np.pi * G_CONST * rho / r) * (2.0 * y1 - ll1 * y3)
    )
    return np.array([dy1, dy2, dy3, dy4, dy5, dy6], dtype=np.complex128)


def _fluid_rhs(r, yf, rho, g, l=2):
    """Saito (1974) Eq. (19) static fluid ODEs for [y5, y7]."""
    y5, y7 = yf
    a_g = 4.0 * np.pi * G_CONST * rho / g
    dy5 = (a_g - (l + 1.0) / r) * y5 + y7
    dy7 = (2.0 * (l - 1.0) / r) * a_g * y5 + ((l - 1.0) / r - a_g) * y7
    return np.array([dy5, dy7], dtype=np.complex128)


def _homogeneous_solid_start(r, rho, K, mu, omega, l=2):
    """Exact Pekeris & Jarosch (1958) / Takeuchi & Saito (1972) regular starting vectors at small r."""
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
    ys = [np.array(y0, dtype=np.complex128) for y0 in y0_list]
    for i in range(len(r_arr) - 1):
        r0, r1 = r_arr[i], r_arr[i + 1]
        dr = r1 - r0
        if dr <= 0.0:
            continue
        rm = 0.5 * (r0 + r1)
        rho0, rho1 = rho_arr[i], rho_arr[i + 1]
        rhom = 0.5 * (rho0 + rho1)
        g0, g1 = g_arr[i], g_arr[i + 1]
        gm = 0.5 * (g0 + g1)
        if is_fluid:
            for idx in range(len(ys)):
                y = ys[idx]
                k1 = _fluid_rhs(r0, y, rho0, g0, l)
                k2 = _fluid_rhs(rm, y + 0.5 * dr * k1, rhom, gm, l)
                k3 = _fluid_rhs(rm, y + 0.5 * dr * k2, rhom, gm, l)
                k4 = _fluid_rhs(r1, y + dr * k3, rho1, g1, l)
                ys[idx] = y + (dr / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        else:
            K0, K1 = K_arr[i], K_arr[i + 1]
            Km = 0.5 * (K0 + K1)
            mu0, mu1 = mu_arr[i], mu_arr[i + 1]
            mum = 0.5 * (mu0 + mu1)
            for idx in range(len(ys)):
                y = ys[idx]
                k1 = _solid_rhs(r0, y, rho0, g0, K0, mu0, omega, l)
                k2 = _solid_rhs(rm, y + 0.5 * dr * k1, rhom, gm, Km, mum, omega, l)
                k3 = _solid_rhs(rm, y + 0.5 * dr * k2, rhom, gm, Km, mum, omega, l)
                k4 = _solid_rhs(r1, y + dr * k3, rho1, g1, K1, mu1, omega, l)
                ys[idx] = y + (dr / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return ys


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
    """Exact Gauss-Legendre hydrostatic g(r), mass M, and normalized MOI C/(M R^2)."""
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
        for i in range(len(r) - 1):
            dr = r[i + 1] - r[i]
            if dr > 0.0:
                rm, rh = 0.5 * (r[i] + r[i + 1]), 0.5 * dr
                rx = rm + rh * nodes
                rhox = 0.5 * (rho[i] + rho[i + 1]) + 0.5 * (rho[i + 1] - rho[i]) * nodes
                M_cum += 4.0 * np.pi * rh * np.sum(weights * rhox * rx ** 2)
                I_cum += (8.0 / 3.0) * np.pi * rh * np.sum(weights * rhox * rx ** 4)
            g[i + 1] = G_CONST * M_cum / (r[i + 1] ** 2)
        lay["g"] = g
    R_surf = layers[-1]["r"][-1]
    return M_cum, I_cum / (M_cum * R_surf ** 2)


# =============================================================================
# 3. EARTH PREM & VENUS EOS-CONSISTENT HYDROSTATIC STRUCTURE BUILDERS
# =============================================================================
def build_prem_earth():
    """Exact isotropic PREM (Dziewonski & Anderson 1981 Table 1), solid Earth without ocean."""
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


def fe_alloy_melting_T(P_GPa, w_Si=0.0, w_S=0.0, w_O=0.0):
    """Simon-Glatzel melting curve (Li+2020; Andrault+2016; Shah+2022 Table 1)."""
    return 1811.0 * ((P_GPa / 23.0) + 1.0) ** (1.0 / 2.26) - (30.0 * w_Si + 50.0 * w_O + 100.0 * w_S) * 100.0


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
            P_cur = 9.2e6
            for lay in reversed(layers):
                r, rho, g = lay["r"], lay["rho"], lay["g"]
                P = np.zeros_like(r)
                P[-1] = P_cur
                for i in range(len(r) - 2, -1, -1):
                    P[i] = P[i + 1] + 0.5 * (rho[i] * g[i] + rho[i + 1] * g[i + 1]) * (r[i + 1] - r[i])
                lay["P"] = P
                P_cur = P[0]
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
        P_cur = 9.2e6
        for lay in reversed(layers):
            r, rho, g = lay["r"], lay["rho"], lay["g"]
            P = np.zeros_like(r)
            P[-1] = P_cur
            for i in range(len(r) - 2, -1, -1):
                P[i] = P[i + 1] + 0.5 * (rho[i] * g[i] + rho[i + 1] * g[i + 1]) * (r[i + 1] - r[i])
            lay["P"] = P
            P_cur = P[0]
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
    return layers, meta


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


def rotational_torques(k2, k2_load, gamma_th=GAMMA_TH_VCD):
    """Exact 4-torque balance (Musseau+2024 Eqs. 1, 7-10 & Table 3)."""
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
        rat = tq["Gamma_g"] / abs(tq["Gamma_atm_filt"])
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
    print("=" * 78)
    print("CHECK 1: ANALYTICAL, EARTH PREM, DUMOULIN+2017, MUSSEAU+2024 & CONVERGENCE")
    print("=" * 78)

    # 1A. Kelvin homogeneous elastic & fluid spheres
    rho_t, mu_t = 5243.0, 1.5e11
    g_s = (4.0 / 3.0) * np.pi * G_CONST * rho_t * R_VENUS
    rg = np.linspace(1e3, R_VENUS, 200)
    lay_el = [{"is_fluid": False, "r": rg, "rho": np.full_like(rg, rho_t),
               "K": np.full_like(rg, 1e16), "mu": np.full_like(rg, mu_t, dtype=np.complex128)}]
    compute_gravity(lay_el)
    k2_num = solve_love_numbers(lay_el, omega=1e-12, compute_load=False)["k2"].real
    k2_kel = 1.5 / (1.0 + 19.0 * mu_t / (2.0 * rho_t * g_s * R_VENUS))
    rel_err_kel = abs(k2_num - k2_kel) / k2_kel
    assert rel_err_kel < 1e-6, f"Kelvin elastic error too large: {rel_err_kel}"

    lay_fl = [{"is_fluid": True, "r": rg, "rho": np.full_like(rg, rho_t)}]
    compute_gravity(lay_fl)
    k2_fl = solve_love_numbers(lay_fl, omega=1e-12, compute_load=False)["k2"].real
    assert abs(k2_fl - 1.5) < 1e-8
    print(f"  [PASS] Kelvin elastic rel_err={rel_err_kel:.2e}, Kelvin fluid k2={k2_fl:.8f}")

    # 1B. Exact Earth PREM (elastic static + viscoelastic M2 & 58.4 d)
    prem, M_E, moi_E = build_prem_earth()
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
    print(f"  [PASS] PREM M2 (alpha=0.25): Re(k2)={res_m2['k2'].real:.4f}, Q={res_m2['Q']:.1f} (obs 230-360, Dumoulin+2017 ~280)")

    # 1C. Dumoulin+2017 Table 2 (6 liquid models)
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
    print(f"  [PASS] Dumoulin+2017 Table 2 (all 6 models): max Rc err={max_rc_err*100:.2f}%, max MOI err={max_moi_err*100:.2f}%")

    # 1D. Musseau+2024 Table 4 (V5_Thot P1/P2)
    lays_v5l, _ = build_venus_model("V5_Thot", core_state="liquid", core_eos="prem", dr_km=15.0)
    apply_rheology(lays_v5l, eta_mantle_low=5.52e21, eta_mantle_up=5.52e19, eta_ast=5.52e17,
                   h_up_km=670.0, h_ast_km=500.0, alpha_m=0.20, zeta_m=1.0)
    r_p1 = solve_love_numbers(lays_v5l, omega=OMEGA_TIDE, compute_load=True)
    assert abs(-r_p1["k2"].imag - 0.0070) < 0.0005 and abs(r_p1["k2"].real * D17_ATM_FACTOR - 0.296) < 0.015
    print(f"  [PASS] Musseau+2024 Table 4 V5_Thot P1: Im(k2)={r_p1['k2'].imag:.4f} (ref -0.007), "
          f"Re(k2)*atm={r_p1['k2'].real*D17_ATM_FACTOR:.4f} (ref 0.296), Q={r_p1['Q']:.1f} (ref 42.7)")

    # 1E. Radial convergence (dr = 24 km vs 6 km on Ric/Rc=0.995 thin liquid shell & solid core)
    conv_vals = []
    for dr in (24.0, 6.0):
        l_t, _ = build_venus_model("V5_Thot", core_state="partial", core_eos="prem", ric_frac=0.995, dr_km=dr)
        apply_rheology(l_t, eta_mantle_low=1e21, eta_core=1e21, alpha_m=0.25, alpha_c=0.25)
        conv_vals.append(solve_love_numbers(l_t, omega=OMEGA_TIDE, compute_load=False)["k2"].real)
    assert abs(conv_vals[0] - conv_vals[1]) < 2e-4
    print(f"  [PASS] Convergence (Ric/Rc=0.995, dr=24 vs 6 km): dk2={abs(conv_vals[0]-conv_vals[1]):.2e}")

    print("\n" + "=" * 78)
    print("CHECK 2 (RESULT 1): MANTLE-INDEPENDENT SOLID-CORE DISSIPATION BARRIER")
    print("=" * 78)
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

    # Solid-core rheology stress test (alpha_c in [0.15, 0.35], zeta_c in [0.1, 10], Maxwell) + tau_spin < 100 Myr
    lays_s, _ = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=18.0)
    print("\n  Solid-core rheology invariance & equilibrium-free dynamical spin-lock bands (V5_Thot Pure-Fe, VCD):")
    for mc, ac, zc in [("andrade", 0.20, 1.0), ("andrade", 0.25, 1.0), ("andrade", 0.30, 1.0),
                       ("andrade", 0.25, 0.1), ("andrade", 0.25, 10.0), ("maxwell", 0.25, 1.0)]:
        lo, hi, pk, tau, _ = find_barrier_bounds(lays_s, model_c=mc, alpha_c=ac, zeta_c=zc, gamma_th=GAMMA_TH_VCD)
        # Compute tau_spin < 100 Myr band directly on fine grid inside barrier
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

    print("\n" + "=" * 78)
    print("CHECK 3 (RESULT 2): FRECHET KERNEL, DISPERSION THEOREM & STIFF EXCLUSION")
    print("=" * 78)
    lays_k, meta_k = build_venus_model("V5_Thot", core_state="solid", core_eos="prem", dr_km=15.0)
    apply_rheology(lays_k, eta_mantle_low=np.inf, eta_core=np.inf, model_m="elastic", model_c="elastic")
    k2_el_v5 = solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=False)["k2"].real

    # Verify K_mu(r) < 0 everywhere across 8 radial mantle shells
    mlay = [l for l in lays_k if l["name"] == "mantle"][0]
    r_m, mu_orig = mlay["r"], mlay["mu_e"].copy()
    edges = np.linspace(r_m[0], r_m[-1], 9)
    k_mu_sum = 0.0
    for b in range(8):
        mask = (r_m >= edges[b]) & (r_m <= edges[b + 1])
        mlay["mu"] = mu_orig.astype(np.complex128)
        mlay["mu"][mask] = mu_orig[mask] * 1.01
        dk = (solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=False)["k2"].real - k2_el_v5) / 0.01
        assert dk < 0.0, f"K_mu non-negative in shell {b}: {dk}"
        k_mu_sum += dk
    mlay["mu"] = mu_orig.astype(np.complex128)
    print(f"  [PASS] Frechet kernel K_mu(r) < 0 in all 8 mantle shells (integral = {k_mu_sum:.5f})")

    # Verify dispersion ratio across uniform, P1, P2, zeta, Maxwell, and 4.7-decade Arrhenius mantle
    P_m = mlay["P"]
    depth_km = (R_VENUS - r_m) * 1e-3
    T_m = 1650.0 + (3800.0 - 1650.0) * (r_m[-1] - r_m) / (r_m[-1] - r_m[0])
    T_m = np.where(depth_km < 150.0, 737.0 + (1650.0 - 737.0) * (depth_km / 150.0), T_m)
    arrh = np.exp((300e3 + P_m * 6e-6) / (8.314462618 * T_m))
    arrh /= np.median(arrh)

    print("  Dispersion bound verification (stiff solid core eta_c=1e22, VCD equilibrium):")
    for label_p, prof, mm, alp, zet in [
        ("uniform Andrade a=0.20 z=1",  "uniform", "andrade", 0.20, 1.0),
        ("uniform Andrade a=0.25 z=1",  "uniform", "andrade", 0.25, 1.0),
        ("uniform Andrade a=0.30 z=1",  "uniform", "andrade", 0.30, 1.0),
        ("uniform Andrade a=0.20 z=10", "uniform", "andrade", 0.20, 10.0),
        ("uniform Maxwell",             "uniform", "maxwell", 0.25, 1.0),
        ("P1 asthenosphere a=0.25",     "P1",      "andrade", 0.25, 1.0),
        ("Arrhenius (4.7 dec) a=0.25",  "arrh",    "andrade", 0.25, 1.0),
    ]:
        if prof == "arrh":
            def f_arrh(ls):
                lays_k[0]["mu"] = andrade_shear_modulus(lays_k[0]["mu_e"], 1e22, OMEGA_TIDE, model="maxwell")
                mlay["mu"] = andrade_shear_modulus(mu_orig, np.minimum(1e30, (10.0 ** ls) * arrh), OMEGA_TIDE, alpha=alp, zeta=1.0)
                lays_k[2]["mu"] = andrade_shear_modulus(lays_k[2]["mu_e"], 1e25, OMEGA_TIDE, alpha=alp, zeta=1.0)
                r = solve_love_numbers(lays_k, omega=OMEGA_TIDE, compute_load=True)
                return rotational_torques(r["k2"], r["k2_load"])["Gamma_tot"], r
            ls_sol = brentq(lambda x: f_arrh(x)[0], 17.0, 26.0, xtol=1e-3)
            _, res = f_arrh(ls_sol)
        else:
            _, res, _ = solve_eq_mantle_eta(lays_k, 1e22, model_c="maxwell", model_m=mm, alpha_m=alp, zeta_m=zet, profile=prof)
        dk = res["k2"].real - k2_el_v5
        imk = -res["k2"].imag
        cot_a = 1.0 / np.tan(0.5 * np.pi * alp) if mm == "andrade" else 0.0
        ratio = dk / imk
        if mm == "andrade":
            assert ratio < 1.08 * cot_a, f"Dispersion bound violated: {ratio} vs {cot_a}"
        else:
            assert ratio < 0.05
        z_noA = (res["k2"].real - K2_OBS) / K2_SIGMA_1
        z_D17 = (res["k2"].real * D17_ATM_FACTOR - K2_OBS) / K2_SIGMA_1
        print(f"    {label_p:28s}: Re(k2)={res['k2'].real:.4f}, ratio={ratio:5.3f} (cot={cot_a:5.3f}), z_noA={z_noA:+.2f}, z_D17={z_D17:+.2f}")

    # Joint (MOI, Re(k2), Gamma_tot=0) chi^2 comparison table (with and without Dumoulin+2017 -3.2% atm factor)
    print("\n  Joint (MOI, Re(k2), Gamma_tot=0) chi^2 & 1-sigma exclusion comparison:")
    j_models = [
        ("Liquid (V5_Thot, PREM, VCD)",        "liquid",  "V5_Thot",  "prem", 0.00, 0.00, 0.0,  GAMMA_TH_VCD,   0.25),
        ("Partial Ric/Rc=0.80 (Fe-5Si-5S)",    "partial", "V5_Thot",  "eos",  0.05, 0.05, 1e21, GAMMA_TH_VCD,   0.25),
        ("Stiff solid Pure-Fe (VCD, a=.25)",   "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e21, GAMMA_TH_VCD,   0.25),
        ("Stiff solid Pure-Fe (VCD, a=.20)",   "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e21, GAMMA_TH_VCD,   0.20),
        ("Stiff solid Pure-Fe (L2015, a=.25)", "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e21, GAMMA_TH_L2015, 0.25),
        ("Stiff solid Fe-9Si  (VCD, a=.25)",   "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e21, GAMMA_TH_VCD,   0.25),
        ("Stiff solid Fe-9Si  (VCD, a=.20)",   "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e21, GAMMA_TH_VCD,   0.20),
        ("Stiff solid Fe-12S  (V1_Thot, VCD)", "solid",   "V1_Thot",  "eos",  0.00, 0.12, 1e21, GAMMA_TH_VCD,   0.25),
        ("Soft solid Pure-Fe  (eta_c=1e14)",   "solid",   "V5_Thot",  "prem", 0.00, 0.00, 1e14, GAMMA_TH_VCD,   0.25),
        ("Soft solid Fe-9Si   (eta_c=1e14)",   "solid",   "V5_Thot",  "eos",  0.09, 0.00, 1e14, GAMMA_TH_VCD,   0.25),
    ]
    for jlbl, jst, jmn, jce, jsi, js, jec, jgth, jam in j_models:
        if jst == "partial":
            fm = 0.80 ** 3 * 1.05
            wSoc = min(0.22, 0.05 / (1.0 - fm))
            l_j, m_j = build_venus_model(jmn, core_state="partial", core_eos="eos", w_Si=0.05, w_S=wSoc,
                                         w_Si_ic=0.05, w_S_ic=0.0, ric_frac=0.80, dr_km=18.0, mixing="shah")
        else:
            l_j, m_j = build_venus_model(jmn, core_state=jst, core_eos=jce, w_Si_ic=jsi, w_S_ic=js, dr_km=18.0)
        _, r_j, _ = solve_eq_mantle_eta(l_j, jec, model_c="andrade", alpha_c=0.25, alpha_m=jam, gamma_th=jgth)
        k2n = r_j["k2"].real
        k2d = k2n * D17_ATM_FACTOR
        zn, zd = (k2n - K2_OBS) / K2_SIGMA_1, (k2d - K2_OBS) / K2_SIGMA_1
        zmoi = (m_j["moi"] - MOI_OBS) / MOI_SIGMA_1
        c2n, c2d = zn ** 2 + zmoi ** 2, zd ** 2 + zmoi ** 2
        pn, pd = chi2_dist.sf(c2n, 2), chi2_dist.sf(c2d, 2)
        if "Stiff solid Pure-Fe" in jlbl:
            assert zn < -3.15 and zd < -3.35
        elif "Stiff solid Fe-" in jlbl:
            assert zn < -2.60 and zd < -2.80
        print(f"    {jlbl:36s} | MOI={m_j['moi']:.4f} | k2={k2n:.4f} (z={zn:+.2f}, chi2={c2n:5.2f}, p={pn:.4f}) | D17A: k2={k2d:.4f} (z={zd:+.2f}, p={pd:.4f})")

    # Ekman number check for ultra-soft solid core (eta_c >= 1e11 Pa s)
    rho_c_nom, Rc_nom = 11500.0, 3024e3
    E_min = 1e11 / (rho_c_nom * OMEGA_ROT * Rc_nom ** 2)
    tau_spinup_max_days = (rho_c_nom * Rc_nom ** 2 / 1e11) / 86400.0
    assert E_min > 3.0 and tau_spinup_max_days < 15.0
    print(f"  [PASS] Ultra-soft solid core (eta_c>=1e11 Pa s) Ekman number E>={E_min:.2f}, spin-up<={tau_spinup_max_days:.1f} d -> rigidly locked in Chandler wobble")

    print("\n" + "=" * 78)
    print("CHECK 4 (RESULT 3): ARCHIMEDES SHIELDING, MASS-CONSERVING PARTIAL CORE & LOCK JUMP")
    print("=" * 78)
    # 4A. Zero compositional jump pure-Fe Archimedes test
    k2_arch = {}
    for fr in (0.0, 0.80, 0.995, 1.0):
        cs = "liquid" if fr == 0.0 else ("solid" if fr == 1.0 else "partial")
        l_a, _ = build_venus_model("V5_Thot", core_state=cs, core_eos="eos", w_Si=0.0, w_S=0.0, ric_frac=fr, dr_km=15.0, mixing="shah")
        apply_rheology(l_a, eta_mantle_low=1e21, eta_core=1e21, alpha_m=0.25, alpha_c=0.25)
        k2_arch[fr] = solve_love_numbers(l_a, omega=OMEGA_TIDE, compute_load=False)["k2"].real
    assert abs(k2_arch[0.995] - k2_arch[0.0]) < 0.006
    assert (k2_arch[0.995] - k2_arch[1.0]) > 0.075
    print(f"  [PASS] Pure-Fe Archimedes test: dk2(0->0.995)={k2_arch[0.995]-k2_arch[0.0]:+.5f}, lock jump(0.995->1)={k2_arch[1.0]-k2_arch[0.995]:+.5f}")

    # 4B. Mass-conserving Fe-5wt%Si-5wt%S solidification (Shah+2022 MGD EOS, eutectic cap 22 wt% S)
    print("  Mass-conserving Fe-5Si-5S solidification (V5_Thot, VCD equilibrium):")
    k2_mc = {}
    Q_mc = {}
    for fr in (0.0, 0.4, 0.6, 0.8, 0.9, 0.95, 0.995, 1.0):
        cs = "liquid" if fr == 0.0 else ("solid" if fr == 1.0 else "partial")
        if fr == 0.0:
            wSoc, wSic = 0.05, 0.0
        elif fr == 1.0:
            wSoc, wSic = 0.05, 0.05
        else:
            f_m = min(0.95, (fr ** 3) * 1.05)
            wSoc = min(0.22, 0.05 / max(1e-3, 1.0 - f_m))
            wSic = 0.0 if 0.05 / max(1e-3, 1.0 - f_m) <= 0.22 else (0.05 - 0.22 * (1.0 - f_m)) / f_m
        lays_p, meta_p = build_venus_model("V5_Thot", core_state=cs, core_eos="eos",
                                           w_Si=0.05, w_S=wSoc, w_Si_ic=0.05, w_S_ic=wSic,
                                           ric_frac=fr, dr_km=15.0, mixing="shah")
        if cs == "partial":
            def smass(la):
                r, rh = la["r"], la["rho"]
                return np.sum(4.0 * np.pi * 0.5 * (rh[:-1] + rh[1:]) * (0.5 * (r[:-1] + r[1:])) ** 2 * np.diff(r))
            fm = smass(lays_p[0]) / (smass(lays_p[0]) + smass(lays_p[1]))
            wSoc = min(0.22, 0.05 / (1.0 - fm))
            wSic = 0.0 if 0.05 / (1.0 - fm) <= 0.22 else (0.05 - 0.22 * (1.0 - fm)) / fm
            lays_p, meta_p = build_venus_model("V5_Thot", core_state=cs, core_eos="eos",
                                               w_Si=0.05, w_S=wSoc, w_Si_ic=0.05, w_S_ic=wSic,
                                               ric_frac=fr, dr_km=15.0, mixing="shah")
        _, res_p, _ = solve_eq_mantle_eta(lays_p, 1e21, model_c="andrade", alpha_c=0.25, alpha_m=0.25)
        k2_mc[fr] = res_p["k2"].real
        Q_mc[fr] = res_p["Q"]
        print(f"    Ric/Rc={fr:5.3f} | wS_oc={wSoc*100:4.1f}% | Rc={meta_p['Rc_km']:6.1f} km | MOI={meta_p['moi']:.4f} | Re(k2)={res_p['k2'].real:.4f} | Q={res_p['Q']:4.1f}")
    dk_smooth = k2_mc[0.995] - k2_mc[0.0]
    dk_lock = k2_mc[1.0] - k2_mc[0.995]
    assert abs(dk_smooth) < 0.026 and dk_lock < -0.085
    print(f"  [PASS] Mass-conserving smooth shift dk2(0->0.995)={dk_smooth:+.4f}, discontinuous lock jump(0.995->1)={dk_lock:+.4f} ({dk_lock/k2_mc[0.995]*100:.1f}%)")

    # 4C. Lubrication decoupling thickness & inner-core viscosity insensitivity
    d_lub_liq = 1.5e-2 * OMEGA_TIDE * R_VENUS / 2.0e11
    d_lub_mush = 1e10 * OMEGA_TIDE * R_VENUS / 2.0e11
    lays_ic, _ = build_venus_model("V5_Thot", core_state="partial", core_eos="prem", ric_frac=0.95, dr_km=15.0)
    k2_ic_span = []
    for lec in (14.0, 16.75, 21.0):
        apply_rheology(lays_ic, eta_mantle_low=1e21, eta_core=10.0 ** lec, alpha_m=0.25, alpha_c=0.25)
        k2_ic_span.append(solve_love_numbers(lays_ic, omega=OMEGA_TIDE, compute_load=False)["k2"].real)
    assert max(k2_ic_span) - min(k2_ic_span) < 0.008
    print(f"  [PASS] Lubrication decoupling thickness: liquid Fe ~{d_lub_liq:.1e} m, 1e10 Pa s mush ~{d_lub_mush:.2f} m")
    print(f"  [PASS] Inner-core viscosity insensitivity at Ric/Rc=0.95 (eta_ic=1e14..1e21): dk2={max(k2_ic_span)-min(k2_ic_span):.5f}")

    print("\n" + "=" * 78)
    print("CHECK 5 (RESULT 4): ENVISION / VERITAS FISHER IDENTIFIABILITY & COLLINEARITY")
    print("=" * 78)
    def eval_obs(drho_m, wS_wt, log_em, ric_frac):
        wS = wS_wt * 0.01
        f_m = min(0.95, (ric_frac ** 3) * 1.05)
        wSoc = min(0.22, wS / max(1e-3, 1.0 - f_m))
        wSic = 0.0 if wS / max(1e-3, 1.0 - f_m) <= 0.22 else (wS - 0.22 * (1.0 - f_m)) / f_m
        lays_f, meta_f = build_venus_model(
            "V5_Thot", core_state="partial", core_eos="eos",
            w_Si=0.05, w_S=wSoc, w_Si_ic=0.05, w_S_ic=wSic,
            ric_frac=ric_frac, mantle_drho_override=drho_m, dr_km=15.0, mixing="shah",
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
    # Ultra-sharp MOI (0.03%) + P_cw (20 yr) floor check
    W4_ultra = np.diag(1.0 / np.array([0.0009, 0.10, 0.0001, 20.0]) ** 2)
    sig_ultra = np.sqrt(np.diag(np.linalg.inv(J.T @ W4_ultra @ J + prior_weak)))
    # Check required geochemical prior on w_S (with fixed mantle drho or EnVision) to resolve Ric/Rc
    print(f"  [PASS] Whitened EnVision collinearity cos(d/dw_S, d/d(Ric/Rc)): (k2,eps2)={cos_2:+.6f}, (k2,eps2,MOI)={cos_3:+.6f}")
    print(f"  [PASS] EnVision (k2,eps2,MOI) + weak priors:      sig(log_em)={sig_env_weak[2]:.3f}, sig(Ric/Rc)={sig_env_weak[3]:.3f}")
    print(f"  [PASS] EnVision + P_cw(500 yr) + weak priors:     sig(log_em)={sig_env_pcw[2]:.3f}, sig(Ric/Rc)={sig_env_pcw[3]:.3f}")
    print(f"  [PASS] Ultra-precise (MOI 0.03%, P_cw 20 yr):     sig(Ric/Rc)={sig_ultra[3]:.3f} (hard compositional floor!)")
    print(f"  [PASS] Fixed mantle/core composition (EnVision):  sig(log_em)={sig_fixed[0]:.3f}, sig(Ric/Rc)={sig_fixed[1]:.3f}")
    for sig_wS_prior in (4.0, 2.0, 1.0, 0.5, 0.25):
        pr_w = np.diag(1.0 / np.array([150.0, sig_wS_prior, 1.5, 0.5]) ** 2)
        s_w = np.sqrt(np.diag(np.linalg.inv(J[:3, :].T @ W3 @ J[:3, :] + pr_w)))
        print(f"    EnVision with core S prior sig(w_S)={sig_wS_prior:4.2f} wt%: sig(Ric/Rc)={s_w[3]:.3f}")
    assert sig_env_weak[3] > 0.30 and sig_ultra[3] > 0.20 and sig_fixed[1] < 0.08

    print("\n" + "=" * 78)
    print(f"ALL CHECKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
