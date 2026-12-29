#!/usr/bin/env python3
"""
Deterministic Verification Script for PC-000754 (Revision 1):
Energy and Momentum Input that Accelerates the Fast Solar Wind.

Uses ONLY Python 3 standard library + numpy + scipy (no numba, no network).
Verifies:
  1. Exact Anisotropic Two-Fluid Work-Heat-Conduction Conservation Identities (Theorem 1),
     complete 4-zone radial energy & momentum decomposition for Model PCH and Model ECH,
     grid convergence (N=260 -> N=520), residual-energy check (sigma_R = -0.10), AND
     comprehensive closure-constant & unified-closure sensitivity spreads (Reviewer Point 1:
     PCH retuned across c2 in [0.15, 0.34], alpha_H in [0.50, 1.05], sigma_lnr in [0.20, 0.50],
     cap_zminus T/F, cyclotron vs mirror threshold; ECH under PCH & Chandran+2011 closures).
  2. Conditional Necessary Thermal + Ambipolar Speed Ceilings and Wave-Fraction Lower Bounds
     from Cranmer (2020, Table 2) 16th/50th/84th percentiles (joint shifts + independent
     split-normal Monte Carlo + nonzero conductive flux at 2.0 Rs including PCH eps_q(2 Rs)
     and Cranmer Appendix Te fit + evaluation at 1.5 Rs and 4.0 Rs) + zero-wave purely
     thermal Spitzer-Hollweg two-fluid transonic solutions (Theorem 2, Reviewer Point 2).
  3. Coronal-Base Interchange-Reconnection / Jetlet Specific-Energy, Escape-Fraction, and
     Conditional Necessary Wave-Generation Lower Bounds for Bale+2023 & Raouafi+2023 + full
     nonlinear Hybrid Reconnection-Wave Transonic Scan demonstrating non-sufficiency at
     f_wave = 0.85 -> 704.8 km/s < 763 km/s (Theorem 3, Reviewer Point 2).
  4. Generalized Leer-Holzer Transonic Green's Function Sensitivity Kernels S_M(r0), S_U(r0),
     S_cond(r0), S_res(r0) across r0 in [1.10, 100] R_sun for all 4 deposition channels
     (Q_perp, Q_par, Q_e, f_mom) with exact closure S_M + S_U + S_cd + S_res = 1 (Theorem 4).
  5. Quantitative Audit of 2024-2026 Multi-Spacecraft Energy Budgets (Badman+2026
     arXiv:2609.00318; Rivera+2026 arXiv:2610.04669), including exact mass-flux vs.
     magnetic-flux invariant mismatch diagnosis, multi-term jointly consistent chi^2
     reconciliations across all affected terms (Reviewer Point 3), and exact WKB damping bound.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.linalg import solve_banded
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize

# ==============================================================================
# Physical Constants (SI, CODATA / IAU)
# ==============================================================================
GM_SUN = 1.3271244e20        # m^3 s^-2
R_SUN = 6.957e8              # m
M_P = 1.67262192369e-27      # kg
M_E = 9.1093837015e-31       # kg
K_B = 1.380649e-23           # J K^-1
E_CHARGE = 1.602176634e-19   # C
MU_0 = 4.0e-7 * np.pi        # H m^-1
EPS_0 = 8.8541878128e-12     # F m^-1
AU = 1.495978707e11          # m
AU_RS = AU / R_SUN           # 215.032155... R_sun
EV_PER_JKG = M_P / E_CHARGE  # (eV/proton) per (J/kg)
KB_EV_MK = (K_B * 1.0e6) / E_CHARGE  # 86.1733326 eV / MK
LN_LAMBDA = 23.0

# Chandran+2011 Eq. (31): kappa_e0 = 1.84e-5 / ln(Lambda) erg s^-1 K^-7/2 cm^-1 -> SI
KAPPA_E0 = (1.84e-5 / LN_LAMBDA) * 1.0e-5  # 8.0e-12 W m^-1 K^-7/2
_COUL_FAC = (E_CHARGE**2 / (4.0 * np.pi * EPS_0))**2
# Chandran+2011 Eqs. (21) & (23) Coulomb collision prefactors in SI
C_NU_PE = 4.0 * np.sqrt(2.0 * np.pi * M_E) * _COUL_FAC * LN_LAMBDA / (3.0 * M_P)
C_NU_PP = 4.0 * np.sqrt(np.pi) * _COUL_FAC * LN_LAMBDA / (3.0 * np.sqrt(M_P))
# Chandran+2011 Eq. (38) instability scattering prefactor
NU_0_INST = 0.02 * np.sqrt(GM_SUN / R_SUN**3)

_COL_MAP_CACHE = {}


def _get_col_maps(N, ku=9):
    key = (N, ku)
    if key in _COL_MAP_CACHE:
        return _COL_MAP_CACHE[key]
    nt = 5 * N
    maps = []
    for col in range(15):
        nm = col // 5
        vv = col % 5
        cols = np.arange(nm, N, 3) * 5 + vv
        ab_r_list = []
        ab_c_list = []
        df_r_list = []
        for c in cols:
            nd = c // 5
            rl = max(0, (nd - 1) * 5)
            rh = min(nt, (nd + 2) * 5)
            rs = np.arange(rl, rh)
            ab_r_list.append(ku + rs - c)
            ab_c_list.append(np.full_like(rs, c))
            df_r_list.append(rs)
        maps.append((cols, np.concatenate(ab_r_list), np.concatenate(ab_c_list), np.concatenate(df_r_list)))
    _COL_MAP_CACHE[key] = maps
    return maps


# ==============================================================================
# Core Self-Consistent Transonic Two-Fluid + Reflection-Driven Alfvén-Wave Solver
# ==============================================================================
def flux_tube_arrays(x_grid, f_max=7.5, R1_Rs=1.35, sigma_Rs=None, B_1AU_nT=3.1):
    """Kopp & Holzer (1976) / Chandran+2011 Eqs. (2)-(3) super-radial open flux tube."""
    sig = R1_Rs if sigma_Rs is None else sigma_Rs
    f1 = 1.0 - (f_max - 1.0) * np.exp((1.0 - R1_Rs) / sig)

    def f_exp(x):
        z = np.clip((x - R1_Rs) / sig, -50.0, 50.0)
        ez = np.exp(z)
        return (f_max * ez + f1) / (ez + 1.0)

    def dlnf_dx(x):
        z = np.clip((x - R1_Rs) / sig, -50.0, 50.0)
        ez = np.exp(z)
        f = (f_max * ez + f1) / (ez + 1.0)
        df = ((f_max - f1) * ez / (ez + 1.0)**2) / sig
        return df / f

    A_1AU = AU_RS**2 * f_exp(AU_RS)
    B_sun = (B_1AU_nT * 1.0e-9) * A_1AU
    A = x_grid**2 * f_exp(x_grid)
    dlnA_dr = (2.0 / x_grid + dlnf_dx(x_grid)) / R_SUN
    B = B_sun / A
    return A, dlnA_dr, B, B_sun


def heating_partition_vec(n, U, B, T_e, T_perp, T_par, Ew, Q_tot, L_perp, c2=0.22):
    """Chandran+2011 Eqs. (44)-(56): stochastic proton + linear KAW Landau heating partition."""
    rho = M_P * n
    T_p = np.maximum((2.0 * T_perp + T_par) / 3.0, 1.0e2)
    Te_s = np.maximum(T_e, 1.0e2)
    Tperp_s = np.maximum(T_perp, 1.0e2)

    inv_B2 = 1.0 / (B * B)
    beta_p = np.maximum(2.0 * MU_0 * n * K_B * T_p * inv_B2, 1.0e-7)
    beta_e = np.maximum(2.0 * MU_0 * n * K_B * Te_s * inv_B2, 1.0e-7)

    v_perp = np.sqrt(2.0 * K_B * Tperp_s / M_P)
    Omega_p = E_CHARGE * B / M_P
    rho_p = v_perp / Omega_p
    z_plus = np.sqrt(4.0 * np.maximum(Ew, 1.0e-40) / rho)
    dv_p = 0.5 * z_plus * (rho_p / L_perp)**0.25
    eps_p = dv_p / v_perp

    t_c = rho * dv_p**2 / np.maximum(Q_tot, 1.0e-40)
    kpar_vA = 1.0 / np.maximum(t_c, 1.0e-30)

    ge_ratio = 0.01 * np.sqrt(Te_s / (T_p * beta_p)) * (
        (1.0 + 0.17 * beta_p**1.3) / (1.0 + (2800.0 * beta_e)**(-1.25))
    )
    gp_ratio = 0.08 * (Te_s / T_p)**0.25 * (beta_p**0.7) * np.exp(-1.3 / beta_p)
    gamma_e = ge_ratio * kpar_vA
    gamma_p = gp_ratio * kpar_vA
    gamma_s = np.where(eps_p > 1.0e-4, 0.18 * eps_p * Omega_p * np.exp(-c2 / np.maximum(eps_p, 1.0e-4)), 0.0)

    gt_tc = (gamma_e + gamma_p + gamma_s) * t_c
    inv_den = 1.0 / (1.0 + gt_tc)
    Q_e = (1.0 + gamma_e * t_c) * inv_den * Q_tot
    Q_perp = (gamma_s * t_c) * inv_den * Q_tot
    Q_par = (gamma_p * t_c) * inv_den * Q_tot
    return Q_e, Q_perp, Q_par


def inst_scattering_smooth(n, B, T_perp, T_par, use_cyclotron=True):
    """Chandran+2011 Eqs. (23), (36)-(38), (70): Coulomb + cyclotron/mirror + firehose scattering."""
    T_p = np.maximum((2.0 * T_perp + T_par) / 3.0, 1.0)
    nu_pp = C_NU_PP * n / (K_B * T_p)**1.5
    beta_par = 2.0 * MU_0 * n * K_B * np.maximum(T_par, 1.0) / (B * B)
    R = np.maximum(T_perp, 1.0) / np.maximum(T_par, 1.0)
    if use_cyclotron:
        R_up = 1.0 + 0.43 * (beta_par + 0.0004)**(-0.42)  # Chandran+2011 Eq. (70)
    else:
        R_up = 1.0 + 0.77 * (beta_par + 0.016)**(-0.76)   # Chandran+2011 Eq. (36)
    R_f = np.maximum(1.0 - 1.4 / (beta_par + 0.11), 1.0e-6)  # Chandran+2011 Eq. (37)
    raw_u = 12.0 * (R - R_up) / R_up
    raw_f = 12.0 * (R_f - R) / R_f
    arg_u = np.where(raw_u > 0.0, 14.0 * np.tanh(raw_u / 14.0), np.maximum(raw_u, -40.0))
    arg_f = np.where(raw_f > 0.0, 14.0 * np.tanh(raw_f / 14.0), np.maximum(raw_f, -40.0))
    return nu_pp + NU_0_INST * (np.exp(arg_u) + np.exp(arg_f))


def nonlocal_smooth_logr(x_grid, y_arr, sigma_lnr=0.35):
    """Non-local smoothing of |dln(vA)/dr| over finite z^- propagation length (Chandran+2011 fn. 3)."""
    lnx = np.log(x_grid)
    diff = lnx[:, None] - lnx[None, :]
    W_k = np.exp(-0.5 * (diff / sigma_lnr)**2)
    dlnx = np.empty_like(lnx)
    dlnx[0] = 0.5 * (lnx[1] - lnx[0])
    dlnx[1:-1] = 0.5 * (lnx[2:] - lnx[:-2])
    dlnx[-1] = 0.5 * (lnx[-1] - lnx[-2])
    W_k *= dlnx[None, :]
    W_k /= np.sum(W_k, axis=1, keepdims=True)
    return W_k @ y_arr


def solve_wind(
    n_b_cm3=1.70e8, T_b_MK=0.80, dv_b_kms=37.0, f_max=7.5, R1_Rs=1.35, sigma_Rs=None,
    B_1AU_nT=3.1, L_perp_b_km=1200.0, c_d=0.72, c2=0.22, alpha_H=0.85,
    r_H_Rs=5.0, r_b_Rs=1.0, r_out_Rs=AU_RS, N=520,
    cap_zminus=True, use_cyclotron=True, sigma_lnr=0.35,
    Q_ext_e=None, Q_ext_perp=None, Q_ext_par=None, f_ext=None,
    W_init=None, inv_HA_init=None, freeze_inv_HA=False
):
    """
    Fully coupled, L-stable steady-state transonic 1D anisotropic two-fluid +
    reflection-driven Alfvén-wave solar wind solver via Engquist-Osher transonic
    characteristic switching + 15-color vectorized banded Newton + Sherman-Morrison.
    """
    k = 6.4
    s = np.linspace(0.0, 1.0, N)
    x = r_b_Rs + (r_out_Rs - r_b_Rs) * (np.exp(k * s) - 1.0) / (np.exp(k) - 1.0)
    x[0] = r_b_Rs
    x[-1] = r_out_Rs
    r = x * R_SUN
    dr = np.diff(r)
    dr_cv = np.empty(N)
    dr_cv[0] = 0.5 * dr[0]
    dr_cv[1:-1] = 0.5 * (dr[:-1] + dr[1:])
    dr_cv[-1] = 0.5 * dr[-1]

    A, dlnA_dr, B, B_sun = flux_tube_arrays(x, f_max=f_max, R1_Rs=R1_Rs, sigma_Rs=sigma_Rs, B_1AU_nT=B_1AU_nT)
    A_mid = 0.5 * (A[:-1] + A[1:])
    r_mid = 0.5 * (r[:-1] + r[1:])
    r_H = r_H_Rs * R_SUN
    psi = (r / r_H)**2 / (1.0 + (r / r_H)**2)
    psi_mid = (r_mid / r_H)**2 / (1.0 + (r_mid / r_H)**2)

    n_b = n_b_cm3 * 1.0e6
    T_b = T_b_MK * 1.0e6
    dv_b = dv_b_kms * 1.0e3
    Ew_b = n_b * M_P * dv_b**2
    L_perp = (L_perp_b_km * 1.0e3) * np.sqrt(A / A[0])

    U_ref = 1.0e5
    T_ref = 1.0e6
    zQ_e = np.zeros(N) if Q_ext_e is None else Q_ext_e
    zQ_perp = np.zeros(N) if Q_ext_perp is None else Q_ext_perp
    zQ_par = np.zeros(N) if Q_ext_par is None else Q_ext_par
    zf_ext = np.zeros(N) if f_ext is None else f_ext

    if W_init is not None:
        W = W_init.copy()
    else:
        U0 = 700.0e3 / (1.0 + 100.0 * (r_b_Rs / x)**2.4)
        Te0 = T_b * (1.0 + 0.9 * (1.0 - np.exp(-(x - r_b_Rs) / 0.5))) * (x / r_b_Rs)**(-0.42)
        Te0[0] = T_b
        Ew0 = Ew_b * (x / r_b_Rs)**(-3.5)
        W = np.empty(5 * N)
        W[0::5] = np.log(U0 / U_ref)
        W[1::5] = np.log(Te0 / T_ref)
        W[2::5] = np.log(Te0 / T_ref)
        W[3::5] = np.log(Te0 / T_ref)
        W[4::5] = np.log(Ew0 / Ew_b)

    def unpack(w):
        return (
            U_ref * np.exp(np.clip(w[0::5], -25.0, 10.0)),
            T_ref * np.exp(np.clip(w[1::5], -25.0, 10.0)),
            T_ref * np.exp(np.clip(w[2::5], -25.0, 10.0)),
            T_ref * np.exp(np.clip(w[3::5], -25.0, 10.0)),
            Ew_b * np.exp(np.clip(w[4::5], -120.0, 20.0)),
        )

    def deriv_c(y):
        dy = np.empty(N)
        h0 = dr[:-1]; h1 = dr[1:]
        dy[1:-1] = -h1 / (h0 * (h0 + h1)) * y[:-2] + (h1 - h0) / (h0 * h1) * y[1:-1] + h0 / (h1 * (h0 + h1)) * y[2:]
        dy[0] = (y[1] - y[0]) / dr[0]
        dy[-1] = (y[-1] - y[-2]) / dr[-1]
        return dy

    kl = ku = 9
    nt = 5 * N
    col_maps = _get_col_maps(N, ku)

    def make_res_fn(inv_HA_arr, lam_k=1.0, lam_i=1.0):
        def res(w, Mdot_override=None):
            U, Te, Tperp, Tpar, Ew = unpack(w)
            Mdot = (M_P * n_b * U[0] * A[0]) if Mdot_override is None else Mdot_override
            Mdot_n = Mdot / M_P
            n = Mdot_n / (U * A)
            rho = M_P * n
            vA = B / np.sqrt(MU_0 * rho)

            if cap_zminus:
                z_plus = np.sqrt(4.0 * Ew / rho)
                z_m_refl = L_perp * (U + vA) * inv_HA_arr
                z_m = z_m_refl * z_plus / (z_m_refl + z_plus + 1.0e-30)
                Q_tot = c_d * rho * z_m * z_plus**2 / (4.0 * L_perp)
            else:
                Q_tot = c_d * Ew * (U + vA) * inv_HA_arr

            if lam_k > 0.0:
                Qe_k, Qperp_k, Qpar_k = heating_partition_vec(n, U, B, Te, Tperp, Tpar, Ew, Q_tot, L_perp, c2=c2)
                Q_e = (1.0 - lam_k) * (0.4 * Q_tot) + lam_k * Qe_k
                Q_perp = (1.0 - lam_k) * (0.4 * Q_tot) + lam_k * Qperp_k
                Q_par = (1.0 - lam_k) * (0.2 * Q_tot) + lam_k * Qpar_k
            else:
                Q_e = 0.4 * Q_tot
                Q_perp = 0.4 * Q_tot
                Q_par = 0.2 * Q_tot

            Q_e_tot = Q_e + zQ_e
            Q_perp_tot = Q_perp + zQ_perp
            Q_par_tot = Q_par + zQ_par

            Tp_m = (2.0 * Tperp + Tpar) / 3.0
            nu_pe = C_NU_PE * n / (K_B * Te)**1.5
            nu_pp = C_NU_PP * n / (K_B * np.maximum(Tp_m, 1.0))**1.5
            if lam_i > 0.0:
                nu_all = inst_scattering_smooth(n, B, Tperp, Tpar, use_cyclotron=use_cyclotron)
                nu_p = nu_pp + lam_i * (nu_all - nu_pp)
            else:
                nu_p = nu_pp

            S_perp = Q_perp_tot + (1.0 / 3.0) * nu_p * n * K_B * (Tpar - Tperp) + 2.0 * nu_pe * n * K_B * (Te - Tperp)
            S_par = Q_par_tot + (1.0 / 3.0) * nu_p * n * K_B * (Tperp - Tpar) + nu_pe * n * K_B * (Te - Tpar)
            S_ec = 3.0 * nu_pe * n * K_B * (Tp_m - Te)

            out = np.zeros(nt)
            c_e2 = K_B * Te / M_P
            c_par2 = 3.0 * K_B * Tpar / M_P
            c_w2 = ((3.0 * U + vA) / (2.0 * (U + vA))) * (0.5 * Ew / rho)
            c_eff2 = c_e2 + c_par2 + c_w2
            c_A2 = c_e2 + K_B * Tperp / M_P + c_w2

            RHS = (
                c_A2 * dlnA_dr
                - GM_SUN / r**2
                - (K_B / M_P) * deriv_c(Te)
                - 2.0 * S_par / (rho * U)
                + Q_tot / (2.0 * rho * (U + vA))
                + zf_ext / rho
            )
            al = U**2 - c_eff2
            dfwd = np.empty(N); dfwd[:-1] = (w[5::5] - w[:-5:5]) / dr; dfwd[-1] = dfwd[-2]
            dbwd = np.empty(N); dbwd[1:] = (w[5::5] - w[:-5:5]) / dr; dbwd[0] = dbwd[1]
            sq = np.sqrt(al**2 + (1.0e-3 * c_eff2)**2)
            out[0::5] = (0.5 * (al + sq) * dbwd + 0.5 * (al - sq) * dfwd - RHS) / (c_eff2 / r)

            out[1] = w[1] - np.log(T_b / T_ref)
            Te_m = 0.5 * (Te[:-1] + Te[1:])
            dTe_m = (Te[1:] - Te[:-1]) / dr
            Aq_m = -A_mid * (1.0 - psi_mid) * KAPPA_E0 * (Te_m**2.5) * dTe_m + psi_mid * 1.5 * alpha_H * Mdot_n * K_B * Te[:-1]
            lnn = np.log(n)
            dlnn_b = (lnn[1:] - lnn[:-1]) / dr
            e_sc = Mdot_n * K_B * Te / r
            out[6:-5:5] = (
                1.5 * Mdot_n * K_B * dTe_m[:-1]
                - Mdot_n * K_B * Te[1:-1] * dlnn_b[:-1]
                + (Aq_m[1:] - Aq_m[:-1]) / dr_cv[1:-1]
                - A[1:-1] * (Q_e_tot[1:-1] + S_ec[1:-1])
            ) / e_sc[1:-1]
            Aq_N = psi[-1] * 1.5 * alpha_H * Mdot_n * K_B * Te[-1] - A[-1] * (1.0 - psi[-1]) * KAPPA_E0 * (Te[-1]**2.5) * dTe_m[-1]
            out[5 * (N - 1) + 1] = (
                1.5 * Mdot_n * K_B * dTe_m[-1]
                - Mdot_n * K_B * Te[-1] * dlnn_b[-1]
                + (Aq_N - Aq_m[-1]) / dr_cv[-1]
                - A[-1] * (Q_e_tot[-1] + S_ec[-1])
            ) / e_sc[-1]

            out[2] = w[2] - np.log(T_b / T_ref)
            out[7::5] = (Mdot_n * K_B * ((Tperp[1:] - Tperp[:-1]) / dr + Tperp[1:] * dlnA_dr[1:]) - A[1:] * S_perp[1:]) / (Mdot_n * K_B * Tperp[1:] / r[1:])

            out[3] = w[3] - np.log(T_b / T_ref)
            dlnU_s = (w[5::5] - w[:-5:5]) / dr
            out[8::5] = (Mdot_n * K_B * (0.5 * (Tpar[1:] - Tpar[:-1]) / dr + Tpar[1:] * dlnU_s) - A[1:] * S_par[1:]) / (Mdot_n * K_B * Tpar[1:] / r[1:])

            out[4] = w[4]
            Fw = A * (U + vA) * Ew
            AU = A * U
            out[9::5] = ((Fw[1:] - Fw[:-1]) / dr + 0.5 * Ew[1:] * (AU[1:] - AU[:-1]) / dr + A[1:] * Q_tot[1:]) / (Fw[1:] / r[1:])
            return out
        return res

    def solve_inner(W_in, inv_HA_arr, lam_k=1.0, lam_i=1.0, max_it=20, tol=1.0e-10):
        res_fn = make_res_fn(inv_HA_arr, lam_k=lam_k, lam_i=lam_i)
        Wc = W_in.copy()
        for it in range(max_it):
            f0 = res_fn(Wc)
            mf = float(np.max(np.abs(f0)))
            nrm = float(np.linalg.norm(f0) / np.sqrt(nt))
            if mf < tol:
                return Wc, mf, it
            M0 = M_P * n_b * U_ref * np.exp(Wc[0]) * A[0]
            ab = np.zeros((kl + ku + 1, nt))
            eps = 1.0e-7
            for cols, ab_r, ab_c, df_r in col_maps:
                wp = Wc.copy()
                wp[cols] += eps
                df = (res_fn(wp, M0) - f0) / eps
                ab[ab_r, ab_c] = df[df_r]
            uc = (res_fn(Wc, M0 * np.exp(eps)) - f0) / eps
            ZY = solve_banded((kl, ku), ab, np.column_stack([-f0, uc]))
            dW = ZY[:, 0] - (ZY[0, 0] / (1.0 + ZY[0, 1])) * ZY[:, 1]
            step = min(1.0, 1.0 / max(float(np.max(np.abs(dW))), 1.0e-12))
            for _ in range(14):
                Wn = Wc + step * dW
                fn = res_fn(Wn)
                fn_nrm = float(np.linalg.norm(fn) / np.sqrt(nt))
                if np.isfinite(fn_nrm) and fn_nrm < (1.0 - 1.0e-4 * step) * nrm:
                    Wc = Wn
                    break
                step *= 0.5
            else:
                Wc = Wc + step * dW
        return Wc, mf, max_it

    if inv_HA_init is not None and W_init is not None:
        inv_HA = inv_HA_init.copy()
        if freeze_inv_HA:
            W, mf, _ = solve_inner(W, inv_HA, lam_k=1.0, lam_i=1.0, max_it=35, tol=1.0e-10)
            rel_HA = 0.0
        else:
            rel_HA = 1.0
            for _ in range(20):
                W, mf, _ = solve_inner(W, inv_HA, lam_k=1.0, lam_i=1.0, max_it=15, tol=1.0e-10)
                U, Te, Tperp, Tpar, Ew = unpack(W)
                Mdn = n_b * U[0] * A[0]; n = Mdn / (U * A); vA = B / np.sqrt(MU_0 * M_P * n)
                inv_new = nonlocal_smooth_logr(x, np.abs(deriv_c(np.log(vA))), sigma_lnr=sigma_lnr)
                rel_HA = float(np.max(np.abs(inv_new - inv_HA) / (inv_new + 1.0e-12)))
                inv_HA = 0.45 * inv_HA + 0.55 * inv_new
                if rel_HA < 1.0e-6 and mf < 1.0e-9:
                    break
    else:
        inv_HA = 1.0 / (1.2 * r)
        W, mf, _ = solve_inner(W, inv_HA, lam_k=0.0, lam_i=1.0, max_it=20, tol=1.0e-9)
        rel_HA = 1.0
        for sw in range(30):
            U, Te, Tperp, Tpar, Ew = unpack(W)
            Mdn = n_b * U[0] * A[0]; n = Mdn / (U * A); vA = B / np.sqrt(MU_0 * M_P * n)
            inv_new = nonlocal_smooth_logr(x, np.abs(deriv_c(np.log(vA))), sigma_lnr=sigma_lnr)
            lam_k = min(1.0, 0.35 * (sw + 1))
            relax = 0.45 if sw < 8 else 0.60
            rel_HA = float(np.max(np.abs(inv_new - inv_HA) / (inv_new + 1.0e-12)))
            inv_HA = (1.0 - relax) * inv_HA + relax * inv_new
            W, mf, _ = solve_inner(W, inv_HA, lam_k=lam_k, lam_i=1.0, max_it=18, tol=1.0e-10 if sw > 4 else 1.0e-7)
            if lam_k == 1.0 and rel_HA < 1.0e-6 and mf < 1.0e-9:
                break

    U, Te, Tperp, Tpar, Ew = unpack(W)
    Mdot = M_P * n_b * U[0] * A[0]
    Mdot_n = Mdot / M_P
    n = Mdot_n / (U * A)
    rho = M_P * n
    vA = B / np.sqrt(MU_0 * rho)

    if cap_zminus:
        z_plus = np.sqrt(4.0 * Ew / rho)
        z_m_refl = L_perp * (U + vA) * inv_HA
        z_m = z_m_refl * z_plus / (z_m_refl + z_plus + 1.0e-30)
        Q_tot = c_d * rho * z_m * z_plus**2 / (4.0 * L_perp)
    else:
        Q_tot = c_d * Ew * (U + vA) * inv_HA

    Q_e, Q_perp, Q_par = heating_partition_vec(n, U, B, Te, Tperp, Tpar, Ew, Q_tot, L_perp, c2=c2)
    dTe_dr = deriv_c(Te)
    q_e = -(1.0 - psi) * KAPPA_E0 * (Te**2.5) * dTe_dr + psi * 1.5 * alpha_H * n * K_B * Te * U

    P_K = A * 0.5 * rho * U**3
    P_G = -A * rho * U * GM_SUN / r
    P_H = A * U * n * K_B * (2.5 * Te + Tperp + 1.5 * Tpar)
    P_q = A * q_e
    P_AW = A * (1.5 * U + vA) * Ew
    P_tot = P_K + P_G + P_H + P_q + P_AW
    P_scale = max(float(np.abs(P_AW[0])), float(np.abs(P_q[0])), float(np.abs(P_G[0])))
    dP_rel = float((np.max(P_tot[4:-2]) - np.min(P_tot[4:-2])) / P_scale)

    c_eff = np.sqrt(K_B * (Te + 3.0 * Tpar) / M_P + ((3.0 * U + vA) / (2.0 * (U + vA))) * 0.5 * Ew / rho)
    rc_roots = [float(rt) for rt in CubicSpline(x, U - c_eff).roots() if r_b_Rs < rt < r_out_Rs]
    ra_roots = [float(rt) for rt in CubicSpline(x, U - vA).roots() if r_b_Rs < rt < r_out_Rs]
    r_c_Rs = rc_roots[0] if rc_roots else float('nan')
    r_A_Rs = ra_roots[0] if ra_roots else float('nan')
    r_m_Rs = float(x[int(np.argmax(Te[:N // 2]))])

    p_e = n * K_B * Te
    p_par = n * K_B * Tpar
    p_perp = n * K_B * Tperp
    p_w = 0.5 * Ew
    a_amb = -deriv_c(p_e) / rho
    a_ppar = -deriv_c(p_par) / rho
    a_mir = (p_perp - p_par) / rho * dlnA_dr
    a_pond = -deriv_c(p_w) / rho
    w_pond = U * (-deriv_c(p_w))

    return dict(
        x=x, r=r, A=A, dlnA_dr=dlnA_dr, B=B, U=U, n=n, rho=rho, vA=vA,
        Te=Te, Tperp=Tperp, Tpar=Tpar, Tp=(2.0 * Tperp + Tpar) / 3.0, Ew=Ew, q_e=q_e,
        Q_tot=Q_tot, Q_e=Q_e, Q_perp=Q_perp, Q_par=Q_par, w_pond=w_pond,
        a_amb=a_amb, a_ppar=a_ppar, a_mir=a_mir, a_pond=a_pond,
        Mdot=Mdot, W=W, inv_HA=inv_HA, r_m_Rs=r_m_Rs, r_c_Rs=r_c_Rs, r_A_Rs=r_A_Rs,
        P_K=P_K, P_G=P_G, P_H=P_H, P_q=P_q, P_AW=P_AW, P_tot=P_tot, dP_rel=dP_rel,
        max_res=mf, rel_HA=rel_HA, c_eff=c_eff,
    )


def int_z(r, arr, r1, r2):
    return float(CubicSpline(r, arr).integrate(r1, r2))


def quick_metrics(sol):
    x = sol['x']; r = sol['r']; A = sol['A']; Mdot = sol['Mdot']
    sp_U = CubicSpline(x, sol['U'])
    sp_Tp = CubicSpline(x, sol['Tp'])
    sp_n = CubicSpline(x, sol['n'])
    sp_Pq = CubicSpline(r, sol['P_q'])
    r0, r1 = r[0], r[-1]; P0 = sol['P_AW'][0]
    H_tot = int_z(r, A * sol['Q_tot'], r0, r1)
    W_tot = int_z(r, A * sol['w_pond'], r0, r1)
    W_amb = int_z(r, sol['a_amb'], r0, r1) * EV_PER_JKG
    W_par = int_z(r, sol['a_ppar'], r0, r1) * EV_PER_JKG
    W_mir = int_z(r, sol['a_mir'], r0, r1) * EV_PER_JKG
    W_pnd = int_z(r, sol['a_pond'], r0, r1) * EV_PER_JKG
    sumW = W_amb + W_par + W_mir + W_pnd
    H_rv = int_z(r, A * sol['Q_tot'], 13.3 * R_SUN, 127.7 * R_SUN)
    W_rv = int_z(r, A * sol['w_pond'], 13.3 * R_SUN, 127.7 * R_SUN)
    hw_roots = [float(rt) for rt in CubicSpline(x, sol['w_pond'] - sol['Q_tot']).roots() if sol['r_c_Rs'] < rt < x[-1]]
    eps_q_2Rs = (float(sp_Pq(2.0 * R_SUN)) / Mdot) * EV_PER_JKG
    gam_p = float(1.0 + np.log(sp_Tp(AU_RS) / sp_Tp(10.0)) / np.log(sp_n(AU_RS) / sp_n(10.0)))
    return dict(
        U1AU=sol['U'][-1] / 1e3, u13=float(sp_U(13.3)) / 1e3, u128=float(sp_U(127.7)) / 1e3,
        rc=sol['r_c_Rs'], rA=sol['r_A_Rs'], rm=sol['r_m_Rs'],
        rhw=hw_roots[0] if hw_roots else float('nan'),
        chiH=100.0 * H_tot / P0, chiW=100.0 * W_tot / P0,
        amb=100.0 * W_amb / sumW, par=100.0 * W_par / sumW,
        mir=100.0 * W_mir / sumW, pnd=100.0 * W_pnd / sumW,
        rvH=100.0 * H_rv / (H_rv + W_rv), rvW=100.0 * W_rv / (H_rv + W_rv),
        n1AU=sol['n'][-1] / 1e6, Te_max=float(np.max(sol['Te'])) / 1e6,
        Tp10=float(sp_Tp(10.0)) / 1e6, gam_p=gam_p, eps_q_2Rs=eps_q_2Rs,
    )


def summarize_model(sol, label):
    x = sol['x']; r = sol['r']; A = sol['A']; Mdot = sol['Mdot']
    sp_U = CubicSpline(x, sol['U'])
    sp_n = CubicSpline(x, sol['n'])
    sp_Te = CubicSpline(x, sol['Te'])
    sp_Tp = CubicSpline(x, sol['Tp'])
    sp_PK = CubicSpline(r, sol['P_K'])
    sp_PG = CubicSpline(r, sol['P_G'])
    sp_PH = CubicSpline(r, sol['P_H'])
    sp_Pq = CubicSpline(r, sol['P_q'])
    sp_PAW = CubicSpline(r, sol['P_AW'])

    hw_roots = [float(rt) for rt in CubicSpline(x, sol['w_pond'] - sol['Q_tot']).roots() if sol['r_c_Rs'] < rt < x[-1]]
    r_hw = hw_roots[0] if hw_roots else float('nan')

    gam_p_10 = float(1.0 + np.log(sp_Tp(AU_RS) / sp_Tp(10.0)) / np.log(sp_n(AU_RS) / sp_n(10.0)))
    gam_e_10 = float(1.0 + np.log(sp_Te(AU_RS) / sp_Te(10.0)) / np.log(sp_n(AU_RS) / sp_n(10.0)))
    gam_p_13 = float(1.0 + np.log(sp_Tp(127.7) / sp_Tp(13.3)) / np.log(sp_n(127.7) / sp_n(13.3)))

    print(f"\n================ {label} ================")
    print(f"  Convergence: max_res={sol['max_res']:.2e}, rel_HA={sol['rel_HA']:.2e}, dP_rel={sol['dP_rel']:.3e}")
    print(f"  Critical radii: r_m={sol['r_m_Rs']:.2f} Rs, r_c={sol['r_c_Rs']:.2f} Rs, r_hw={r_hw:.2f} Rs, r_A={sol['r_A_Rs']:.2f} Rs")
    print(f"  Speeds (km/s): U(rb)={sol['U'][0]/1e3:.2f}, U(4)={float(sp_U(4))/1e3:.1f}, U(10)={float(sp_U(10))/1e3:.1f}, "
          f"U(r_A)={float(sp_U(sol['r_A_Rs']))/1e3:.1f}, U(60)={float(sp_U(60))/1e3:.1f}, U(215)={sol['U'][-1]/1e3:.1f}")
    print(f"  Densities (cm^-3): n(10)={float(sp_n(10))/1e6:.0f}, n(215)={sol['n'][-1]/1e6:.2f} | "
          f"B(rb)={sol['B'][0]*1e4:.1f} G, B(215)={sol['B'][-1]*1e9:.2f} nT")
    print(f"  Temps (MK): Te_max={np.max(sol['Te'])/1e6:.2f}, Te(10)={float(sp_Te(10))/1e6:.2f}, Te(215)={sol['Te'][-1]/1e6:.2f} | "
          f"Tp(4)={float(sp_Tp(4))/1e6:.2f}, Tp(10)={float(sp_Tp(10))/1e6:.2f}, Tp(215)={sol['Tp'][-1]/1e6:.2f}")
    print(f"  Polytropic indices: [10->215 Rs] gamma_p={gam_p_10:.3f}, gamma_e={gam_e_10:.3f} | [13.3->127.7 Rs] gamma_p={gam_p_13:.3f}")
    print(f"  Luminosity (W/m^2 at 1 Rs): P_AW(rb)={sol['P_AW'][0]:.1f}, P_q(rb)={sol['P_q'][0]:.1f}, "
          f"P_tot(rb)={sol['P_tot'][0]:.1f} -> P_tot(1AU)={sol['P_tot'][-1]:.1f}")

    zones = [
        ("Zone I  [r_b, r_c]", x[0], sol['r_c_Rs']),
        ("Zone II [r_c, r_A]", sol['r_c_Rs'], sol['r_A_Rs']),
        ("Zone III [r_A, 60]", sol['r_A_Rs'], 60.0),
        ("Zone IV [60, 215]", 60.0, x[-1]),
        ("TOTAL   [r_b, 215]", x[0], x[-1]),
    ]
    P0 = sol['P_AW'][0]
    print("\n  [A] 4-Zone Energy Flux Transfer (W/m^2 at 1 Rs; chi_H, chi_W as % of P_AW,base):")
    print(f"  {'Zone':20s} {'dP_K':>6s} {'dP_G':>6s} {'dP_H':>6s} {'dP_q':>6s} {'-dPAW':>6s} | {'H_tot':>6s} {'W_pnd':>6s} {'chiH%':>6s} {'chiW%':>6s} | {'He%':>5s} {'Hpp%':>5s}")
    stats = {}
    for lbl, x1, x2 in zones:
        r1, r2 = x1 * R_SUN, x2 * R_SUN
        dPK = float(sp_PK(r2) - sp_PK(r1))
        dPG = float(sp_PG(r2) - sp_PG(r1))
        dPH = float(sp_PH(r2) - sp_PH(r1))
        dPq = float(sp_Pq(r2) - sp_Pq(r1))
        mdPAW = -float(sp_PAW(r2) - sp_PAW(r1))
        H_tot = int_z(r, A * sol['Q_tot'], r1, r2)
        H_e = int_z(r, A * sol['Q_e'], r1, r2)
        H_pp = int_z(r, A * sol['Q_perp'], r1, r2)
        W_p = int_z(r, A * sol['w_pond'], r1, r2)
        stats[lbl] = dict(dPK=dPK, dPG=dPG, dPH=dPH, dPq=dPq, mdPAW=mdPAW, H=H_tot, W=W_p, He=H_e, Hpp=H_pp)
        print(f"  {lbl:20s} {dPK:6.1f} {dPG:6.1f} {dPH:6.1f} {dPq:6.1f} {mdPAW:6.1f} | "
              f"{H_tot:6.1f} {W_p:6.1f} {100*H_tot/P0:6.1f} {100*W_p/P0:6.1f} | "
              f"{100*H_e/max(H_tot,1e-9):5.1f} {100*H_pp/max(H_tot,1e-9):5.1f}")

    print("\n  [B] 4-Zone Momentum Impulse / Work Decomposition (Theorem 1, eV/proton & % of sumW):")
    print(f"  {'Zone':20s} {'dE_K':>6s} {'dE_G':>6s} {'dE_M':>6s} | {'W_amb':>6s} {'W_par':>6s} {'W_mir':>6s} {'W_pnd':>6s} | {'err%':>5s} {'1L_err%':>7s} | {'%amb':>5s} {'%par':>5s} {'%mir':>5s} {'%pnd':>5s}")
    for lbl, x1, x2 in zones:
        r1, r2 = x1 * R_SUN, x2 * R_SUN
        st = stats[lbl]
        dEK = (st['dPK'] / Mdot) * EV_PER_JKG
        dEG = (st['dPG'] / Mdot) * EV_PER_JKG
        dEM = dEK + dEG
        W_amb = int_z(r, sol['a_amb'], r1, r2) * EV_PER_JKG
        W_par = int_z(r, sol['a_ppar'], r1, r2) * EV_PER_JKG
        W_mir = int_z(r, sol['a_mir'], r1, r2) * EV_PER_JKG
        W_pnd = int_z(r, sol['a_pond'], r1, r2) * EV_PER_JKG
        sumW = W_amb + W_par + W_mir + W_pnd
        err_pct = 100.0 * abs(sumW - dEM) / max(abs(dEM), 1.0)
        W_th = W_amb + W_par + W_mir
        W_th_1st = ((-st['dPH'] - st['dPq'] + st['H']) / Mdot) * EV_PER_JKG
        err_1L = 100.0 * abs(W_th - W_th_1st) / max(abs(W_th_1st), 1.0)
        st.update(dEK=dEK, dEG=dEG, dEM=dEM, W_amb=W_amb, W_par=W_par, W_mir=W_mir, W_pnd=W_pnd, sumW=sumW, err_pct=err_pct, err_1L=err_1L)
        print(f"  {lbl:20s} {dEK:6.0f} {dEG:6.0f} {dEM:6.0f} | "
              f"{W_amb:6.0f} {W_par:6.0f} {W_mir:6.0f} {W_pnd:6.0f} | {err_pct:5.2f} {err_1L:7.2f} | "
              f"{100*W_amb/sumW:5.1f} {100*W_par/sumW:5.1f} {100*W_mir/sumW:5.1f} {100*W_pnd/sumW:5.1f}")

    W_res_tension = int_z(r, (-0.10 * sol['Ew'] / sol['rho']) * sol['dlnA_dr'], r[0], r[-1]) * EV_PER_JKG
    W_res_pw_boost = 0.10 * stats["TOTAL   [r_b, 215]"]['W_pnd']
    W_res_net = W_res_pw_boost + W_res_tension
    print(f"  Residual-energy (sigma_R=-0.10) perturbative check: pw_boost={W_res_pw_boost:+.0f}, tension={W_res_tension:+.0f}, net={W_res_net:+.0f} eV/p ({100*W_res_net/stats['TOTAL   [r_b, 215]']['sumW']:+.1f}% of total work)")

    r1_rv, r2_rv = 13.3 * R_SUN, 127.7 * R_SUN
    H_rv = int_z(r, A * sol['Q_tot'], r1_rv, r2_rv)
    W_rv = int_z(r, A * sol['w_pond'], r1_rv, r2_rv)
    u13 = float(sp_U(13.3)) / 1e3
    u128 = float(sp_U(127.7)) / 1e3
    print(f"  Rivera+2024 interval [13.3->127.7 Rs]: U={u13:.1f}->{u128:.1f} km/s | "
          f"Wave H/(H+W)={100*H_rv/(H_rv+W_rv):.1f}%, W/(H+W)={100*W_rv/(H_rv+W_rv):.1f}%")
    return stats, r_hw, gam_p_10, gam_e_10, gam_p_13, u13, u128, H_rv / (H_rv + W_rv), W_rv / (H_rv + W_rv)


def main():
    t_start = time.time()
    print("=" * 88)
    print("PC-000754 VERIFICATION SUITE (REVISION 1): FAST SOLAR WIND ENERGY & MOMENTUM BUDGET")
    print("=" * 88)

    # ==========================================================================
    # PART 1: Self-Consistent Transonic Models PCH & ECH + Theorem 1 + Closure Spreads
    # ==========================================================================
    kw_pch = dict(
        n_b_cm3=1.70e8, T_b_MK=0.80, dv_b_kms=37.0, f_max=7.5, R1_Rs=1.35,
        B_1AU_nT=3.1, L_perp_b_km=1200.0, c_d=0.72, c2=0.22, alpha_H=0.85,
        r_b_Rs=1.0, N=520, cap_zminus=True, use_cyclotron=True, sigma_lnr=0.35,
    )
    sol_pch = solve_wind(**kw_pch)
    st_pch, rhw_pch, gp_pch, ge_pch, gp13_pch, *_ = summarize_model(sol_pch, "PART 1A: MODEL PCH (Polar Coronal Hole Fast Wind)")
    m_pch520 = quick_metrics(sol_pch)
    print(f"  PCH electron conduction at 2.0 Rs: eps_q(2.0 Rs)={m_pch520['eps_q_2Rs']:.1f} eV/p, "
          f"Te(r_m=1.46)={float(CubicSpline(sol_pch['x'], sol_pch['Te'])(1.46))/1e6:.3f} MK -> Te(2.0)={float(CubicSpline(sol_pch['x'], sol_pch['Te'])(2.0))/1e6:.3f} MK")

    assert sol_pch['max_res'] < 1.0e-9
    assert sol_pch['dP_rel'] < 5.0e-3
    assert 750.0 < sol_pch['U'][-1] / 1e3 < 775.0
    assert st_pch["TOTAL   [r_b, 215]"]['err_pct'] < 1.0
    assert st_pch["TOTAL   [r_b, 215]"]['err_1L'] < 1.0
    assert 1.30 < gp_pch < 1.40
    assert 170.0 < m_pch520['eps_q_2Rs'] < 200.0

    # Grid convergence check N=260 -> N=520
    kw_pch_260 = dict(kw_pch); kw_pch_260['N'] = 260
    sol_pch_260 = solve_wind(**kw_pch_260)
    du_grid = 100.0 * abs(sol_pch['U'][-1] - sol_pch_260['U'][-1]) / sol_pch['U'][-1]
    print(f"\n  [Grid Convergence N=260 -> N=520]: U(1AU)={sol_pch_260['U'][-1]/1e3:.2f} -> {sol_pch['U'][-1]/1e3:.2f} km/s "
          f"(diff={du_grid:.2f}%), r_c={sol_pch_260['r_c_Rs']:.3f} -> {sol_pch['r_c_Rs']:.3f} Rs, "
          f"dP_rel={sol_pch_260['dP_rel']:.2e} -> {sol_pch['dP_rel']:.2e}")
    assert sol_pch['dP_rel'] < 0.70 * sol_pch_260['dP_rel']
    assert du_grid < 1.5

    # Model ECH (Equatorial Coronal Hole / Rivera+2024 Benchmark)
    kw_ech = dict(
        n_b_cm3=3.0e8, T_b_MK=1.22, dv_b_kms=16.5, f_max=11.0, R1_Rs=1.60,
        B_1AU_nT=2.0, L_perp_b_km=1200.0, c_d=1.00, c2=0.25, alpha_H=0.85,
        r_b_Rs=1.05, N=520, cap_zminus=True, use_cyclotron=True, sigma_lnr=0.35,
    )
    sol_ech = solve_wind(**kw_ech)
    st_ech, rhw_ech, gp_ech, ge_ech, gp13_ech, u13_ech, u128_ech, fH_rv, fW_rv = summarize_model(
        sol_ech, "PART 1B: MODEL ECH (Equatorial Coronal Hole / Rivera+2024 Benchmark)"
    )
    assert sol_ech['max_res'] < 1.0e-9
    assert sol_ech['dP_rel'] < 5.0e-3
    assert 370.0 < u13_ech < 405.0 and 510.0 < u128_ech < 555.0
    assert st_ech["TOTAL   [r_b, 215]"]['err_pct'] < 1.0

    # ==========================================================================
    # PART 1C: Closure-Constant & Unified-Closure Sensitivity Spreads (Reviewer Point 1)
    # ==========================================================================
    print("\n================ PART 1C: CLOSURE SENSITIVITY & UNIFIED-CLOSURE SPREADS (POINT 1) ================")
    # 1C-i: PCH retuning c_d to keep U(1AU) fixed at 762.5 km/s (N=520) across c2 = 0.17, 0.22, 0.34
    print("  [1C-i] PCH N=520 retuned c_d (holding U(1AU)=762.5 km/s) across c2 in [0.17, 0.34]:")
    U_pch520_tgt = sol_pch['U'][-1] / 1e3
    pch520_sweep = {}
    for c2_val, cd_val in [(0.17, 0.773), (0.22, 0.720), (0.34, 0.599)]:
        if c2_val == 0.22:
            s = sol_pch
        else:
            s = solve_wind(**dict(kw_pch, c_d=cd_val, c2=c2_val))
        assert s['max_res'] < 1.0e-9
        m = quick_metrics(s)
        assert abs(m['U1AU'] - U_pch520_tgt) < 0.5, f"N=520 retune drift: {m['U1AU']} vs {U_pch520_tgt}"
        pch520_sweep[c2_val] = m
        print(f"    c2={c2_val:.2f}, c_d={cd_val:.3f}: U1AU={m['U1AU']:.1f}, rc={m['rc']:.2f}, rA={m['rA']:.2f}, rhw={m['rhw']:.2f} | "
              f"chiH={m['chiH']:.1f}%, chiW={m['chiW']:.1f}% | amb={m['amb']:.1f}%, par={m['par']:.1f}%, mir={m['mir']:.1f}%, pnd={m['pnd']:.1f}%")
    # Assert exact reproduction of reviewer's mirror (20% -> 12%) & ambipolar (26% -> 33%) shifts
    assert 19.5 < pch520_sweep[0.17]['mir'] < 21.0 and 11.5 < pch520_sweep[0.34]['mir'] < 12.8
    assert 25.0 < pch520_sweep[0.17]['amb'] < 26.8 and 32.2 < pch520_sweep[0.34]['amb'] < 33.8

    # 1C-ii: Full PCH closure sensitivity ensemble at N=300 (retuning c_d to keep U(1AU)=768.4 km/s)
    kw_pch300 = dict(kw_pch); kw_pch300['N'] = 300
    sol_pch300 = solve_wind(**kw_pch300)
    U_pch300_tgt = sol_pch300['U'][-1] / 1e3
    print(f"\n  [1C-ii] Full PCH N=300 closure sensitivity ensemble (retuned to U(1AU)={U_pch300_tgt:.1f} km/s):")
    print(f"  {'Case':42s} {'c_d':>5s} {'U1AU':>6s} {'r_hw':>5s} | {'chiH%':>5s} {'chiW%':>5s} | {'amb%':>5s} {'par%':>5s} {'mir%':>5s} {'pnd%':>5s} {'n1AU':>5s}")
    pch_cases = [
        ("c2=0.15 (Chandran 2010b O5+)", dict(c2=0.15), 0.732),
        ("c2=0.17 (Chandran+2011 T1)", dict(c2=0.17), 0.769),
        ("c2=0.22 (PCH fiducial)", dict(c2=0.22), 0.720),
        ("c2=0.28 (mid)", dict(c2=0.28), 0.654),
        ("c2=0.34 (Chandran 2010a random-phase)", dict(c2=0.34), 0.601),
        ("c2=0.17, alpha_H=0.75 (Chandran+11 T1)", dict(c2=0.17, alpha_H=0.75), 0.768),
        ("alpha_H=0.50 (unretuned c_d=0.72)", dict(alpha_H=0.50), 0.720),
        ("alpha_H=1.05 (unretuned c_d=0.72)", dict(alpha_H=1.05), 0.720),
        ("sigma_lnr=0.20 (retuned c_d)", dict(sigma_lnr=0.20), 0.786),
        ("sigma_lnr=0.50 (retuned c_d)", dict(sigma_lnr=0.50), 0.710),
        ("cap_zminus=False (retuned c_d)", dict(cap_zminus=False), 0.702),
        ("use_cyclotron=False / mirror R_m (retuned)", dict(use_cyclotron=False), 0.723),
    ]
    pch_ens = {}
    for lbl, extra, cd_val in pch_cases:
        if lbl == "c2=0.22 (PCH fiducial)":
            s = sol_pch300
        else:
            s = solve_wind(**dict(kw_pch300, **extra, c_d=cd_val))
        assert s['max_res'] < 1.0e-9
        m = quick_metrics(s)
        if "unretuned" not in lbl:
            assert abs(m['U1AU'] - U_pch300_tgt) < 1.0, f"Retuned case {lbl} drifted: {m['U1AU']} vs {U_pch300_tgt}"
        pch_ens[lbl] = m
        print(f"  {lbl:42s} {cd_val:5.3f} {m['U1AU']:6.1f} {m['rhw']:5.2f} | "
              f"{m['chiH']:5.1f} {m['chiW']:5.1f} | {m['amb']:5.1f} {m['par']:5.1f} {m['mir']:5.1f} {m['pnd']:5.1f} {m['n1AU']:5.2f}")

    # Assert mirror-vs-cyclotron proton sum conservation
    p_tot_cyc = pch_ens["c2=0.22 (PCH fiducial)"]['par'] + pch_ens["c2=0.22 (PCH fiducial)"]['mir']
    p_tot_mir = pch_ens["use_cyclotron=False / mirror R_m (retuned)"]['par'] + pch_ens["use_cyclotron=False / mirror R_m (retuned)"]['mir']
    assert abs(p_tot_cyc - p_tot_mir) < 0.3, f"Total proton work should stay conserved: {p_tot_cyc} vs {p_tot_mir}"
    # Assert alpha_H insensitivity (< 0.6 percentage points on all shares)
    for k_sh in ['amb', 'par', 'mir', 'pnd', 'chiH', 'chiW']:
        assert abs(pch_ens["alpha_H=0.50 (unretuned c_d=0.72)"][k_sh] - pch_ens["alpha_H=1.05 (unretuned c_d=0.72)"][k_sh]) < 0.7

    # Unretuned sigma_lnr=0.10 check (illustrating why non-local smoothing is needed at the v_A peak)
    sol_sig010 = solve_wind(**dict(kw_pch300, sigma_lnr=0.10))
    m_sig010 = quick_metrics(sol_sig010)
    print(f"  [Unretuned near-local sigma_lnr=0.10]: U1AU={m_sig010['U1AU']:.1f} km/s, n1AU={m_sig010['n1AU']:.2f} cm^-3 "
          f"(demonstrates v_A-peak heating dip when |dln(v_A)/dr|->0 locally)")

    # 1C-iii: ECH closure sensitivity & unified-closure comparison (Reviewer Check 1b)
    print("\n  [1C-iii] ECH closure sensitivity & unified-closure test (Rivera+2024 interval [13.3, 127.7] Rs):")
    print(f"  {'Case':48s} {'U13->128':>11s} {'rvH/W%':>10s} | {'chiH/W%':>10s} | {'amb/par/mir/pnd%':>22s}")
    ech_cases = [
        ("ECH original (c_d=1.00, c2=0.25, aH=0.85, N=520)", dict(N=520)),
        ("ECH w/ PCH closure (c_d=0.72, c2=0.22, N=520)", dict(c_d=0.72, c2=0.22, N=520)),
        ("ECH w/ Chandran+11 T1 (c_d=0.75, c2=0.17, aH=0.75, N=520)", dict(c_d=0.75, c2=0.17, alpha_H=0.75, N=520)),
        ("ECH unified PCH closure + stream retune (nb=5e8, dv=13.5, N=520)", dict(c_d=0.72, c2=0.22, n_b_cm3=5.0e8, dv_b_kms=13.5, N=520)),
        ("ECH unified C11 T1 + stream retune (dv=14.23, N=300)", dict(c_d=0.75, c2=0.17, alpha_H=0.75, dv_b_kms=14.23, N=300)),
        ("ECH mid closure (c_d=0.85, c2=0.22, dv=11.02, N=300)", dict(c_d=0.85, c2=0.22, dv_b_kms=11.02, N=300)),
    ]
    ech_res = {}
    for lbl, extra in ech_cases:
        s = sol_ech if lbl.startswith("ECH original") else solve_wind(**dict(kw_ech, **extra))
        assert s['max_res'] < 1.0e-9
        m = quick_metrics(s)
        ech_res[lbl] = m
        print(f"  {lbl:48s} {m['u13']:5.1f}->{m['u128']:5.1f} {m['rvH']:4.1f}/{m['rvW']:4.1f}% | "
              f"{m['chiH']:4.1f}/{m['chiW']:4.1f}% | {m['amb']:4.1f}/{m['par']:4.1f}/{m['mir']:4.1f}/{m['pnd']:4.1f}%")
    # Assert exact reproduction of reviewer's ECH-with-PCH-closure check (~40/60, U(127.7) ~ 573 km/s)
    m_ech_pch = ech_res["ECH w/ PCH closure (c_d=0.72, c2=0.22, N=520)"]
    assert 39.0 < m_ech_pch['rvH'] < 42.0 and 58.0 < m_ech_pch['rvW'] < 61.0
    assert 568.0 < m_ech_pch['u128'] < 578.0
    # Rivera+2024 observational uncertainty on fractional split H/(H+W) = 1.76+-0.25 / (1.76+-0.25 + 1.88+-0.31)
    H_r24, sH_r24 = 1.76, 0.25
    W_r24, sW_r24 = 1.88, 0.31
    fH_r24 = H_r24 / (H_r24 + W_r24)
    sfH_r24 = np.sqrt((W_r24 * sH_r24)**2 + (H_r24 * sW_r24)**2) / (H_r24 + W_r24)**2
    print(f"  Rivera+2024 observed H/(H+W) = {100*fH_r24:.1f}% +- {100*sfH_r24:.1f}% (1-sigma: {100*(fH_r24-sfH_r24):.1f}-{100*(fH_r24+sfH_r24):.1f}%)")

    # ==========================================================================
    # PART 2: Theorem 2 — Conditional Necessary Thermal+Ambipolar Bounds (UVCS Table 2)
    # ==========================================================================
    print("\n================ PART 2: THEOREM 2 — CONDITIONAL NECESSARY BOUNDS (UVCS TABLE 2, POINT 2) ================")
    # Exact 16%, 50%, 84% percentiles from Cranmer (2020) arXiv:2007.13180 Table 2
    T2 = {
        1.5: dict(ne=(11.7849, 14.0308, 15.9363), up=(61.58, 84.59, 104.94),
                  Te=(1.059, 1.208, 1.352), Tpar=(0.844, 1.154, 1.645), Tperp=(1.161, 1.439, 1.633)),
        2.0: dict(ne=(2.7427, 3.4586, 4.1464), up=(123.17, 143.12, 195.78),
                  Te=(1.075, 1.361, 1.449), Tpar=(0.931, 1.380, 2.986), Tperp=(1.124, 1.545, 2.501)),
        2.5: dict(ne=(1.0397, 1.2988, 1.4971), up=(177.01, 205.82, 260.60),
                  Te=(0.853, 1.151, 1.343), Tpar=(1.362, 1.781, 3.526), Tperp=(1.271, 1.738, 3.105)),
        3.0: dict(ne=(0.4490, 0.5583, 0.7243), up=(173.32, 236.04, 314.60),
                  Te=(0.952, 1.194, 1.447), Tpar=(1.285, 2.113, 4.037), Tperp=(1.259, 2.135, 3.109)),
        3.5: dict(ne=(0.2765, 0.3841, 0.4304), up=(233.69, 275.90, 343.73),
                  Te=(0.984, 1.269, 1.562), Tpar=(1.433, 2.087, 3.481), Tperp=(1.119, 1.885, 2.914)),
        4.0: dict(ne=(0.1732, 0.2358, 0.2760), up=(262.32, 314.27, 408.55),
                  Te=(0.831, 1.208, 1.635), Tpar=(0.632, 1.653, 3.775), Tperp=(1.193, 2.021, 3.138)),
    }
    Phi_1Rs_eV = (GM_SUN / R_SUN) * EV_PER_JKG
    E_K_763 = 0.5 * (763.0e3)**2 * EV_PER_JKG
    E_K_512 = 0.5 * (512.0e3)**2 * EV_PER_JKG
    E_req_763 = E_K_763 + Phi_1Rs_eV / 1.05 - 5.0 * KB_EV_MK * 1.23
    E_req_512 = E_K_512 + Phi_1Rs_eV / 1.05 - 5.0 * KB_EV_MK * 1.23

    def to_u(E):
        return float(np.sqrt(max(2.0 * E / EV_PER_JKG, 0.0)) / 1e3)

    print(f"  GM/R_sun={Phi_1Rs_eV:.2f} eV/p | E_K(763)={E_K_763:.1f}, E_K(512)={E_K_512:.1f}, E_req(763)={E_req_763:.1f}, E_req(512)={E_req_512:.1f} eV/p")
    print(f"  {'r(Rs)':>5s} {'Pct':>4s} {'e_K':>6s} {'h_ani':>6s} {'Phi_G':>6s} | {'E_q0':>7s} {'Umax_q0':>8s} {'Umax_amb':>9s} {'Umax_H4':>8s} | {'fw%(763)':>8s} {'fw%(512)':>8s} {'fw_amb763':>9s}")
    uvcs_joint = {}
    for r_Rs in [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]:
        d = T2[r_Rs]
        for idx, plbl in [(0, "16%"), (1, "50%"), (2, "84%")]:
            e_K = 0.5 * (d['up'][idx] * 1e3)**2 * EV_PER_JKG
            h_p = KB_EV_MK * (d['Tperp'][idx] + 1.5 * d['Tpar'][idx])
            h_ani = h_p + KB_EV_MK * (2.5 * d['Te'][idx])
            Phi_G = Phi_1Rs_eV / r_Rs
            E_q0 = e_K + h_ani - Phi_G
            E_amb = e_K + h_p + (2.55 / 0.55) * KB_EV_MK * d['Te'][idx] - Phi_G
            E_H4 = E_q0 + 6.0 * KB_EV_MK * d['Te'][idx]
            fw_763 = 100.0 * (E_K_763 - E_q0) / E_req_763
            fw_512 = 100.0 * (E_K_512 - E_q0) / E_req_512
            fw_amb_763 = 100.0 * (E_K_763 - E_amb) / E_req_763
            uvcs_joint[(r_Rs, plbl)] = dict(E_q0=E_q0, U_q0=to_u(E_q0), U_amb=to_u(E_amb), U_H4=to_u(E_H4),
                                            fw763=fw_763, fw512=fw_512, fw_amb763=fw_amb_763, E_amb=E_amb)
            if r_Rs in (1.5, 2.0, 4.0) or plbl == "50%":
                print(f"  {r_Rs:5.1f} {plbl:>4s} {e_K:6.1f} {h_ani:6.1f} {Phi_G:6.1f} | "
                      f"{E_q0:+7.1f} {to_u(E_q0):8.1f} {to_u(E_amb):9.1f} {to_u(E_H4):8.1f} | "
                      f"{fw_763:7.1f}% {fw_512:7.1f}% {fw_amb_763:8.1f}%")

    # Assert exact reproduction of Reviewer Point 2 numbers (joint 16th/50th/84th at 2.0 Rs: ~80% / 75.4% / ~66%, unbound at 84th!)
    assert 79.0 < uvcs_joint[(2.0, "16%")]['fw763'] < 80.2
    assert 75.0 < uvcs_joint[(2.0, "50%")]['fw763'] < 75.8
    assert 65.8 < uvcs_joint[(2.0, "84%")]['fw763'] < 66.8
    assert uvcs_joint[(2.0, "84%")]['E_q0'] > 100.0, "At 2.0 Rs 84th joint shift, plasma must be unbound!"
    assert uvcs_joint[(1.5, "84%")]['E_q0'] < -600.0, "At 1.5 Rs, plasma remains deeply bound even at 84th joint shift!"

    # Independent split-normal Monte Carlo propagation (deterministic seed)
    rng = np.random.default_rng(42)
    N_mc = 200000
    def sample_asym(p16, p50, p84, n_s):
        z = rng.standard_normal(n_s)
        return np.where(z < 0.0, p50 + z * (p50 - p16), p50 + z * (p84 - p50))

    print("\n  [Independent Split-Normal Monte Carlo across Cranmer (2020) Table 2 (N=200,000, q_e=0)]:")
    for r_Rs in [1.5, 2.0]:
        d = T2[r_Rs]
        up_s = np.maximum(sample_asym(*d['up'], N_mc), 1.0)
        Te_s = np.maximum(sample_asym(*d['Te'], N_mc), 0.1)
        Tpar_s = np.maximum(sample_asym(*d['Tpar'], N_mc), 0.1)
        Tperp_s = np.maximum(sample_asym(*d['Tperp'], N_mc), 0.1)
        Eq0_s = 0.5 * (up_s * 1e3)**2 * EV_PER_JKG + KB_EV_MK * (2.5 * Te_s + Tperp_s + 1.5 * Tpar_s) - Phi_1Rs_eV / r_Rs
        fw763_s = 100.0 * (E_K_763 - Eq0_s) / E_req_763
        fw512_s = 100.0 * (E_K_512 - Eq0_s) / E_req_512
        print(f"    r={r_Rs:.1f} Rs: E_q0 p16/p50/p84 = {np.percentile(Eq0_s,16):+.1f} / {np.percentile(Eq0_s,50):+.1f} / {np.percentile(Eq0_s,84):+.1f} eV/p "
              f"(P[unbound]={100*np.mean(Eq0_s>0):.1f}%) | fw(763)={np.percentile(fw763_s,50):.1f}% [{np.percentile(fw763_s,16):.1f}-{np.percentile(fw763_s,84):.1f}%] | "
              f"fw(512)={np.percentile(fw512_s,50):.1f}% [{np.percentile(fw512_s,16):.1f}-{np.percentile(fw512_s,84):.1f}%]")

    # Nonzero outward conductive flux corrections at r = 2.0 Rs
    Te_cr20 = 1.31 * (2.0**(-0.05)) * 1e6
    dTe_cr20 = -0.05 * Te_cr20 / (2.0 * R_SUN)
    qS_cr20 = -KAPPA_E0 * (Te_cr20**2.5) * dTe_cr20
    np_2Rs = (T2[2.0]['ne'][1] * 1e11) / 1.10  # h=0.05 per Cranmer 2020
    eps_q_cr20 = (qS_cr20 / (np_2Rs * T2[2.0]['up'][1] * 1e3)) / E_CHARGE
    eps_q_pch = m_pch520['eps_q_2Rs']
    fw_763_cr20 = 100.0 * (E_K_763 - (uvcs_joint[(2.0, "50%")]['E_q0'] + eps_q_cr20)) / E_req_763
    fw_763_pchq = 100.0 * (E_K_763 - (uvcs_joint[(2.0, "50%")]['E_q0'] + eps_q_pch)) / E_req_763
    print("\n  [Conductive-Flux Sensitivity at r=2.0 Rs (UVCS medians)]:")
    print(f"    q_e = 0 assumption               : eps_q =   0.0 eV/p -> fw_min(763) = {uvcs_joint[(2.0,'50%')]['fw763']:.1f}%")
    print(f"    Cranmer+2020 fit Te=1.31*x^-0.05 : eps_q = +{eps_q_cr20:4.1f} eV/p -> fw_min(763) = {fw_763_cr20:.1f}%")
    print(f"    Model PCH self-consistent q_e(2) : eps_q = +{eps_q_pch:4.1f} eV/p -> fw_min(763) = {fw_763_pchq:.1f}%")
    print(f"    Halekas+2023 ambipolar 4.64 kBTe : de_e  = +{(2.55/0.55-2.5)*KB_EV_MK*T2[2.0]['Te'][1]:4.1f} eV/p -> fw_min(763) = {uvcs_joint[(2.0,'50%')]['fw_amb763']:.1f}% "
          f"(joint 16-84%: {uvcs_joint[(2.0,'84%')]['fw_amb763']:.1f}-{uvcs_joint[(2.0,'16%')]['fw_amb763']:.1f}%)")

    # Zero-wave purely thermal + Spitzer-Hollweg two-fluid wind verification
    print("\n  [Zero-wave purely thermal + Spitzer-Hollweg two-fluid transonic wind (dv_b = 0.01 km/s, c_d = 0)]:")
    N_th = 320; r_b_th = 1.05; k_th = 6.4; s_th = np.linspace(0.0, 1.0, N_th)
    x_th = r_b_th + (AU_RS - r_b_th) * (np.exp(k_th * s_th) - 1.0) / (np.exp(k_th) - 1.0)
    x_th[0] = r_b_th; x_th[-1] = AU_RS
    for Tb in [1.23, 1.36, 1.50]:
        W0 = np.empty(5 * N_th)
        U0 = 300.0e3 / (1.0 + 300.0 * (r_b_th / x_th)**2.8)
        Te0 = (Tb * 1.0e6) * (x_th / r_b_th)**(-0.35)
        W0[0::5] = np.log(U0 / 1.0e5)
        W0[1::5] = np.log(Te0 / 1.0e6)
        W0[2::5] = np.log(Te0 / 1.0e6)
        W0[3::5] = np.log(Te0 / 1.0e6)
        W0[4::5] = np.log((x_th / r_b_th)**(-2.0))
        sol_th = solve_wind(
            n_b_cm3=2.0e8, T_b_MK=Tb, dv_b_kms=0.01, f_max=7.5, R1_Rs=1.35,
            B_1AU_nT=3.1, c_d=0.0, alpha_H=0.85, r_b_Rs=r_b_th, N=N_th,
            W_init=W0, inv_HA_init=np.zeros(N_th), freeze_inv_HA=True
        )
        print(f"    T_b={Tb:.2f} MK: U(1AU)={sol_th['U'][-1]/1e3:.1f} km/s, Ub={sol_th['U'][0]/1e3:.3f} km/s, "
              f"r_c={sol_th['r_c_Rs']:.2f} Rs, n(1AU)={sol_th['n'][-1]/1e6:.2f} cm^-3, P_q(rb)={sol_th['P_q'][0]:.1f} W/m^2, max_res={sol_th['max_res']:.1e}")
        assert sol_th['max_res'] < 1.0e-9
        assert sol_th['U'][-1] / 1e3 < 260.0

    # ==========================================================================
    # PART 3: Theorem 3 — Interchange Reconnection / Jetlet Bounds + Hybrid Scan
    # ==========================================================================
    print("\n================ PART 3: THEOREM 3 — INTERCHANGE RECONNECTION & JETLET BOUNDS ================")
    print(f"  Min net energy per escaping proton at 1.05 Rs (zero cond/rad loss): PCH(763)={E_req_763:.0f} eV/p, ECH(512)={E_req_512:.0f} eV/p")
    rec_cases = [
        ("Bale+2023 low (300 km/s)", 300.0),
        ("Bale+2023 nom (4.5G, 1e9)", 310.0),
        ("Bale+2023 high (370 km/s)", 370.0),
        ("Raouafi+2023 (5G, 5e8)", 487.5),
        ("Raouafi+2023 (10G, 5e8)", 975.0),
    ]
    for lbl, VA_kms in rec_cases:
        e_VA2 = (VA_kms * 1e3)**2 * EV_PER_JKG
        p1 = min(1.0, e_VA2 / E_req_763)
        p05 = min(1.0, 0.5 * e_VA2 / E_req_763)
        p512 = min(1.0, e_VA2 / E_req_512)
        print(f"  {lbl:28s}: m_p V_A^2={e_VA2:5.0f} eV/p | phi_max(763, a=1)={100*p1:5.1f}%, (a=0.5)={100*p05:5.1f}% | phi_max(512, a=1)={100*p512:5.1f}%")
    e_jet = 0.5 * (150.0e3)**2 * EV_PER_JKG
    P_req_glob = 6.0e35 * (E_req_763 * E_CHARGE) * 1.0e7  # erg/s
    print(f"  Raouafi+2023 jetlet KE (V_J=150 km/s) = {e_jet:.1f} eV/p -> {100*e_jet/E_req_763:.2f}% of PCH(763), {100*e_jet/E_req_512:.2f}% of ECH(512)")
    print(f"  Global power for 6e35 p/s at 763 km/s = {P_req_glob:.2e} erg/s vs Raouafi+2023 1.0e26 erg/s ({100*1e26/P_req_glob:.2f}%)")
    assert 2.0 < 100.0 * e_jet / E_req_763 < 3.0

    print("\n  [Hybrid Reconnection-Wave Transonic Scan (demonstrating non-sufficiency: f_wave=0.85 -> 704.8 km/s < 763)]:")
    print(f"  {'f_wave':>6s} {'dv_b':>6s} {'P_AW':>6s} {'P_rec':>6s} | {'U(1AU)':>7s} {'U(10)':>6s} {'n(1AU)':>6s} {'Te_max':>6s} {'P_q0':>7s} {'r_c':>5s} {'r_A':>5s}")
    P_base_target = float(sol_pch['P_AW'][0])
    N_hyb = 320; k_h = 6.4; s_h = np.linspace(0.0, 1.0, N_hyb)
    x_h = 1.0 + (AU_RS - 1.0) * (np.exp(k_h * s_h) - 1.0) / (np.exp(k_h) - 1.0); x_h[0] = 1.0; x_h[-1] = AU_RS
    r_h = x_h * R_SUN
    A_h, _, B_h, _ = flux_tube_arrays(x_h, f_max=7.5, R1_Rs=1.35, B_1AU_nT=3.1)
    vA_b = B_h[0] / np.sqrt(MU_0 * M_P * 1.70e14)
    prof = np.exp(-((x_h - 1.04) / 0.04)**2)
    prof_norm = prof / float(CubicSpline(r_h, A_h * prof).integrate(r_h[0], r_h[-1]))

    W_prev = None; inv_prev = None
    hyb_U = {}
    for f_w in [1.00, 0.85, 0.70, 0.55, 0.40, 0.25]:
        P_aw_t = f_w * P_base_target
        P_rec_t = (1.0 - f_w) * P_base_target
        dv_b = float(np.sqrt(P_aw_t / (M_P * 1.70e14 * vA_b)) / 1e3)
        Q_rec = P_rec_t * prof_norm
        sh = solve_wind(
            n_b_cm3=1.70e8, T_b_MK=0.80, dv_b_kms=dv_b, f_max=7.5, R1_Rs=1.35,
            B_1AU_nT=3.1, L_perp_b_km=1200.0, c_d=0.72, c2=0.22, alpha_H=0.85,
            r_b_Rs=1.0, N=N_hyb, Q_ext_e=0.50 * Q_rec, Q_ext_perp=0.35 * Q_rec, Q_ext_par=0.15 * Q_rec,
            W_init=W_prev, inv_HA_init=inv_prev
        )
        assert sh['max_res'] < 1.0e-9
        W_prev = sh['W']; inv_prev = sh['inv_HA']
        u10 = float(CubicSpline(x_h, sh['U'])(10.0)) / 1e3
        hyb_U[f_w] = sh['U'][-1] / 1e3
        print(f"  {f_w:6.2f} {dv_b:6.1f} {sh['P_AW'][0]:6.1f} {P_rec_t:6.1f} | "
              f"{sh['U'][-1]/1e3:7.1f} {u10:6.0f} {sh['n'][-1]/1e6:6.2f} {np.max(sh['Te'])/1e6:6.2f} "
              f"{sh['P_q'][0]:7.1f} {sh['r_c_Rs']:5.2f} {sh['r_A_Rs']:5.2f}")
    assert hyb_U[1.00] > hyb_U[0.85] > hyb_U[0.70] > hyb_U[0.55] > hyb_U[0.40] > hyb_U[0.25]
    assert 700.0 < hyb_U[0.85] < 710.0, "Non-sufficiency check: f_wave=0.85 must give ~704.8 km/s < 763 km/s"

    # ==========================================================================
    # PART 4: Theorem 4 — Generalized Leer-Holzer Transonic Sensitivity Kernels
    # ==========================================================================
    print("\n================ PART 4: THEOREM 4 — TRANSONIC SENSITIVITY KERNELS ================")
    kw_sens = dict(kw_pch); kw_sens['N'] = 300
    sol_s = sol_pch300
    xs = sol_s['x']; rs = sol_s['r']; As = sol_s['A']
    Mdot0 = sol_s['Mdot']; Uinf0 = sol_s['U'][-1]; Pq0 = sol_s['P_q'][0]
    P_res0 = sol_s['P_H'][-1] + sol_s['P_q'][-1] + sol_s['P_AW'][-1] + sol_s['P_G'][-1]
    h_b0 = sol_s['P_H'][0] / Mdot0
    eps_tot0 = 0.5 * Uinf0**2 + GM_SUN / rs[0] - h_b0 - 0.5 * sol_s['U'][0]**2
    dP_inj = 0.001 * sol_s['P_AW'][0]

    r0_list = [1.10, 1.30, 1.65, 2.15, 2.38, 2.75, 4.50, 10.0, 40.0, 100.0]
    print(f"  Ref PCH (N=300): r_c={sol_s['r_c_Rs']:.3f} Rs, r_A={sol_s['r_A_Rs']:.2f} Rs, U_inf={Uinf0/1e3:.1f} km/s, dP={dP_inj:.3f} W/m^2")
    print(f"  {'r0(Rs)':>6s} | {'Q_perp: SM':>10s} {'SU':>7s} {'Sres':>6s} {'sum':>6s} | {'Q_par: SM':>9s} {'SU':>7s} | {'Q_e: SM':>7s} {'SU':>7s} {'Scd':>6s} | {'f_mom: SM':>9s} {'SU':>7s}")

    sens_tbl = {}
    for r0 in r0_list:
        sig = max(0.03 * r0, 0.02)
        g = np.exp(-0.5 * ((xs - r0) / sig)**2)
        g_norm = g / float(CubicSpline(rs, As * g).integrate(rs[0], rs[-1]))
        ch_out = {}
        for ch in ['Qperp', 'Qpar', 'Qe', 'fmom']:
            kp = dict(kw_sens)
            kp['W_init'] = sol_s['W']; kp['inv_HA_init'] = sol_s['inv_HA']; kp['freeze_inv_HA'] = True
            if ch == 'Qperp':
                kp['Q_ext_perp'] = dP_inj * g_norm
            elif ch == 'Qpar':
                kp['Q_ext_par'] = dP_inj * g_norm
            elif ch == 'Qe':
                kp['Q_ext_e'] = dP_inj * g_norm
            else:
                f_prof = g / float(CubicSpline(rs, As * sol_s['U'] * g).integrate(rs[0], rs[-1]))
                kp['f_ext'] = dP_inj * f_prof
            sp = solve_wind(**kp)
            assert sp['max_res'] < 1.0e-9
            dP_act = float(CubicSpline(rs, As * sp['U'] * kp['f_ext']).integrate(rs[0], rs[-1])) if ch == 'fmom' else dP_inj
            dM = sp['Mdot'] - Mdot0
            dEK = 0.5 * (sp['U'][-1]**2 - Uinf0**2)
            dP_cd = -(sp['P_q'][0] - Pq0)
            P_res_p = sp['P_H'][-1] + sp['P_q'][-1] + sp['P_AW'][-1] + sp['P_G'][-1]
            dP_res = P_res_p - P_res0
            dP_aw0 = sp['P_AW'][0] - sol_s['P_AW'][0]
            S_M = (eps_tot0 * dM) / dP_act
            S_U = (Mdot0 * dEK) / dP_act
            S_cd = dP_cd / dP_act
            S_res = (dP_res - dP_aw0) / dP_act
            S_sum = S_M + S_U + S_cd + S_res
            ch_out[ch] = (S_M, S_U, S_cd, S_res, S_sum)
        sens_tbl[r0] = ch_out
        qp = ch_out['Qperp']; qpa = ch_out['Qpar']; qe = ch_out['Qe']; fm = ch_out['fmom']
        print(f"  {r0:6.2f} | {qp[0]:10.3f} {qp[1]:7.3f} {qp[3]:6.3f} {qp[4]:6.3f} | "
              f"{qpa[0]:9.3f} {qpa[1]:7.3f} | {qe[0]:7.3f} {qe[1]:7.3f} {qe[2]:6.3f} | {fm[0]:9.3f} {fm[1]:7.3f}")

    for ch in ['Qperp', 'Qpar', 'Qe', 'fmom']:
        assert sens_tbl[1.30][ch][0] > 2.0 and sens_tbl[1.30][ch][1] < -1.0
    assert sens_tbl[1.30]['fmom'][0] > 2.0 * sens_tbl[1.30]['Qperp'][0]
    for r0_sup in [10.0, 40.0, 100.0]:
        assert abs(sens_tbl[r0_sup]['fmom'][0]) < 0.02 and abs(sens_tbl[r0_sup]['fmom'][1] - 1.0) < 0.02
    assert sens_tbl[2.75]['Qe'][1] < 0.0 and sens_tbl[2.75]['Qperp'][1] > 0.5 and sens_tbl[2.75]['fmom'][1] > 1.0
    assert sens_tbl[100.0]['Qperp'][1] < 0.50 and sens_tbl[100.0]['Qperp'][3] > 0.50
    assert sens_tbl[100.0]['Qe'][1] < 0.30 and sens_tbl[100.0]['Qe'][3] > 0.70
    for r0_chk in [4.50, 10.0, 40.0, 100.0]:
        assert abs(sens_tbl[r0_chk]['Qperp'][4] - 1.0) < 0.05

    # ==========================================================================
    # PART 5: Quantitative Audit of 2024-2026 Multi-Spacecraft Energy Budgets (Point 3)
    # ==========================================================================
    print("\n================ PART 5: 2024-2026 MULTI-SPACECRAFT ENERGY BUDGET AUDIT (POINT 3) ================")
    # 5A: Badman+2026 (2609.00318) PCH-L (10 -> 215 Rs, 468 -> 763 km/s)
    u10 = 468.0e3; u1AU = 763.0e3
    Tp10 = 2.58; Tp1AU = 0.36; Te10 = 0.80; Te1AU = 0.135
    dEK_b = 0.5 * (u1AU**2 - u10**2) * EV_PER_JKG
    dEG_b = Phi_1Rs_eV * (1.0 / 10.0 - 1.0 / AU_RS)
    dEM_b = dEK_b + dEG_b
    dHp_b = 2.5 * KB_EV_MK * (Tp10 - Tp1AU)
    alpha_e = float(np.log(Te10 / Te1AU) / np.log(AU_RS / 10.0))
    dEamb_b = ((2.0 + alpha_e) / alpha_e) * KB_EV_MK * (Te10 - Te1AU)
    EK10 = 0.5 * u10**2 * EV_PER_JKG
    Ew_raw = 0.45 * EK10
    Ew_mhd = 2.0 * 0.45 * EK10
    u_pred_raw = float(np.sqrt(2.0 * (EK10 + dHp_b + dEamb_b + Ew_raw - dEG_b) / EV_PER_JKG) / 1e3)
    u_pred_mhd = float(np.sqrt(2.0 * (EK10 + dHp_b + dEamb_b + Ew_mhd - dEG_b) / EV_PER_JKG) / 1e3)
    cov_raw = 100.0 * (dHp_b + dEamb_b + Ew_raw) / dEM_b
    cov_mhd = 100.0 * (dHp_b + dEamb_b + Ew_mhd) / dEM_b
    print("  [5A] Badman+2026 (2609.00318) PCH-L (10 -> 215 Rs):")
    print(f"       dE_K={dEK_b:.0f} + dE_G={dEG_b:.0f} = {dEM_b:.0f} eV/p | Thermal+Ambipolar (alpha_e={alpha_e:.2f}) = {dHp_b:.0f}+{dEamb_b:.0f} = {dHp_b+dEamb_b:.0f} eV/p ({100*(dHp_b+dEamb_b)/dEM_b:.1f}%)")
    print(f"       Uncorrected (45% E_K10) = {Ew_raw:.0f} eV/p -> U_pred={u_pred_raw:.1f} km/s (covers {cov_raw:.1f}% of mechanical gain)")
    print(f"       Exact MHD   (90% E_K10) = {Ew_mhd:.0f} eV/p -> U_pred={u_pred_mhd:.1f} km/s (covers {cov_mhd:.1f}% of mechanical gain)")
    assert 715.0 < u_pred_mhd < 730.0 and cov_mhd > 83.0

    # 5B: Rivera+2026 (2610.04669) — Mass-vs-Magnetic Flux Invariant Mismatch & Multi-Term Consistency
    r0_rv, r1_rv, r2_rv = 1.05, 11.60, 72.06
    n0_rv, sn0_rv = 2.29e14, 0.71e14
    v0_rv, sv0_rv = 8.09e3, 3.36e3
    T0_rv = 1.23e6
    B0_rv, sB0_rv = 4.30e-4, 1.42e-4
    VA0_rv, sVA0_rv = 387.90e3, 148.60e3
    Cs0_rv = 175.70e3
    zp0_rv, zpa0_rv = 24.1e3, 32.6e3
    he_rv = 0.04

    n1_rv, sn1_rv = 3.70e9, 0.48e9
    v1_rv, sv1_rv = 266.0e3, 28.37e3
    va1_rv = 377.61e3
    BR1_rv, sBR1_rv = 928.07e-9, 100.67e-9
    B1_rv = 981.28e-9
    BR2_rv = 19.19e-9

    Phi_Sun_f1 = (B0_rv * 1e4) * r0_rv**2
    Phi_Sun_010 = Phi_Sun_f1 * 0.10
    Phi_Sun_007 = Phi_Sun_f1 * 0.07
    Phi_PSP_BR = (BR1_rv * 1e4) * r1_rv**2
    Phi_PSP_B = (B1_rv * 1e4) * r1_rv**2
    Phi_SolO_BR = (BR2_rv * 1e4) * r2_rv**2 * 0.965

    f_mag_BR = Phi_PSP_BR / Phi_Sun_f1
    f_mag_B = Phi_PSP_B / Phi_Sun_f1
    f_mass_p = (n1_rv * v1_rv * r1_rv**2) / (n0_rv * v0_rv * r0_rv**2)
    f_mass_pa = ((n1_rv * v1_rv + 4.0 * he_rv * n1_rv * va1_rv) * r1_rv**2) / ((1.0 + 4.0 * he_rv) * n0_rv * v0_rv * r0_rv**2)
    inv_ratio_pa = f_mag_BR / f_mass_pa
    inv_ratio_p = f_mag_BR / f_mass_p
    ratio_010 = Phi_PSP_BR / Phi_Sun_010
    ratio_007 = Phi_PSP_BR / Phi_Sun_007

    # Exact Table 2 vs Table 3 consistency check: VA_calc vs Table 2 VA0 and F_fast / F_slow
    VA0_calc_pa = B0_rv / np.sqrt(MU_0 * (1.0 + 4.0 * he_rv) * M_P * n0_rv)
    FH_FG_th = (2.5 * (1.0 + he_rv + (1.0 + 2.0 * he_rv)) * K_B * T0_rv) / ((1.0 + 4.0 * he_rv) * M_P * (GM_SUN / R_SUN) * (1.0 - 1.0 / r0_rv))
    FF_FS_T3 = 25.50 / 7.79
    VA_Cs_calc = VA0_calc_pa / Cs0_rv

    # SolO magnetic-only vs full MHD wave flux & exact WKB ratio
    FAW_SolO_mag = (1.5 + 94.42 / 443.03) * ((16.41e-9)**2 / (2.0 * MU_0)) * 443.03e3 * (r2_rv**2) * 0.965
    FAW_SolO_tot = 2.0 * FAW_SolO_mag
    def wkb_f(y): return (1.5 + y) * y / (1.0 + y)**2
    wkb_ratio = wkb_f(348.97 / 266.0) / wkb_f(387.90 / 8.09)
    wkb_ratio_calc = wkb_f(348.97 / 266.0) / wkb_f((VA0_calc_pa / 1e3) / 8.09)

    print("\n  [5B] Rivera+2026 (2610.04669) Sun (1.05 Rs) -> PSP (11.60 Rs) -> SolO (72.06 Rs):")
    print(f"       Phi_B (G Rs^2): Sun(f=1)={Phi_Sun_f1:.3f}, Sun(f=0.10)={Phi_Sun_010:.3f}, Sun(f=0.07)={Phi_Sun_007:.3f}, PSP(|B_R|)={Phi_PSP_BR:.3f}, SolO(|B_R|)={Phi_SolO_BR:.3f}")
    print(f"       Expansion factor: f_mass={f_mass_pa:.4f} (p+4%He; {f_mass_p:.4f} p-only; pub 0.07+-0.04; f_MAS=0.10) vs f_mag={f_mag_BR:.4f} (|B_R|; {f_mag_B:.4f} |B|)")
    print(f"       Area-free invariant mismatch (rho*v/|B_R|)_Sun/(rho*v/|B_R|)_PSP = {inv_ratio_pa:.2f}x (p+He), {inv_ratio_p:.2f}x (p); {ratio_010:.2f}x vs f_MAS=0.10")
    print(f"       Table 2/3 internal check: V_A0(calc from n0,B0,p+He)={VA0_calc_pa/1e3:.1f} km/s vs Table 2 {VA0_rv/1e3:.1f} km/s; "
          f"T3 F_fast/F_slow={FF_FS_T3:.3f} vs V_A0_calc/C_s={VA_Cs_calc:.3f}; T3 F_H/F_G={13.02/2.55:.3f} vs exact {FH_FG_th:.3f}")
    print(f"       SolO magnetic-only F_AW={FAW_SolO_mag:.3f} W/m^2 (Table 3: 0.41) vs Full MHD (KE+ME)={FAW_SolO_tot:.3f} W/m^2")
    print(f"       Undamped WKB ratio P_AW^WKB(PSP)/P_AW(Sun)={wkb_ratio:.4f} (using V_A0_calc: {wkb_ratio_calc:.4f}; max WKB work={100*(1-wkb_ratio):.1f}%) vs Table 3: {1.71/12.81:.4f}")

    # Jointly self-consistent (mass + magnetic flux) reconciliations across ALL affected terms!
    def solve_joint_rv26(include_f_prior=False, sigma_f=0.02):
        obs = np.array([2.29, 8.09, 4.30, 3.70, 266.0, 928.07])
        sig = np.array([0.71, 3.36, 1.42, 0.48, 28.37, 100.67])
        afac = (1.0 + 4.0 * he_rv * (va1_rv / v1_rv)) / (1.0 + 4.0 * he_rv)
        def loss(x):
            c2 = float(np.sum(((x - obs) / sig)**2))
            if include_f_prior:
                f_ = (x[5] * 1e-9 * r1_rv**2) / (x[2] * 1e-4 * r0_rv**2)
                c2 += ((f_ - 0.10) / sigma_f)**2
            return c2
        def constr(x):
            lhs = (x[0] * 1e14 * x[1] * 1e3) / (x[2] * 1e-4)
            rhs = afac * (x[3] * 1e9 * x[4] * 1e3) / (x[5] * 1e-9)
            return (lhs - rhs) / 1.0e20
        res = minimize(loss, obs, method='SLSQP',
                       bounds=[(0.1, 10.0), (0.1, 30.0), (0.5, 30.0), (1.0, 10.0), (100.0, 500.0), (400.0, 1500.0)],
                       constraints={'type': 'eq', 'fun': constr}, options={'ftol': 1e-12})
        assert res.success
        x = res.x; z = (x - obs) / sig
        f_sol = (x[5] * 1e-9 * r1_rv**2) / (x[2] * 1e-4 * r0_rv**2)
        f_m = afac * (x[3] * 1e9 * x[4] * 1e3 * r1_rv**2) / (x[0] * 1e14 * x[1] * 1e3 * r0_rv**2)
        assert abs(f_sol - f_m) < 1e-6
        rho_s = (1.0 + 4.0 * he_rv) * M_P * (x[0] * 1e14)
        v_s = x[1] * 1e3; B_s = x[2] * 1e-4
        VA_s = B_s / np.sqrt(MU_0 * rho_s)
        FK = 0.5 * rho_s * v_s**3 * r0_rv**2 * f_sol
        FH = 2.5 * (1.0 + he_rv + (1.0 + 2.0 * he_rv)) * (x[0] * 1e14) * K_B * T0_rv * v_s * r0_rv**2 * f_sol
        FG = rho_s * (GM_SUN / R_SUN) * (1.0 - 1.0 / r0_rv) * v_s * r0_rv**2 * f_sol
        FAW = np.sqrt(rho_s / MU_0) * zp0_rv**2 * B_s * r0_rv**2 * f_sol
        FF = np.sqrt(rho_s / MU_0) * zpa0_rv**2 * B_s * r0_rv**2 * f_sol
        FS = rho_s * zpa0_rv**2 * Cs0_rv * r0_rv**2 * f_sol
        return dict(chi2=res.fun, x=x, z=z, f=f_sol, VA_kms=VA_s / 1e3,
                    FK=FK, FH=FH, FG=FG, FAW=FAW, FF=FF, FS=FS,
                    tot_aw=FK + FH + FG + FAW, tot_slow=FK + FH + FG + FAW + FS, tot_fast=FK + FH + FG + FAW + FF)

    # Pathway A: Fix f_Sun = 0.10, adjust ONLY |B_0| to close magnetic flux (shows BOTH F_AW and F_fast scale 2.63x!)
    B0_req_010 = (Phi_PSP_BR / (r0_rv**2 * 0.10))
    zB_010 = (B0_req_010 - 4.30) / 1.42
    VA_req_010 = (B0_req_010 * 1e-4) / np.sqrt(MU_0 * (1.0 + 4.0 * he_rv) * M_P * n0_rv) / 1e3
    zVA_010 = (VA_req_010 - 387.90) / 148.60
    FAW_B10 = 12.81 * ratio_010
    FF_B10 = 25.50 * ratio_010
    tot_aw_B10 = 0.0075 + 13.02 + 2.55 + FAW_B10
    tot_fast_B10 = tot_aw_B10 + FF_B10

    fit_free = solve_joint_rv26(include_f_prior=False)
    fit_mas = solve_joint_rv26(include_f_prior=True, sigma_f=0.02)

    # Direct Eq. (3) baseline at Table 2 means with f=0.10 (for exact ratio comparison against Table 3)
    rho0_pa = (1.0 + 4.0 * he_rv) * M_P * n0_rv
    FAW_eq3_010 = np.sqrt(rho0_pa / MU_0) * zp0_rv**2 * B0_rv * r0_rv**2 * 0.10
    FF_eq3_010 = np.sqrt(rho0_pa / MU_0) * zpa0_rv**2 * B0_rv * r0_rv**2 * 0.10
    FS_eq3_010 = rho0_pa * zpa0_rv**2 * Cs0_rv * r0_rv**2 * 0.10
    rB_aw = fit_free['FAW'] / FAW_eq3_010
    rB_sl = fit_free['FS'] / FS_eq3_010
    rC_aw = fit_mas['FAW'] / FAW_eq3_010
    rC_sl = fit_mas['FS'] / FS_eq3_010

    print("\n  [Multi-Term Joint Mass + Magnetic Flux Consistency Pathways at 1.05 Rs (W/m^2, vs PSP 66.20 +- 9.10)]:")
    print(f"    (0) Direct Appendix A.9 Eq. (3) at Table 2 means (f=0.10, p+4%He): F_AW={FAW_eq3_010:.2f}, F_fast={FF_eq3_010:.2f}, F_slow={FS_eq3_010:.2f} (vs T3 MC: 12.81, 25.50, 7.79)")
    print(f"    (A) Fix f_Sun=0.10, raise |B_0|-> {B0_req_010:.2f} G ({zB_010:+.2f}s), V_A0->{VA_req_010:.0f} km/s ({zVA_010:+.1f}s):")
    print(f"        F_H=13.02, F_G=2.55, F_slow=7.79 (unchanged) | BOTH F_AW->{FAW_B10:.1f} AND F_fast->{FF_B10:.1f} (2.63x) -> AW-only={tot_aw_B10:.1f}, +Fast={tot_fast_B10:.1f} (overshoots PSP!)")
    print(f"    (B) Joint chi^2 fit (free f_Sun): chi2={fit_free['chi2']:.2f} ({np.sqrt(fit_free['chi2']):.2f}s), f_Sun={fit_free['f']:.3f}, "
          f"n0={fit_free['x'][0]:.2f}e8 ({fit_free['z'][0]:+.2f}s), v0={fit_free['x'][1]:.2f} ({fit_free['z'][1]:+.2f}s), B0={fit_free['x'][2]:.2f}G ({fit_free['z'][2]:+.2f}s), VA0={fit_free['VA_kms']:.0f} km/s:")
    print(f"        Direct Eq.(3): F_K={fit_free['FK']:.4f}, F_H={fit_free['FH']:.2f}, F_G={fit_free['FG']:.2f}, F_AW={fit_free['FAW']:.1f}, F_slow={fit_free['FS']:.1f}, F_fast={fit_free['FF']:.1f} "
          f"-> AW-only={fit_free['tot_aw']:.1f}, +Slow={fit_free['tot_slow']:.1f}, +Fast={fit_free['tot_fast']:.1f}")
    print(f"        Scale factors vs Eq.(3)@0.10: AW/Fast x{rB_aw:.2f}, Slow x{rB_sl:.2f} -> T3-scaled: F_AW={12.81*rB_aw:.1f}, F_slow={7.79*rB_sl:.1f}, F_fast={25.50*rB_aw:.1f} (AW-only={15.57+12.81*rB_aw:.1f}, +Slow={15.57+12.81*rB_aw+7.79*rB_sl:.1f}, +Fast={15.57+38.31*rB_aw:.1f})")
    print(f"    (C) Joint chi^2 fit (prior f_MAS=0.10+-0.02): chi2={fit_mas['chi2']:.2f} ({np.sqrt(fit_mas['chi2']):.2f}s), f_Sun={fit_mas['f']:.3f}, "
          f"n0={fit_mas['x'][0]:.2f}e8 ({fit_mas['z'][0]:+.2f}s), v0={fit_mas['x'][1]:.2f} ({fit_mas['z'][1]:+.2f}s), B0={fit_mas['x'][2]:.2f}G ({fit_mas['z'][2]:+.2f}s), BR1={fit_mas['x'][5]:.0f}nT ({fit_mas['z'][5]:+.2f}s):")
    print(f"        Direct Eq.(3): F_K={fit_mas['FK']:.4f}, F_H={fit_mas['FH']:.2f}, F_G={fit_mas['FG']:.2f}, F_AW={fit_mas['FAW']:.1f}, F_slow={fit_mas['FS']:.1f}, F_fast={fit_mas['FF']:.1f} "
          f"-> AW-only={fit_mas['tot_aw']:.1f}, +Slow={fit_mas['tot_slow']:.1f}, +Fast={fit_mas['tot_fast']:.1f}")
    print(f"        Scale factors vs Eq.(3)@0.10: AW/Fast x{rC_aw:.2f}, Slow x{rC_sl:.2f} -> T3-scaled: F_AW={12.81*rC_aw:.1f}, F_slow={7.79*rC_sl:.1f}, F_fast={25.50*rC_aw:.1f} (AW-only={15.57+12.81*rC_aw:.1f}, +Slow={15.57+12.81*rC_aw+7.79*rC_sl:.1f}, +Fast={15.57+38.31*rC_aw:.1f})")

    assert abs(FAW_SolO_mag - 0.41) < 0.01
    assert 2.60 < ratio_010 < 2.67 and 0.255 < f_mag_BR < 0.270 and 0.69 < wkb_ratio < 0.71
    assert abs(FF_FS_T3 - VA_Cs_calc) < 0.02 and abs(13.02 / 2.55 - FH_FG_th) < 0.02
    assert fit_free['chi2'] < 3.5 and fit_mas['chi2'] > 8.0

    elapsed = time.time() - t_start
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY | TOTAL RUNTIME: {elapsed:.2f} s")
    print("=" * 88)


if __name__ == "__main__":
    main()
