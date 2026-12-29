#!/usr/bin/env python3
"""
Self-contained verification script for PC-003804 (PC-3804):
Origin of the Anomalous Muon Excess in Ultra-High-Energy Cosmic-Ray Extensive Air Showers.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external files).
Verifies:
  1. Exact Extended Complete Chebyshev (Markov-Krein) 3-moment bounds on Z(beta)
     and exact correlated uncertainty test of Pierre Auger arXiv:2607.22323 (July 2026).
  2. Exact Pion-Cascade Elasticity Sign-Reversal Theorem & Diffraction Invariance.
  3. Energy-Scale & Mass-Composition Jacobian reconciling Auger 2016/2021/2024/2025
     and WHISP slope revision under constant and energy-dependent Delta X_max.
  4. Full discrete multi-species 1D stratified-atmosphere Boltzmann cascade solver
     (N, pi+-, K, mu+-, exact pi0->2gamma Greisen EM convolution) with:
       - Exact energy-conservation check (< 1e-12)
       - Constant-density Mellin eigenvalue unit test (|beta_prod - beta_Mellin| < 0.002)
       - Systematic separation of 1st-interaction vs all-generation mechanisms
       - Zenith-angle attenuation (28 deg vs 55 deg) & MPD X_max^mu diagnostics
       - Simulated WHISP energy growth (10^16.5 -> 10^19.5 eV)
       - Grid, step-size, and 3-generator baseline sensitivity checks
  5. Quantitative discrimination of multi-generation forward hadronization vs
     first-interaction / threshold new-physics proposals (exact fluctuation lower
     bound + superposition E/A threshold kinematics + energy-budget cap).
"""

import sys
import time
import numpy as np
from scipy.optimize import brentq


# ==============================================================================
# PART 1: EXACT MARKOV-KREIN 3-MOMENT THEOREM & 2607.22323 NULL-MANIFOLD AUDIT
# ==============================================================================

def verify_ect_wronskians(beta):
    """Verify Wronskians W_1..W_4 > 0 for {1, t, exp(r*t), exp(t)}, r = 1 - beta in (0, 1)."""
    r = 1.0 - beta
    assert 0.0 < r < 1.0
    ts = np.linspace(0.0, 20.0, 100)
    # Analytical Wronskians: W1=1, W2=1, W3=r^2*exp(r*t), W4=r^2*(1-r)*exp((1+r)*t)
    # Cross-check W4 directly by 4x4 determinant on grid
    for t in [0.0, 1.0, 5.0, 10.0]:
        er = np.exp(r * t)
        et = np.exp(t)
        M4 = np.array([
            [1.0, t,   er,         et],
            [0.0, 1.0, r * er,     et],
            [0.0, 0.0, r**2 * er,  et],
            [0.0, 0.0, r**3 * er,  et],
        ])
        w4_num = float(np.linalg.det(M4))
        w4_ana = (r**2) * (1.0 - r) * np.exp((1.0 + r) * t)
        assert abs(w4_num - w4_ana) / w4_ana < 1e-12
        assert w4_num > 0.0
    return (r**2) * (1.0 - r)


def markov_krein_bounds(alpha, zeta, m_had, beta):
    """Exact sharp bounds Z_LB <= Z(beta) <= Z_UB over all non-negative spectra
    matching (alpha_had, zeta_had, m_had) on t = -ln(x) in [0, infinity)."""
    r = 1.0 - beta
    Z_lb = alpha * np.exp(r * zeta / alpha)
    rhs = (m_had - alpha) / zeta
    if rhs <= 1.0:
        return float(Z_lb), float(Z_lb), 0.0, 0.0
    t_star = float(brentq(lambda t: (np.exp(t) - 1.0) / t - rhs, 1e-8, 40.0))
    Z_ub = alpha + zeta * (np.exp(r * t_star) - 1.0) / t_star
    # Construct exact dual certificate psi(t) = c0 + c1*t + c3*exp(t) - exp(r*t) >= 0
    A = np.array([
        [1.0, 0.0,    1.0],
        [1.0, t_star, np.exp(t_star)],
        [0.0, 1.0,    np.exp(t_star)],
    ])
    c0, c1, c3 = np.linalg.solve(A, np.array([1.0, np.exp(r * t_star), r * np.exp(r * t_star)]))
    # Verify non-negativity across [0, t_star + 6] and exact duality identity
    ts = np.linspace(0.0, t_star + 6.0, 50000)
    min_psi = float(np.min(c0 + c1 * ts + c3 * np.exp(ts) - np.exp(r * ts)))
    Z_dual = float(c0 * alpha + c1 * zeta + c3 * m_had)
    assert min_psi >= -1e-11, f"Dual witness violated: min_psi={min_psi}"
    assert abs(Z_dual - Z_ub) < 1e-10, f"Duality gap: {Z_dual} vs {Z_ub}"
    return float(Z_lb), float(Z_ub), t_star, min_psi


def pion_elasticity_derivative(kap, p_cx, beta):
    """Exact analytical derivative dZ_pi(beta)/dkap evaluated on the Z_pi(beta)=1 surface."""
    return beta * ((1.0 - p_cx) * (kap**(beta - 1.0)) - 1.0) / (1.0 - kap)


# ==============================================================================
# PART 4: DISCRETE MULTI-SPECIES 1D BOLTZMANN AIR-SHOWER SOLVER
# ==============================================================================

M_PROTON    = 0.938272     # GeV (PDG)
M_PI        = 0.139570     # GeV
M_K         = 0.493677     # GeV
M_MU        = 0.105658     # GeV
CTAU_PI     = 780.45       # cm
CTAU_K_EFF  = 480.0        # cm (weighted K+- [371 cm] + K0_L [1534 cm])
CTAU_MU     = 65865.4      # cm
BR_PI_MU    = 0.999877
BR_K_MU_EFF = 0.56
R_PI        = (M_MU / M_PI)**2
R_K         = (M_MU / M_K)**2

M_AIR_G      = 14.44 * 1.660539e-24  # 78% N14 + 22% O16 [g]
MB_TO_CM2    = 1e-27
X0_EM        = 37.15                 # g/cm^2
EC_EM        = 0.088                 # GeV
H_SCALE      = 6.7e5                 # cm (isothermal atmospheric scale height)
X_VERT_AUGER = 880.0                 # g/cm^2 (1400 m a.s.l. Malargue)


def sigma_p_air_mb(E_GeV, scale_p=1.0):
    """Inelastic p-air cross section [mb] (EPOS-LHC baseline; 448 mb @ 49 PeV, 552 mb @ 5 EeV)."""
    logE = np.log10(np.maximum(E_GeV, 10.0))
    return (278.0 + 5.5 * (logE - 1.0) + 3.25 * np.maximum(logE - 1.0, 0.0)**2) * scale_p


def sigma_pi_air_mb(E_GeV, scale_pi=1.0):
    """Inelastic pi+- - air cross section [mb] (2607.22323 Fig. 4 EPOS-LHC)."""
    logE = np.log10(np.maximum(E_GeV, 10.0))
    return (205.0 + 8.0 * np.maximum(logE - 1.0, 0.0) + 2.75 * np.maximum(logE - 1.0, 0.0)**2) * scale_pi


def sigma_K_air_mb(E_GeV, scale_pi=1.0):
    return 0.88 * sigma_pi_air_mb(E_GeV, scale_pi=scale_pi)


def mfp_gcm2(sig_mb):
    return M_AIR_G / (sig_mb * MB_TO_CM2)


def rho_air_gcm3(X, theta_deg, const_rho=None):
    if const_rho is not None:
        return const_rho
    return np.maximum(X, 1.0) * np.cos(np.radians(theta_deg)) / H_SCALE


def dEdX_mu_GeV(E_GeV):
    return (2.0e-3 + 2.2e-4 * np.log(1.0 + E_GeV)) + 3.5e-6 * E_GeV


class HadronicCascadeSolver:
    def __init__(self, E_min=0.2, E_max=10**11.2, N_E=200):
        self.edges = np.geomspace(E_min, E_max, N_E + 1)
        self.E = np.sqrt(self.edges[:-1] * self.edges[1:])
        self.dE = np.diff(self.edges)
        self.dlnE = np.log(self.edges[1:] / self.edges[:-1])
        self.N_E = N_E

        # Exact pi0 -> 2 gamma energy transfer matrix (flat dN/dE_gamma = 2/E_pi0 on [0, E_pi0])
        self.G_pi0_E = np.zeros((N_E, N_E))
        for j in range(N_E):
            Ej = self.E[j]
            hi = np.minimum(self.edges[1:], Ej)
            lo = np.minimum(self.edges[:-1], Ej)
            e_ov = np.maximum(0.0, hi**2 - lo**2)
            tot = np.sum(e_ov)
            if tot > 0:
                self.G_pi0_E[:, j] = e_ov / tot

    def build_interaction_matrices(self, params):
        N = self.N_E
        E = self.E
        P_NN   = np.zeros((N, N))
        P_Npi  = np.zeros((N, N))
        P_NK   = np.zeros((N, N))
        P_piN  = np.zeros((N, N))
        P_pipi = np.zeros((N, N))
        P_piK  = np.zeros((N, N))
        P_KN   = np.zeros((N, N))
        P_Kpi  = np.zeros((N, N))
        P_KK   = np.zeros((N, N))
        EM_N   = np.zeros((N, N))
        EM_pi  = np.zeros((N, N))
        EM_K   = np.zeros((N, N))

        kappa_N0    = params.get('kappa_N0', 0.190)
        kappa_pi0   = params.get('kappa_pi0', 0.235)
        kappa_slope = params.get('kappa_slope', 0.0)
        f_diff_N    = params.get('f_diff_N', 0.095)
        f_diff_pi   = params.get('f_diff_pi', 0.095)
        c_EM_N0     = params.get('c_EM_N', 0.278)
        c_EM_pi0    = params.get('c_EM_pi', 0.258)
        p_cx        = params.get('p_cx', 0.14)
        f_K_0       = params.get('f_K', 0.11)
        f_B_0       = params.get('f_B', 0.11)
        Delta_N0    = params.get('Delta_N', 0.355)
        Delta_pi0   = params.get('Delta_pi', 0.325)
        p_spec_N    = params.get('p_spec_N', 4.3)
        p_spec_pi   = params.get('p_spec_pi', 3.4)
        Delta_slope = params.get('Delta_slope', 0.0)

        E_thr_GeV   = params.get('E_thr_GeV', 1.0)
        ramp_mode   = params.get('ramp_mode', 'step')
        d_cEM_N     = params.get('d_cEM_N', 0.0)
        d_cEM_pi    = params.get('d_cEM_pi', 0.0)
        d_fdiff_N   = params.get('d_fdiff_N', 0.0)
        d_fdiff_pi  = params.get('d_fdiff_pi', 0.0)
        d_kap_N     = params.get('d_kap_N', 0.0)
        d_kap_pi    = params.get('d_kap_pi', 0.0)
        d_Delta_N   = params.get('d_Delta_N', 0.0)
        d_Delta_pi  = params.get('d_Delta_pi', 0.0)
        d_fK_N      = params.get('d_fK_N', 0.0)
        d_fK_pi     = params.get('d_fK_pi', 0.0)
        d_fB_N      = params.get('d_fB_N', 0.0)
        d_fB_pi     = params.get('d_fB_pi', 0.0)
        d_pcx       = params.get('d_pcx', 0.0)

        E_ref = 10**9.7  # 5.01 EeV in GeV
        log_span = np.log10(E_ref / E_thr_GeV) if E_thr_GeV > 10.0 else 1.0

        def ramp(Ej):
            if ramp_mode == 'first_int':
                return 1.0 if Ej >= 0.5 * E_ref else 0.0
            if E_thr_GeV <= 10.0:
                return 1.0
            if Ej <= E_thr_GeV:
                return 0.0
            if ramp_mode == 'step':
                return 1.0
            return np.log10(Ej / E_thr_GeV) / log_span

        def add_leading_num(mat, j_in, x_lead, weight):
            if weight <= 0.0:
                return
            E_lead = x_lead * E[j_in]
            if E_lead <= E[0] or j_in == 0:
                mat[0, j_in] += weight * (E_lead / E[0])
                return
            idx = int(np.clip(np.searchsorted(E, E_lead) - 1, 0, j_in - 1))
            if idx == j_in - 1:
                mat[idx, j_in] += weight * (E_lead / E[idx])
            else:
                f = float(np.clip((E_lead - E[idx]) / (E[idx + 1] - E[idx]), 0.0, 1.0))
                mat[idx, j_in]     += weight * (1.0 - f)
                mat[idx + 1, j_in] += weight * f

        def add_leading_E(mat_E, j_in, x_lead, weight):
            if weight <= 0.0:
                return
            E_lead = x_lead * E[j_in]
            if E_lead <= E[0] or j_in == 0:
                mat_E[0, j_in] += weight * E_lead
                return
            idx = int(np.clip(np.searchsorted(E, E_lead) - 1, 0, j_in - 1))
            if idx == j_in - 1:
                mat_E[idx, j_in] += weight * E_lead
            else:
                f = float(np.clip((E_lead - E[idx]) / (E[idx + 1] - E[idx]), 0.0, 1.0))
                mat_E[idx, j_in]     += weight * E_lead * (1.0 - f)
                mat_E[idx + 1, j_in] += weight * E_lead * f

        def continuum_weights(j_in, x_max, Delta, p_spec, E_low_cut=0.35):
            if j_in == 0 or x_max <= 1e-6:
                return np.zeros(N), np.zeros(N), 0.0, 0.0
            Ei = E[:j_in]
            xi = Ei / E[j_in]
            mask = (xi < x_max) & (Ei >= E_low_cut)
            if not np.any(mask):
                w = np.zeros(N)
                e_vec = np.zeros(N)
                e_vec[0] = x_max * E[j_in]
                w[0] = e_vec[0] / E[0]
                return w, e_vec, -x_max * np.log(max(E[0] / E[j_in], 1e-12)), w[0]
            u = xi[mask] / x_max
            e_wt = (u**(1.0 - Delta)) * ((1.0 - u)**p_spec) * self.dlnE[:j_in][mask]
            e_frac = (e_wt / np.sum(e_wt)) * x_max
            e_vec = np.zeros(N)
            e_vec[:j_in][mask] = e_frac * E[j_in]
            w = np.zeros(N)
            w[:j_in][mask] = e_vec[:j_in][mask] / Ei[mask]
            zeta_cont = -float(np.sum(e_frac * np.log(xi[mask])))
            mult_cont = float(np.sum(w[:j_in][mask]))
            return w, e_vec, zeta_cont, mult_cont

        j_ref = int(np.argmin(np.abs(E - E_ref)))
        self.last_1st_int = {}

        q_mults = np.array([0.45, 1.0, 1.55])
        q_wts   = np.array([0.25, 0.50, 0.25])

        for j in range(N):
            Ej = E[j]
            r = ramp(Ej)
            log_ratio = np.log10(Ej / E_ref)
            kN   = float(np.clip(kappa_N0  + kappa_slope * log_ratio + d_kap_N  * r, 0.05, 0.85))
            kpi  = float(np.clip(kappa_pi0 + kappa_slope * log_ratio + d_kap_pi * r, 0.05, 0.85))
            fdN  = float(np.clip(f_diff_N  + d_fdiff_N  * r, 0.0, 0.65))
            fdpi = float(np.clip(f_diff_pi + d_fdiff_pi * r, 0.0, 0.65))
            cN   = float(np.clip(c_EM_N0   + d_cEM_N    * r, 0.02, 0.60))
            cpi  = float(np.clip(c_EM_pi0  + d_cEM_pi   * r, 0.02, 0.60))
            th_B = float(np.clip((Ej - 3.5) / 15.0, 0.0, 1.0))
            th_K = float(np.clip((Ej - 1.5) / 5.0, 0.0, 1.0))
            fKN  = float(np.clip(f_K_0 + d_fK_N  * r, 0.0, 0.70)) * th_K
            fKpi = float(np.clip(f_K_0 + d_fK_pi * r, 0.0, 0.70)) * th_K
            fBN  = float(np.clip(f_B_0 + d_fB_N  * r, 0.0, 0.70)) * th_B
            fBpi = float(np.clip(f_B_0 + d_fB_pi * r, 0.0, 0.70)) * th_B
            pcx  = float(np.clip(p_cx  + d_pcx   * r, 0.0, 0.50))

            DN   = float(np.clip(Delta_N0  + Delta_slope * log_ratio + d_Delta_N  * r, 0.05, 0.60))
            Dpi  = float(np.clip(Delta_pi0 + Delta_slope * log_ratio + d_Delta_pi * r, 0.05, 0.60))
            kd   = 0.96

            # 1. Nucleon-air
            wN_nd, eN_nd = np.zeros(N), np.zeros(N)
            zN_nd, mN_nd, z_lead_N, ln_k_N, k_mean_N = 0.0, 0.0, 0.0, 0.0, 0.0
            for qm, qw in zip(q_mults, q_wts):
                kq = float(np.clip(kN * qm, 0.03, 0.92))
                wt = (1.0 - fdN) * qw
                add_leading_num(P_NN, j, kq, wt)
                wq, eq, zq, mq = continuum_weights(j, 1.0 - kq, DN, p_spec_N)
                wN_nd += wt * wq
                eN_nd += wt * eq
                zN_nd += wt * zq
                mN_nd += wt * mq
                z_lead_N += wt * (-kq * np.log(kq))
                ln_k_N   += wt * np.log(kq)
                k_mean_N += wt * kq

            add_leading_num(P_NN, j, kd, fdN)
            wN_df, eN_df, zN_df, mN_df = continuum_weights(j, 1.0 - kd, DN, p_spec_N)
            wN_tot = wN_nd + fdN * wN_df
            eN_tot = eN_nd + fdN * eN_df
            z_lead_N += fdN * (-kd * np.log(kd))
            ln_k_N   += fdN * np.log(kd)
            k_mean_N += fdN * kd

            had_frac_N = 1.0 - cN
            P_Npi[:, j] += had_frac_N * (1.0 - fKN - fBN) * wN_tot
            P_NK[:, j]  += had_frac_N * fKN * wN_tot
            P_NN[:, j]  += had_frac_N * fBN * wN_tot
            EM_N[:, j]  += cN * eN_tot

            if j == j_ref:
                E_had_out_N = float(np.sum(E * (P_NN[:, j] + P_Npi[:, j] + P_NK[:, j])))
                alpha_had = E_had_out_N / Ej
                z_cont_tot = zN_nd + fdN * zN_df
                zeta_had = z_lead_N + had_frac_N * z_cont_tot
                zeta_EM  = cN * z_cont_tot
                m_had    = 1.0 + had_frac_N * (mN_nd + fdN * mN_df)
                m_tot    = 1.0 + (mN_nd + fdN * mN_df)
                xi_bins  = E[:j] / Ej
                n_had_bins = P_NN[:j, j] + P_Npi[:j, j] + P_NK[:j, j]
                Z_1st = float(np.sum(n_had_bins * (xi_bins**0.927)))
                self.last_1st_int = dict(
                    E_GeV=Ej, alpha_had=alpha_had, zeta_had=zeta_had, zeta_EM=zeta_EM,
                    ln_kel=ln_k_N, kel_mean=k_mean_N, m_had=m_had, m_tot=m_tot,
                    c_EM=cN, Z_1st=Z_1st,
                )

            # 2. Pion-air
            wP_nd, eP_nd = np.zeros(N), np.zeros(N)
            for qm, qw in zip(q_mults, q_wts):
                kq = float(np.clip(kpi * qm, 0.03, 0.92))
                wt = (1.0 - fdpi) * qw
                add_leading_num(P_pipi, j, kq, wt * (1.0 - pcx))
                add_leading_E(EM_pi, j, kq, wt * pcx)
                wq, eq, _, _ = continuum_weights(j, 1.0 - kq, Dpi, p_spec_pi)
                wP_nd += wt * wq
                eP_nd += wt * eq
            add_leading_num(P_pipi, j, kd, fdpi)
            wP_df, eP_df, _, _ = continuum_weights(j, 1.0 - kd, Dpi, p_spec_pi)
            wP_tot = wP_nd + fdpi * wP_df
            eP_tot = eP_nd + fdpi * eP_df
            had_frac_pi = 1.0 - cpi
            P_pipi[:, j] += had_frac_pi * (1.0 - fKpi - fBpi) * wP_tot
            P_piK[:, j]  += had_frac_pi * fKpi * wP_tot
            P_piN[:, j]  += had_frac_pi * fBpi * wP_tot
            EM_pi[:, j]  += cpi * eP_tot

            # 3. Kaon-air
            for qm, qw in zip(q_mults, q_wts):
                kq = float(np.clip(kpi * qm, 0.03, 0.92))
                wt = (1.0 - fdpi) * qw
                add_leading_num(P_KK, j, kq, wt * (1.0 - 0.5 * pcx))
                add_leading_E(EM_K, j, kq, wt * (0.5 * pcx))
            add_leading_num(P_KK, j, kd, fdpi)
            P_Kpi[:, j] += had_frac_pi * (1.0 - fKpi - fBpi) * wP_tot
            P_KK[:, j]  += had_frac_pi * fKpi * wP_tot
            P_KN[:, j]  += had_frac_pi * fBpi * wP_tot
            EM_K[:, j]  += cpi * eP_tot

        # Strict energy conservation test across all bins j >= 1
        e_err_N  = float(np.max(np.abs((np.sum(E[:, None] * (P_NN + P_Npi + P_NK) + EM_N, axis=0) - E)[1:] / E[1:])))
        e_err_pi = float(np.max(np.abs((np.sum(E[:, None] * (P_piN + P_pipi + P_piK) + EM_pi, axis=0) - E)[1:] / E[1:])))
        e_err_K  = float(np.max(np.abs((np.sum(E[:, None] * (P_KN + P_Kpi + P_KK) + EM_K, axis=0) - E)[1:] / E[1:])))
        assert max(e_err_N, e_err_pi, e_err_K) < 1e-12, f"Energy conservation error: {e_err_N}, {e_err_pi}, {e_err_K}"

        G_N  = self.G_pi0_E @ EM_N
        G_pi = self.G_pi0_E @ EM_pi
        G_K  = self.G_pi0_E @ EM_K

        D_pimu = np.zeros((N, N))
        D_Kmu  = np.zeros((N, N))
        for j in range(N):
            Ej = E[j]
            ov = np.maximum(0.0, np.minimum(self.edges[1:], Ej) - np.maximum(self.edges[:-1], R_PI * Ej))
            if np.sum(ov) > 0:
                D_pimu[:, j] = BR_PI_MU * ov / np.sum(ov)
            ov = np.maximum(0.0, np.minimum(self.edges[1:], Ej) - np.maximum(self.edges[:-1], R_K * Ej))
            if np.sum(ov) > 0:
                D_Kmu[:, j] = BR_K_MU_EFF * ov / np.sum(ov)

        return dict(
            P_NN=P_NN, P_Npi=P_Npi, P_NK=P_NK,
            P_piN=P_piN, P_pipi=P_pipi, P_piK=P_piK,
            P_KN=P_KN, P_Kpi=P_Kpi, P_KK=P_KK,
            G_N=G_N, G_pi=G_pi, G_K=G_K,
            D_pimu=D_pimu, D_Kmu=D_Kmu,
            max_energy_err=max(e_err_N, e_err_pi, e_err_K),
        )

    def mellin_eigenvalue_at_E(self, mats, E_eval_GeV=1e7):
        j = int(np.argmin(np.abs(self.E - E_eval_GeV)))
        Ej = self.E[j]
        xi = self.E[:j] / Ej

        def dom_eig(s):
            xs = xi**s
            M = np.array([
                [np.sum(mats['P_NN'][:j, j] * xs) - 1.0,  np.sum(mats['P_piN'][:j, j] * xs),       np.sum(mats['P_KN'][:j, j] * xs)],
                [np.sum(mats['P_Npi'][:j, j] * xs),       np.sum(mats['P_pipi'][:j, j] * xs) - 1., np.sum(mats['P_Kpi'][:j, j] * xs)],
                [np.sum(mats['P_NK'][:j, j] * xs),        np.sum(mats['P_piK'][:j, j] * xs),       np.sum(mats['P_KK'][:j, j] * xs) - 1.],
            ])
            return float(np.max(np.real(np.linalg.eigvals(M))))

        return float(brentq(dom_eig, 0.70, 0.999))

    def run_shower(self, E0_GeV, theta_deg, params, mats=None, dX=5.0, A=1, const_rho=None):
        if mats is None:
            mats = self.build_interaction_matrices(params)
        N = self.N_E
        E = self.E

        scale_p  = params.get('scale_sig_p', 1.0)
        scale_pi = params.get('scale_sig_pi', 1.0)
        lam_N  = mfp_gcm2(sigma_p_air_mb(E, scale_p=scale_p))
        lam_pi = mfp_gcm2(sigma_pi_air_mb(E, scale_pi=scale_pi))
        lam_K  = mfp_gcm2(sigma_K_air_mb(E, scale_pi=scale_pi))
        inv_lam_N, inv_lam_pi, inv_lam_K = 1.0 / lam_N, 1.0 / lam_pi, 1.0 / lam_K

        E_nuc = E0_GeV / A
        nN, npi, nK, nmu = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)
        idx = int(np.clip(np.searchsorted(E, E_nuc) - 1, 0, N - 2))
        f = float(np.clip((E_nuc - E[idx]) / (E[idx + 1] - E[idx]), 0.0, 1.0))
        nN[idx], nN[idx + 1] = A * (1.0 - f), A * f

        X_gr = X_VERT_AUGER / np.cos(np.radians(theta_deg))
        X_end = max(X_gr, 1200.0)
        n_steps = int(np.ceil(X_end / dX))

        dE_gamma_inject = np.zeros((n_steps, N))
        dN_mu_prod_1    = np.zeros(n_steps)
        Nmu_prod_tot_1  = 0.0

        dEdX = dEdX_mu_GeV(E)
        E_after = E - dEdX * dX
        mu_shift_idx = np.searchsorted(E, E_after) - 1

        k_gr = int(round(X_gr / dX))
        Nmu_at_gr = None

        M_NN   = mats['P_NN']   * inv_lam_N[None, :]
        M_Npi  = mats['P_Npi']  * inv_lam_N[None, :]
        M_NK   = mats['P_NK']   * inv_lam_N[None, :]
        M_piN  = mats['P_piN']  * inv_lam_pi[None, :]
        M_pipi = mats['P_pipi'] * inv_lam_pi[None, :]
        M_piK  = mats['P_piK']  * inv_lam_pi[None, :]
        M_KN   = mats['P_KN']   * inv_lam_K[None, :]
        M_Kpi  = mats['P_Kpi']  * inv_lam_K[None, :]
        M_KK   = mats['P_KK']   * inv_lam_K[None, :]
        MG_N   = mats['G_N']    * inv_lam_N[None, :]
        MG_pi  = mats['G_pi']   * inv_lam_pi[None, :]
        MG_K   = mats['G_K']    * inv_lam_K[None, :]
        D_pimu = mats['D_pimu']
        D_Kmu  = mats['D_Kmu']
        mask_03 = E >= 0.3
        mask_1  = E >= 1.0
        mask_5  = E >= 5.0

        for k in range(n_steps):
            X_mid = (k + 0.5) * dX
            rho = rho_air_gcm3(X_mid, theta_deg, const_rho=const_rho)
            inv_ldec_pi = M_PI / (E * CTAU_PI * rho)
            inv_ldec_K  = M_K  / (E * CTAU_K_EFF * rho)
            inv_ldec_mu = M_MU / (E * CTAU_MU * rho)

            rate_N  = inv_lam_N
            rate_pi = inv_lam_pi + inv_ldec_pi
            rate_K  = inv_lam_K  + inv_ldec_K

            dt_N  = (1.0 - np.exp(-rate_N  * dX)) / rate_N
            dt_pi = (1.0 - np.exp(-rate_pi * dX)) / rate_pi
            dt_K  = (1.0 - np.exp(-rate_K  * dX)) / rate_K

            int_N, int_pi, int_K = nN * dt_N, npi * dt_pi, nK * dt_K
            dE_gamma_inject[k, :] = MG_N @ int_N + MG_pi @ int_pi + MG_K @ int_K

            gain_N  = M_NN @ int_N + M_piN @ int_pi + M_KN @ int_K
            gain_pi = M_Npi @ int_N + M_pipi @ int_pi + M_Kpi @ int_K
            gain_K  = M_NK @ int_N + M_piK @ int_pi + M_KK @ int_K

            mu_prod = D_pimu @ (int_pi * inv_ldec_pi) + D_Kmu @ (int_K * inv_ldec_K)
            dN_mu_prod_1[k] = np.sum(mu_prod[mask_1])
            if k < k_gr:
                Nmu_prod_tot_1 += float(np.sum(mu_prod[mask_1]))

            nN  = nN  * np.exp(-rate_N  * dX) + gain_N
            npi = npi * np.exp(-rate_pi * dX) + gain_pi
            nK  = nK  * np.exp(-rate_K  * dX) + gain_K

            surv_mu = np.exp(-inv_ldec_mu * dX)
            nmu_dec = nmu * surv_mu + mu_prod * np.exp(-0.5 * inv_ldec_mu * dX)
            nmu_new = np.zeros(N)
            valid = E_after > self.edges[0]
            idx_v = np.clip(mu_shift_idx[valid], 0, N - 2)
            f_hi  = np.clip((E_after[valid] - E[idx_v]) / (E[idx_v + 1] - E[idx_v]), 0.0, 1.0)
            np.add.at(nmu_new, idx_v,     nmu_dec[valid] * (1.0 - f_hi))
            np.add.at(nmu_new, idx_v + 1, nmu_dec[valid] * f_hi)
            nmu = nmu_new

            if k + 1 == k_gr:
                Nmu_at_gr = (float(np.sum(nmu[mask_03])), float(np.sum(nmu[mask_1])), float(np.sum(nmu[mask_5])))

        k_m = int(np.argmax(dN_mu_prod_1))
        if 1 <= k_m < n_steps - 1:
            y0, y1, y2 = dN_mu_prod_1[k_m - 1], dN_mu_prod_1[k_m], dN_mu_prod_1[k_m + 1]
            dk = 0.5 * (y0 - y2) / (y0 - 2.0 * y1 + y2)
            Xmu_max = (k_m + 0.5 + dk) * dX
        else:
            Xmu_max = (k_m + 0.5) * dX

        X_eval = np.linspace(150.0, 1150.0, 201)
        N_e_prof = np.zeros_like(X_eval)
        y_gam = np.maximum(np.log(E / EC_EM), 1.0)
        em_tot = float(np.sum(dE_gamma_inject))
        active_i = np.where((E > 2.0 * EC_EM) & (np.sum(dE_gamma_inject, axis=0) > 1e-6 * em_tot))[0]
        X_k_arr = (np.arange(n_steps) + 0.5) * dX
        yi_act = y_gam[active_i][None, :]
        for k in range(n_steps):
            row = dE_gamma_inject[k, active_i]
            if np.sum(row) < 1e-7 * em_tot:
                continue
            dt = (X_eval - X_k_arr[k]) / X0_EM
            pos = dt > 0.2
            if not np.any(pos):
                continue
            t = dt[pos][:, None]
            s_age = 3.0 * t / (t + 2.0 * yi_act)
            Ne_per_GeV = (0.31 / (EC_EM * np.sqrt(yi_act))) * np.exp(
                np.clip(t * (1.0 - 1.5 * np.log(s_age)) - yi_act, -100.0, 50.0)
            )
            N_e_prof[pos] += Ne_per_GeV @ row

        kx = int(np.argmax(N_e_prof))
        if 1 <= kx < len(X_eval) - 1:
            y0, y1, y2 = N_e_prof[kx - 1], N_e_prof[kx], N_e_prof[kx + 1]
            dk = 0.5 * (y0 - y2) / (y0 - 2.0 * y1 + y2)
            Xmax = X_eval[kx] + dk * (X_eval[1] - X_eval[0])
        else:
            Xmax = X_eval[kx]

        return dict(
            Xmax=float(Xmax), Xmu_max=float(Xmu_max),
            Nmu_03=Nmu_at_gr[0], Nmu_1=Nmu_at_gr[1], Nmu_5=Nmu_at_gr[2],
            Nmu_prod_1=Nmu_prod_tot_1,
            X_gr=X_gr, first_int=dict(self.last_1st_int),
            em_frac_tot=em_tot / E0_GeV,
        )


def main():
    t0 = time.time()

    # ==========================================================================
    # SECTION 1: EXACT MARKOV-KREIN / ECT THEOREM & 2607.22323 AUDIT
    # ==========================================================================
    print("=" * 96)
    print("SECTION 1: EXACT MARKOV-KREIN 3-MOMENT BOUNDS & AUDIT OF PIERRE AUGER arXiv:2607.22323")
    print("=" * 96)

    w4_0 = verify_ect_wronskians(0.927)
    verify_ect_wronskians(0.925)
    verify_ect_wronskians(0.928)
    print(f"ECT system {{1, t, exp((1-beta)*t), exp(t)}} Wronskian check PASSED: W4(0; beta=0.927) = {w4_0:.6e} > 0")

    # Published 6-model values at E0 = 10^18.7 eV, theta = 55 deg from arXiv:2607.22323 Table 1 & Figs. 1-2
    # and beta from Cazon, Conceicao, Riehn (arXiv:1803.05699 Table 1)
    models_2607 = {
        'EPOS-LHC-R':    dict(Xmax=807.03, lnNmu=16.70570, alpha=0.81085, zh=1.86, ze=0.64, lnkel=-1.27, lnkm=-6.53, beta=0.927),
        'EPOS-LHC':      dict(Xmax=789.69, lnNmu=16.55775, alpha=0.79275, zh=2.01, ze=0.70, lnkel=-1.44, lnkm=-6.94, beta=0.927),
        'QGSJet-III.01': dict(Xmax=786.88, lnNmu=16.48542, alpha=0.79001, zh=2.15, ze=0.78, lnkel=-1.56, lnkm=-7.11, beta=0.925),
        'QGSJet-II.04':  dict(Xmax=775.32, lnNmu=16.48283, alpha=0.78657, zh=2.25, ze=0.85, lnkel=-1.69, lnkm=-7.31, beta=0.925),
        'Sibyll 2.3e':   dict(Xmax=799.83, lnNmu=16.53208, alpha=0.81440, zh=1.78, ze=0.61, lnkel=-1.16, lnkm=-6.69, beta=0.928),
        'Sibyll 2.3d':   dict(Xmax=799.45, lnNmu=16.55220, alpha=0.81463, zh=1.77, ze=0.61, lnkel=-1.15, lnkm=-6.73, beta=0.928),
    }
    data_2607 = {
        'EPOS-LHC':     dict(Xmax=811.69, lnNmu=16.69647, alpha=0.82080, zh=1.67, ze=0.55, lnkel=-1.05, lnkm=-6.41, beta=0.927,
                             dX_stat=3.0, dX_sys_p=11.0, dX_sys_m=14.0),
        'QGSJet-II.04': dict(Xmax=822.32, lnNmu=16.63760, alpha=0.83177, zh=1.50, ze=0.47, lnkel=-0.87, lnkm=-6.15, beta=0.925,
                             dX_stat=2.0, dX_sys_p=9.0,  dX_sys_m=11.0),
        'Sibyll 2.3d':  dict(Xmax=828.45, lnNmu=16.68279, alpha=0.83811, zh=1.41, ze=0.42, lnkel=-0.76, lnkm=-5.99, beta=0.928,
                             dX_stat=2.0, dX_sys_p=10.0, dX_sys_m=13.0),
    }

    xs  = np.array([m['Xmax'] for m in models_2607.values()])
    al  = np.array([m['alpha'] for m in models_2607.values()])
    zh  = np.array([m['zh'] for m in models_2607.values()])
    lk  = np.array([m['lnkel'] for m in models_2607.values()])
    lkm = np.array([m['lnkm'] for m in models_2607.values()])

    slope_az, int_az = np.polyfit(zh, al, 1)
    r_az = float(np.corrcoef(zh, al)[0, 1])
    m_a,  b_a  = np.polyfit(al,  xs, 1)
    m_z,  b_z  = np.polyfit(zh,  xs, 1)
    m_k,  b_k  = np.polyfit(lk,  xs, 1)
    m_km, b_km = np.polyfit(lkm, xs, 1)
    sig_res_a = float(np.std(xs - (m_a * al + b_a), ddof=0))
    sig_res_z = float(np.std(xs - (m_z * zh + b_z), ddof=0))
    null_ratio = (1.0 / m_a) / (-1.0 / m_z)

    print(f"Inter-model <alpha_had> vs <zeta_had>: slope = {slope_az:.5f}, Pearson r = {r_az:.4f}")
    print(f"Calibration lines: <Xmax> = {m_a:+.2f}*<alpha_had> + {b_a:.2f} (std={sig_res_a:.2f} g/cm2)")
    print(f"                   <Xmax> = {m_z:+.2f}*<zeta_had>  + {b_z:.2f} (std={sig_res_z:.2f} g/cm2)")
    print(f"Null-manifold slope ratio [d<alpha>/dX]/[-d<zeta>/dX] = {null_ratio:.5f} (compare 1-beta = 0.072-0.075)")
    print(f"Suppression factor C_Mellin^(1)(beta=0.927) along universal Xmax curve = {1.0 - 0.073 / null_ratio:+.4f}")

    print("\nExact Markov-Krein sandwich [Z_LB, Z_UB] for all 6 models & 3 Data+Model shifts:")
    print(f"{'Model/Data':18s} | {'alpha':>7s} | {'zeta':>5s} | {'m_g':>5s} | {'Z_LB':>6s} | {'Z_UB(m)':>7s} | {'Z_UB(2m)':>8s} | {'t*':>5s}")
    for name, m in models_2607.items():
        mg = np.exp(m['lnkel'] - m['lnkm'])
        lb, ub1, ts, _ = markov_krein_bounds(m['alpha'], m['zh'], mg, m['beta'])
        _,  ub2, _,  _ = markov_krein_bounds(m['alpha'], m['zh'], 2.0 * mg, m['beta'])
        print(f"{name:18s} | {m['alpha']:7.5f} | {m['zh']:5.2f} | {mg:5.1f} | {lb:6.4f} | {ub1:7.4f} | {ub2:8.4f} | {ts:5.2f}")
    for name, m in data_2607.items():
        mg = np.exp(m['lnkel'] - m['lnkm'])
        lb, ub1, ts, _ = markov_krein_bounds(m['alpha'], m['zh'], mg, m['beta'])
        _,  ub2, _,  _ = markov_krein_bounds(m['alpha'], m['zh'], 2.0 * mg, m['beta'])
        print(f"{'Data+'+name:18s} | {m['alpha']:7.5f} | {m['zh']:5.2f} | {mg:5.1f} | {lb:6.4f} | {ub1:7.4f} | {ub2:8.4f} | {ts:5.2f}")

    print("\nShifts Nominal -> Data+Model (with correlated FD/Xmax systematic band):")
    for name in ['EPOS-LHC', 'QGSJet-II.04', 'Sibyll 2.3d']:
        m0, m1 = models_2607[name], data_2607[name]
        b = m0['beta']
        mg0 = np.exp(m0['lnkel'] - m0['lnkm'])
        mg1 = np.exp(m1['lnkel'] - m1['lnkm'])
        lb0, ub0_1, _, _ = markov_krein_bounds(m0['alpha'], m0['zh'], mg0, b)
        _,   ub0_2, _, _ = markov_krein_bounds(m0['alpha'], m0['zh'], 2.0 * mg0, b)
        lb1, ub1_1, _, _ = markov_krein_bounds(m1['alpha'], m1['zh'], mg1, b)
        _,   ub1_2, _, _ = markov_krein_bounds(m1['alpha'], m1['zh'], 2.0 * mg1, b)
        _,   ub1_5, _, _ = markov_krein_bounds(m1['alpha'], m1['zh'], 5.0 * mg1, b)

        da = m1['alpha'] - m0['alpha']
        dz = m1['zh'] - m0['zh']
        dZ_lin = da + (1.0 - b) * dz
        dZ_lb = lb1 - lb0
        dZ_ub2 = ub1_2 - ub0_2
        g_2607 = (m1['lnNmu'] - m0['lnNmu']) / np.log(m1['alpha'] / m0['alpha'])
        R_mu_req = np.exp(m1['lnNmu'] - m0['lnNmu'])

        # Correlated systematic shift along calibration lines
        dZ_lb_sys, dZ_ub_sys = [], []
        for shift in [-m1['dX_sys_m'], +m1['dX_sys_p']]:
            X_s = m1['Xmax'] + shift
            a_s = (X_s - b_a) / m_a
            z_s = (X_s - b_z) / m_z
            mg_s = np.exp((X_s - b_k) / m_k - (X_s - b_km) / m_km)
            lbs, ubs, _, _ = markov_krein_bounds(a_s, z_s, 2.0 * mg_s, b)
            dZ_lb_sys.append(lbs - lb0)
            dZ_ub_sys.append(ubs - ub0_2)

        sig_uncorr = float(np.hypot(sig_res_a / abs(m_a), (1.0 - b) * sig_res_z / abs(m_z)))
        assert dZ_lb < 0.0 and dZ_ub2 < 0.0, f"Expected negative Z shift for {name}"
        if name in ('QGSJet-II.04', 'Sibyll 2.3d'):
            assert max(dZ_lb_sys) < 0.0 and max(dZ_ub_sys) < 0.0

        print(f"  {name:12s}: da={da:+.5f} ({da/m0['alpha']*100:+.2f}%), dz={dz:+.2f}, R_mu_req={R_mu_req:.4f}, g_2607={g_2607:.2f}")
        print(f"    dZ_lin={dZ_lin:+.5f} (C_1={dZ_lin/da:+.3f}), dZ_LB={dZ_lb:+.5f} ({dZ_lb/lb0*100:+.2f}%), dZ_UB(2m)={dZ_ub2:+.5f} ({dZ_ub2/ub0_2*100:+.2f}%)")
        print(f"    Correlated syst dZ_LB in [{min(dZ_lb_sys):+.5f}, {max(dZ_lb_sys):+.5f}], dZ_UB(2m) in [{min(dZ_ub_sys):+.5f}, {max(dZ_ub_sys):+.5f}], fit-scatter=+/-{sig_uncorr:.4f}")
        print(f"    Z_UB(Data,5m)={ub1_5:.4f} (vs Z_LB(Nom)={lb0:.4f}, Z_UB(Nom,2m)={ub0_2:.4f})")

    print("\nEmpirical inter-model amplification g_emp = d(ln Nmu)/d(ln alpha_had) inside 2607.22323 Fig. 2:")
    for a_n, b_n in [('EPOS-LHC', 'Sibyll 2.3d'), ('EPOS-LHC', 'Sibyll 2.3e'),
                     ('QGSJet-II.04', 'Sibyll 2.3d'), ('QGSJet-II.04', 'Sibyll 2.3e'),
                     ('QGSJet-II.04', 'QGSJet-III.01'), ('EPOS-LHC', 'EPOS-LHC-R')]:
        ma, mb = models_2607[a_n], models_2607[b_n]
        dlna = np.log(mb['alpha'] / ma['alpha'])
        dlnN = mb['lnNmu'] - ma['lnNmu']
        print(f"  {a_n:13s} -> {b_n:13s}: dln(alpha)={dlna:+.4f}, dzeta={mb['zh']-ma['zh']:+.2f}, dln(Nmu)={dlnN:+.4f}, g_emp={dlnN/dlna:+.2f}")

    # ==========================================================================
    # SECTION 2: EXACT PION-CASCADE ELASTICITY SIGN-REVERSAL THEOREM
    # ==========================================================================
    print("\n" + "=" * 96)
    print("SECTION 2: EXACT PION-CASCADE ELASTICITY SIGN-REVERSAL THEOREM")
    print("=" * 96)
    beta_ref = 0.927
    # Verify analytical derivative against finite-difference on exact Z_pi(kap) = (1-pcx)*kap^b + (1-cEM)*(1-kap)^b*M
    for kap in [0.15, 0.20, 0.25, 0.30, 0.35]:
        pcx_crit = 1.0 - kap**(1.0 - beta_ref)
        dZ_0  = pion_elasticity_derivative(kap, 0.00, beta_ref)
        dZ_14 = pion_elasticity_derivative(kap, 0.14, beta_ref)
        dZ_25 = pion_elasticity_derivative(kap, 0.25, beta_ref)
        # Finite-difference check at p_cx = 0.14
        eps = 1e-6
        M_eff = (1.0 - 0.86 * (kap**beta_ref)) / ((1.0 - kap)**beta_ref)
        Z_plus  = 0.86 * ((kap + eps)**beta_ref) + ((1.0 - kap - eps)**beta_ref) * M_eff
        Z_minus = 0.86 * ((kap - eps)**beta_ref) + ((1.0 - kap + eps)**beta_ref) * M_eff
        dZ_fd = (Z_plus - Z_minus) / (2.0 * eps)
        assert abs(dZ_fd - dZ_14) < 1e-8
        assert dZ_14 < 0.0 and dZ_25 < 0.0 and dZ_0 > 0.0
        print(f"  kappa_pi={kap:.2f}: p_cx^crit={pcx_crit:.4f} | dZ_pi/dkap: p_cx=0 -> {dZ_0:+.4f}, p_cx=0.14 -> {dZ_14:+.4f}, p_cx=0.25 -> {dZ_25:+.4f}")

    # ==========================================================================
    # SECTION 3: ENERGY-SCALE & COMPOSITION JACOBIAN + WHISP SLOPE REVISION
    # ==========================================================================
    print("\n" + "=" * 96)
    print("SECTION 3: ENERGY-SCALE / COMPOSITION JACOBIAN & WHISP SLOPE REVISION")
    print("=" * 96)
    ln56 = np.log(56.0)
    dX_pFe = 102.8  # Sibyll 2.3d p-Fe separation at 5 EeV (arXiv:2601.12422 Table 1: 797.8 - 695.0)
    for name, dX, b, R24_55, R16, R21, b_whisp in [
        ('EPOS-LHC',     22.0, 0.927, 1.16, 1.33, 1.35, (0.23, 0.29)),
        ('QGSJet-II.04', 47.0, 0.925, 1.18, 1.61, 1.43, (0.22, 0.25)),
        ('Sibyll 2.3d',  29.0, 0.928, 1.15, None, 1.26, None),
    ]:
        dlnA = dX * ln56 / dX_pFe
        R_comp = np.exp((1.0 - b) * dlnA)
        print(f"  {name:12s}: dXmax=+{dX:2.0f} g/cm2 -> d<lnA>=+{dlnA:.2f} -> R_comp={R_comp:.3f}, R_comp*R_had(55)={R_comp*R24_55:.3f} (2021 inclined={R21:.2f}, 2016={R16})")
        if b_whisp is not None:
            conv = (1.0 - b) * ln56 / np.log(10.0)
            for er in [0.0, 4.0, 8.0]:
                db_c = er / dX_pFe
                print(f"    d(dXmax)/dlogE=+{er:.0f} g/cm2/dec: db_comp={db_c:.3f} -> b_res=[{b_whisp[0]-db_c:.3f}, {b_whisp[1]-db_c:.3f}], dbeta_res=[{conv*(b_whisp[0]-db_c):.4f}, {conv*(b_whisp[1]-db_c):.4f}]")

    for b_val in [0.22, 0.25, 0.29]:
        dlnE_dec = (1.0 - 0.926) * ln56 / 0.926 * b_val
        print(f"  Pure energy-scale drift for WHISP b={b_val:.2f}: dln(R_E)/dlog10E = +{dlnE_dec*100:.2f}%/dec (+{(np.exp(3*dlnE_dec)-1)*100:.1f}% over 3 dec)")

    # ==========================================================================
    # SECTION 4: FULL BOLTZMANN CASCADE SOLVER, ZENITH/MPD & SENSITIVITY CHECKS
    # ==========================================================================
    print("\n" + "=" * 96)
    print("SECTION 4: FULL MULTI-SPECIES BOLTZMANN CASCADE SOLVER & SENSITIVITY MATRIX")
    print("=" * 96)
    solver = HadronicCascadeSolver(E_min=0.2, E_max=10**11.2, N_E=200)
    E0 = 10**9.7  # 5.01 EeV in GeV
    base = dict(
        kappa_N0=0.190, kappa_pi0=0.235, kappa_slope=0.0,
        f_diff_N=0.095, f_diff_pi=0.095,
        c_EM_N=0.278, c_EM_pi=0.258, p_cx=0.14,
        f_K=0.11, f_B=0.11,
        Delta_N=0.355, Delta_pi=0.325, p_spec_N=4.3, p_spec_pi=3.4,
        Delta_slope=0.0,
    )
    m0 = solver.build_interaction_matrices(base)
    r55_0  = solver.run_shower(E0, 55.0, base, mats=m0)
    r28_0  = solver.run_shower(E0, 28.0, base, mats=m0)
    r55_hi = solver.run_shower(E0 * 10.0, 55.0, base, mats=m0)
    r55_lo = solver.run_shower(E0 / 10.0, 55.0, base, mats=m0)
    r55_Fe = solver.run_shower(E0, 55.0, base, mats=m0, A=56)

    # Constant-density Mellin eigenvalue unit test
    rc_hi = solver.run_shower(E0 * 10.0, 55.0, base, mats=m0, const_rho=4e-4)
    rc_lo = solver.run_shower(E0 / 10.0, 55.0, base, mats=m0, const_rho=4e-4)
    beta_const = float(np.log(rc_hi['Nmu_prod_1'] / rc_lo['Nmu_prod_1']) / np.log(100.0))
    beta_mel0  = solver.mellin_eigenvalue_at_E(m0, E_eval_GeV=1e7)
    beta_gr0   = float(np.log(r55_hi['Nmu_1'] / r55_lo['Nmu_1']) / np.log(100.0))
    D10_0      = (r55_hi['Xmax'] - r55_lo['Xmax']) / 2.0
    fi0        = r55_0['first_int']
    assert abs(beta_const - beta_mel0) < 0.002, f"Unit test failed: {beta_const} vs {beta_mel0}"

    print(f"Energy conservation max rel error: {m0['max_energy_err']:.2e} (< 1e-12 PASSED)")
    print(f"Constant-density Mellin unit test: beta_prod={beta_const:.4f} vs beta_Mellin={beta_mel0:.4f} (diff={beta_const-beta_mel0:+.4f} PASSED)")
    print(f"Baseline (EPOS-LHC-calibrated @ 10^18.7 eV, 55 deg): alpha_had={fi0['alpha_had']:.4f}, zeta_had={fi0['zeta_had']:.3f}, zeta_EM={fi0['zeta_EM']:.3f}")
    print(f"  Xmax(p)={r55_0['Xmax']:.1f}, Xmax(Fe)={r55_Fe['Xmax']:.1f} (p-Fe={r55_0['Xmax']-r55_Fe['Xmax']:.1f}), D10={D10_0:.1f} g/cm2/dec, Xmu_max(p)={r55_0['Xmu_max']:.1f} g/cm2")
    print(f"  ln Nmu(>1GeV)={np.log(r55_0['Nmu_1']):.4f}, Fe/p Nmu={r55_Fe['Nmu_1']/r55_0['Nmu_1']:.3f}, beta_gr={beta_gr0:.4f}, EM_frac={r55_0['em_frac_tot']:.4f}")

    # Precompute alternative p_cx baselines for apples-to-apples comparisons
    alt_pcx = {}
    for pcx_v in [0.00, 0.25]:
        bp = dict(base, p_cx=pcx_v)
        bm = solver.build_interaction_matrices(bp)
        alt_pcx[pcx_v] = (
            solver.run_shower(E0, 55.0, bp, mats=bm),
            solver.run_shower(E0, 28.0, bp, mats=bm),
            solver.mellin_eigenvalue_at_E(bm, 1e7),
        )

    E_grid = [10**7.5, 10**8.5, 10**9.7, 10**10.5]  # 10^16.5 .. 10^19.5 eV
    logE_eV = np.array([16.5, 17.5, 18.7, 19.5])
    Nmu0_E = np.array([solver.run_shower(Eg, 55.0, base, mats=m0)['Nmu_1'] for Eg in E_grid])
    dln_pFe = float(np.log(r55_Fe['Nmu_1'] / Nmu0_E[2]))

    scenarios = [
        ("Diff +0.14 (1st-int only)",                dict(d_fdiff_N=+0.14, ramp_mode='first_int'), True),
        ("Diff +0.14 (all-gen, >1PeV step)",         dict(d_fdiff_N=+0.14, d_fdiff_pi=+0.14, E_thr_GeV=1e6, ramp_mode='step'), True),
        ("Diff +0.14 (all-gen, all-E)",              dict(d_fdiff_N=+0.14, d_fdiff_pi=+0.14), True),
        ("Elast +0.11 (1st-int only)",               dict(d_kap_N=+0.11, ramp_mode='first_int'), False),
        ("Elast +0.11 (all-gen, p_cx=0.14)",         dict(d_kap_N=+0.11, d_kap_pi=+0.11), True),
        ("Elast +0.11 (all-gen, p_cx=0.25)",         dict(d_kap_N=+0.11, d_kap_pi=+0.11, p_cx=0.25), False),
        ("Elast +0.11 (all-gen, p_cx=0.00)",         dict(d_kap_N=+0.11, d_kap_pi=+0.11, p_cx=0.00), False),
        ("Elast +0.11 (log-ramp >1PeV, p=0.14)",     dict(d_kap_N=+0.11, d_kap_pi=+0.11, E_thr_GeV=1e6, ramp_mode='log'), False),
        ("Harder spec dDelta=-0.06 (all-gen)",       dict(d_Delta_N=-0.06, d_Delta_pi=-0.06), False),
        ("sigma_p-air -8% (ATLAS pO)",               dict(scale_sig_p=0.92), True),
        ("sigma_pi-air -12% (EPOS-LHC-R)",           dict(scale_sig_pi=0.88), True),
        ("c_EM -0.036 (1st-int only)",               dict(d_cEM_N=-0.036, ramp_mode='first_int'), False),
        ("c_EM -0.036 rho0-like (all-gen)",          dict(d_cEM_N=-0.036, d_cEM_pi=-0.036), True),
        ("c_EM -0.036 pi-air ONLY (all-E)",          dict(d_cEM_pi=-0.036), False),
        ("c_EM -0.055 (>1PeV step)",                 dict(d_cEM_N=-0.055, d_cEM_pi=-0.055, E_thr_GeV=1e6, ramp_mode='step'), True),
        ("c_EM -0.036 + Baryon +0.12 (all-E)",       dict(d_cEM_N=-0.036, d_cEM_pi=-0.036, d_fB_N=+0.12, d_fB_pi=+0.12), False),
        ("c_EM -0.036 + Kaon +0.12 (all-E)",         dict(d_cEM_N=-0.036, d_cEM_pi=-0.036, d_fK_N=+0.12, d_fK_pi=+0.12), False),
        ("Two-Sector A: sig_p-8%+cEM-0.055(>1PeV)+B",dict(scale_sig_p=0.92, d_cEM_N=-0.055, d_cEM_pi=-0.055, E_thr_GeV=1e6, ramp_mode='step', f_B=0.21), True),
        ("Two-Sector B: p-air+cEM-0.055(>1PeV)+B",   dict(scale_sig_p=0.92, d_fdiff_N=+0.12, d_kap_N=+0.08, d_cEM_N=-0.055, d_cEM_pi=-0.055, E_thr_GeV=1e6, ramp_mode='step', f_B=0.21), True),
        ("Two-Sector C: sig_p-8%+cEM-0.075(log>40P)+B", dict(scale_sig_p=0.92, d_cEM_N=-0.075, d_cEM_pi=-0.075, E_thr_GeV=4e7, ramp_mode='log', f_B=0.21), True),
        ("EPOS-LHC-R-like (sig_pi-12%,df,dk,cEM,fB-)", dict(scale_sig_p=0.95, scale_sig_pi=0.88, d_fdiff_N=+0.08, d_fdiff_pi=+0.08,
                                                            d_kap_N=+0.05, d_kap_pi=+0.05, d_cEM_N=-0.020, d_cEM_pi=-0.020, d_fB_N=-0.04, d_fB_pi=-0.04), True),
    ]

    print(f"\n{'Scenario':45s} | {'da':>7s} | {'dz':>6s} | {'dXmax':>6s} | {'dXmu':>6s} | {'R55':>5s} | {'R28':>5s} | {'28/55':>5s} | {'dbeta':>7s} | {'b_W':>6s}")
    print("-" * 124)
    results_map = {}
    for label, mods, do_whisp in scenarios:
        p = dict(base, **mods)
        mats = solver.build_interaction_matrices(p)
        r55 = solver.run_shower(E0, 55.0, p, mats=mats)
        r28 = solver.run_shower(E0, 28.0, p, mats=mats)
        b_mel = solver.mellin_eigenvalue_at_E(mats, 1e7)

        if 'p_cx' in mods and mods['p_cx'] in alt_pcx:
            ref55, ref28, ref_b = alt_pcx[mods['p_cx']]
        else:
            ref55, ref28, ref_b = r55_0, r28_0, beta_mel0

        da  = r55['first_int']['alpha_had'] - ref55['first_int']['alpha_had']
        dz  = r55['first_int']['zeta_had']  - ref55['first_int']['zeta_had']
        dX  = r55['Xmax'] - ref55['Xmax']
        dXm = r55['Xmu_max'] - ref55['Xmu_max']
        R55 = r55['Nmu_1'] / ref55['Nmu_1']
        R28 = r28['Nmu_03'] / ref28['Nmu_03']
        rat = R28 / (r55['Nmu_03'] / ref55['Nmu_03'])
        db  = b_mel - ref_b

        if do_whisp:
            Nmu_E = np.array([solver.run_shower(Eg, 55.0, p, mats=mats)['Nmu_1'] for Eg in E_grid])
            b_W = float(np.polyfit(logE_eV, np.log(Nmu_E / Nmu0_E) / dln_pFe, 1)[0])
            b_str = f"{b_W:+6.3f}"
        else:
            b_W = None
            b_str = "   ---"

        results_map[label] = dict(da=da, dz=dz, dX=dX, dXm=dXm, R55=R55, R28=R28, rat=rat, db=db, b_W=b_W)
        print(f"{label:45s} | {da:+7.4f} | {dz:+6.3f} | {dX:+6.1f} | {dXm:+6.1f} | {R55:5.3f} | {R28:5.3f} | {rat:5.3f} | {db:+7.4f} | {b_str}")

    # Key physics assertions
    assert results_map["Elast +0.11 (all-gen, p_cx=0.14)"]['db'] < 0.0
    assert results_map["Elast +0.11 (all-gen, p_cx=0.25)"]['db'] < 0.0
    assert results_map["Elast +0.11 (all-gen, p_cx=0.00)"]['db'] > 0.0
    assert results_map["Elast +0.11 (all-gen, p_cx=0.14)"]['b_W'] < 0.02
    assert results_map["Diff +0.14 (all-gen, all-E)"]['b_W'] < 0.05
    assert results_map["Diff +0.14 (all-gen, all-E)"]['rat'] < 0.90
    assert results_map["sigma_pi-air -12% (EPOS-LHC-R)"]['rat'] < 0.92
    assert results_map["EPOS-LHC-R-like (sig_pi-12%,df,dk,cEM,fB-)"]['rat'] < 0.85
    assert results_map["c_EM -0.036 rho0-like (all-gen)"]['dz'] > 0.0
    assert results_map["c_EM -0.036 rho0-like (all-gen)"]['db'] > 0.012
    assert results_map["c_EM -0.036 + Baryon +0.12 (all-E)"]['rat'] > 1.05
    assert results_map["Two-Sector A: sig_p-8%+cEM-0.055(>1PeV)+B"]['rat'] > 1.04
    assert results_map["Two-Sector C: sig_p-8%+cEM-0.075(log>40P)+B"]['b_W'] > 0.22

    # Grid convergence & 3-generator baseline sensitivity checks
    print("\nSensitivity checks (grid resolution, depth step, and QGSJet-II.04 / Sibyll 2.3d baselines):")
    grid_R55_c = []
    for NE_t, dX_t in [(160, 5.0), (200, 5.0), (260, 2.5)]:
        sv = HadronicCascadeSolver(E_min=0.2, E_max=10**11.2, N_E=NE_t)
        mb0 = sv.build_interaction_matrices(base)
        rb0 = sv.run_shower(E0, 55.0, base, mats=mb0, dX=dX_t)
        bm0 = sv.mellin_eigenvalue_at_E(mb0, 1e7)
        pe = dict(base, d_kap_N=+0.11, d_kap_pi=+0.11)
        me = sv.build_interaction_matrices(pe)
        re55 = sv.run_shower(E0, 55.0, pe, mats=me, dX=dX_t)
        bme = sv.mellin_eigenvalue_at_E(me, 1e7)
        pc = dict(base, d_cEM_N=-0.036, d_cEM_pi=-0.036)
        mc = sv.build_interaction_matrices(pc)
        rc55 = sv.run_shower(E0, 55.0, pc, mats=mc, dX=dX_t)
        bmc = sv.mellin_eigenvalue_at_E(mc, 1e7)
        grid_R55_c.append(rc55['Nmu_1'] / rb0['Nmu_1'])
        print(f"  Grid N_E={NE_t:3d}, dX={dX_t:.1f}: beta0={bm0:.4f} | Elast(+0.11) R55={re55['Nmu_1']/rb0['Nmu_1']:.4f} db={bme-bm0:+.4f} | cEM(-0.036) R55={rc55['Nmu_1']/rb0['Nmu_1']:.4f} db={bmc-bm0:+.4f}")
    assert max(grid_R55_c) - min(grid_R55_c) < 0.005

    alt_models = {
        'QGSJet-II.04-like': dict(base, kappa_N0=0.145, kappa_pi0=0.190, f_diff_N=0.075, f_diff_pi=0.075,
                                  c_EM_N=0.275, c_EM_pi=0.270, p_cx=0.22, Delta_N=0.39, Delta_pi=0.35),
        'Sibyll-2.3d-like':  dict(base, kappa_N0=0.270, kappa_pi0=0.280, f_diff_N=0.120, f_diff_pi=0.120,
                                  c_EM_N=0.285, c_EM_pi=0.245, p_cx=0.10, Delta_N=0.33, Delta_pi=0.31),
    }
    for mname, bp in alt_models.items():
        mb = solver.build_interaction_matrices(bp)
        rb = solver.run_shower(E0, 55.0, bp, mats=mb)
        bm = solver.mellin_eigenvalue_at_E(mb, 1e7)
        pe = dict(bp, d_kap_N=+0.11, d_kap_pi=+0.11)
        me = solver.build_interaction_matrices(pe)
        re55 = solver.run_shower(E0, 55.0, pe, mats=me)
        bme = solver.mellin_eigenvalue_at_E(me, 1e7)
        pc = dict(bp, d_cEM_N=-0.036, d_cEM_pi=-0.036)
        mc = solver.build_interaction_matrices(pc)
        rc55 = solver.run_shower(E0, 55.0, pc, mats=mc)
        bmc = solver.mellin_eigenvalue_at_E(mc, 1e7)
        fi = rb['first_int']
        assert bme - bm < 0.0 and bmc - bm > 0.011
        print(f"  {mname:18s}: a={fi['alpha_had']:.4f}, z={fi['zeta_had']:.2f}, Xmax={rb['Xmax']:.1f}, beta0={bm:.4f} | Elast db={bme-bm:+.4f}, R55={re55['Nmu_1']/rb['Nmu_1']:.3f} | cEM db={bmc-bm:+.4f}, R55={rc55['Nmu_1']/rb['Nmu_1']:.3f}")

    # ==========================================================================
    # SECTION 5: DISCRIMINATING MULTI-GEN HADRONIZATION VS NEW PHYSICS
    # ==========================================================================
    print("\n" + "=" * 96)
    print("SECTION 5: FLUCTUATION BOUNDS & SUPERPOSITION E/A THRESHOLD EXCLUSION OF NEW PHYSICS")
    print("=" * 96)
    A_list = np.array([1.0, 4.0, 16.0, 56.0])
    sig_SM_A = np.array([0.155, 0.080, 0.050, 0.030])  # Cazon 1803.05699 Tables 1-2 (EPOS-LHC)
    frac_EPOS = np.array([0.21, 0.20, 0.44, 0.15])     # Auger 2401.10740 Table 3
    frac_QGS  = np.array([0.16, 0.11, 0.36, 0.37])
    frac_Sib  = np.array([0.13, 0.15, 0.40, 0.32])

    def mixed_fluct_SM(fracs, beta):
        means = A_list**(1.0 - beta)
        vars_ = (sig_SM_A * means)**2
        mu = float(np.sum(fracs * means))
        var = float(np.sum(fracs * (vars_ + (means - mu)**2)))
        return float(np.sqrt(var) / mu)

    print(f"Baseline mixed sigma(R_mu)/<R_mu>: EPOS={mixed_fluct_SM(frac_EPOS, 0.927):.4f}, QGS={mixed_fluct_SM(frac_QGS, 0.925):.4f}, Sib={mixed_fluct_SM(frac_Sib, 0.928):.4f} (Pure Fe=0.0300)")
    print("Auger 2102.07797: 0.102 +/- 0.029(stat) +/- 0.007(syst) at 10^19 eV; linear fit 0.12 +/- 0.01 (3-sigma upper = 0.150)")

    # Exact Law-of-Total-Variance lower bound (best-case Var_NP = 0)
    print("\nProbabilistic 1st-interaction BSM (best-case Var_NP=0, acts on all nucleons):")
    for R_req in [1.18, 1.35]:
        print(f"  Target R_mu = {R_req:.2f}:")
        for p_np in [0.05, 0.10, 0.20, 0.25, 0.35, 0.50]:
            var_bim_p = ((1.0 - p_np) / p_np) * ((R_req - 1.0) / R_req)**2
            sig_p_lb = float(np.sqrt(((1.0 - p_np) / R_req**2) * (0.155**2) + var_bim_p))
            means = (A_list**(1.0 - 0.927)) * R_req
            rel_var_A = ((1.0 - p_np) / R_req**2) * (sig_SM_A**2) + var_bim_p / A_list
            vars_A = rel_var_A * (means**2)
            mu_m = float(np.sum(frac_EPOS * means))
            sig_m = float(np.sqrt(np.sum(frac_EPOS * (vars_A + (means - mu_m)**2))) / mu_m)
            if R_req == 1.18 and p_np <= 0.25:
                assert sig_m > 0.162  # exceeds 2-sigma of 0.102 +/- 0.030
            if R_req == 1.35 and p_np <= 0.50:
                assert sig_m > 0.160
            print(f"    p_NP={p_np:4.2f}: sigma_p >= {sig_p_lb:.3f}, sigma_mix(EPOS mix) >= {sig_m:.3f}")

    # Deterministic 1st-interaction-only energy-budget cap (including photoproduction floor delta0=0.16)
    alpha_sm, Z_sm, delta0 = 0.79275, 0.950, 0.160
    R_cap_1st = (1.0 / alpha_sm * Z_sm) / (Z_sm + delta0 * (1.0 - alpha_sm))
    print(f"\nDeterministic 1st-int-only flavor cap (alpha_had -> 1, fixed spectrum shape, delta0=0.16): R_mu <= {R_cap_1st:.3f}")

    # Superposition nucleon-nucleon energy sqrt(s_NN) across Auger/WHISP benchmarks
    print("\nSuperposition nucleon-nucleon energy sqrt(s_NN) [TeV] for (p, He, O, Fe):")
    m_p_eV = M_PROTON * 1e9
    for logE, tag in [(16.6, '40 PeV WHISP onset'), (17.3, '0.2 EeV Auger UMD'),
                      (18.4, '2.5 EeV Auger 2025 min'), (18.7, '5.0 EeV Auger 2024'),
                      (19.0, '10.0 EeV Auger 2021')]:
        E_eV = 10**logE
        s_vals = [float(np.sqrt(2.0 * m_p_eV * (E_eV / A)) / 1e12) for A in A_list]
        print(f"  log10(E/eV)={logE:4.1f} ({tag:22s}): p={s_vals[0]:5.1f}, He={s_vals[1]:5.1f}, O={s_vals[2]:4.1f}, Fe={s_vals[3]:4.1f} TeV")

    # Verify required boost and mass-asymmetry ratio R(p)/R(Fe) for threshold BSM at sqrt(s_thr) = 14 & 25 TeV
    for s_thr_TeV in [14.0, 25.0]:
        E_thr_eV = (s_thr_TeV * 1e12)**2 / (2.0 * m_p_eV)
        E_5 = 10**18.7
        active = (E_5 / A_list) > E_thr_eV
        base_mu = A_list**(1.0 - 0.927)
        w_act = float(np.sum(frac_EPOS[active] * base_mu[active]))
        w_inact = float(np.sum(frac_EPOS[~active] * base_mu[~active]))
        lam_req = (1.18 * (w_act + w_inact) - w_inact) / w_act
        assert lam_req > 1.20
        print(f"  Threshold sqrt(s_thr)={s_thr_TeV:4.1f} TeV at 5.0 EeV: active={active.astype(int).tolist()}, req R(active)={lam_req:.3f}, R(p)/R(Fe)={lam_req:.3f}")

    # Summary of Auger 2025 zenith-angle ratios (arXiv:2507.09802 Fig. 2) & ATLAS 2026 p+O (arXiv:2604.05512)
    print("\nAuger 2025 (2507.09802 Fig. 2) & 2024 (2401.10740 Table 3) zenith ratios R_had(28 deg)/R_had(55 deg):")
    for m_label, r28_v, r55_v in [
        ("EPOS-LHC (2024)",      1.15,  1.16),
        ("QGSJet-II.04 (2024)",  1.24,  1.18),
        ("Sibyll 2.3d (2024)",   1.18,  1.15),
        ("EPOS-LHC-R (2025)",    1.244, 1.066),
        ("QGSJet-III.01 (2025)", 1.402, 1.296),
        ("Sibyll 2.3e (2025)",   1.295, 1.222),
    ]:
        print(f"  {m_label:21s}: R_had(28)={r28_v:.3f}, R_had(55)={r55_v:.3f}, ratio 28/55={r28_v/r55_v:.3f}")

    print("\nATLAS April 2026 p+O (arXiv:2604.05512, sqrt(s_NN)=9.62 TeV, E_lab=49 PeV) cross-section shifts:")
    sig_pO_data, sig_pO_err = 438.0, float(np.sqrt(6.0**2 + 10.0**2 + 30.0**2))
    print(f"  Data sigma_inel(pO) = {sig_pO_data:.0f} +/- {sig_pO_err:.1f} mb (quad); sigma_inel(p-air) = 406 +/- {np.sqrt(6**2+9**2+28**2):.1f} mb")
    for m_label, sig_mc in [("EPOS-LHC-R", 465.0), ("Sibyll 2.3e", 478.0), ("QGSJet-III", 487.0), ("QGSJet-II.04", 489.0), ("DPMJET-III", 497.0)]:
        rel = (sig_pO_data - sig_mc) / sig_mc * 100.0
        pull = (sig_mc - sig_pO_data) / sig_pO_err
        print(f"  {m_label:13s}: MC={sig_mc:.0f} mb -> shift needed = {rel:+5.1f}% ({pull:.2f} sigma above data)")

    print("\n" + "=" * 96)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.time() - t0:.2f} s.")
    print("=" * 96)


if __name__ == "__main__":
    main()
