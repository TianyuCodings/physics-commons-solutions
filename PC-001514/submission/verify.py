#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-1514 (PC-001514):
  "Experimental tests of two-unit baryon-number violation in nucleons"

Computes and verifies:
  1. Coupled radial Sternheimer ODE (4th-order Numerov) for intranuclear n-nbar
     suppression factors R(A) in 16O (SM & TI), 40Ar (SM), and 56Fe (SM),
     benchmarking Friedman-Gal (2008) and Barrow et al. (2020, 2022), and
     deriving the multi-nucleus correlated covariance matrices Sigma_R^param
     and Sigma_R^full from antiprotonic-atom global fit uncertainties.
  2. Individual-experiment benchmark reproductions across all 8 strictly
     non-overlapping n-nbar datasets (Super-K SK-I-IV 2021, SNO 2017, Soudan 2,
     Frejus, Kamiokande, IMB, ILL, MicroBooNE) plus Super-K SK-I (2015) as a
     zero-double-counting exclusion check.
  3. Global 8-experiment, 5-target multi-nucleus statistical combination:
     - Exact n=0 background-factorization identity check;
     - Profile likelihood (Rolke bounded/unbounded & one-sided q_mu) across
       fixed R, Sternheimer R, Oosterhof R_d, inconsistent DGR Fe, multi-period
       SK(4p)+SNO(3p), Sigma_R^param, and full 20% correlated Sigma_R^full;
     - True-background Asimov expected sensitivity and finite-sample Toy-MC
       two-sided Feldman-Cousins & CL_s verification;
     - Bayesian marginalization comparing flat-Gamma_free vs flat-delta_m priors
       and log-normal vs truncated-Gaussian nuisance shapes;
     - Leave-one-out ablation and continuous 16O blind-spot envelope tau_90(F_O)
       down to complete 16O blind spot (F_O=0), light-only (2H + free n), and ILL.
  4. 4-loop MSbar alpha_s(mu) + 2-loop Buchoff-Wagman MSbar RG evolution for
     |Delta B|=2 six-quark operators (reproducing Rinaldi et al. 2019 Table V),
     self-consistent UV scale bounds Lambda_{1,2,3,5} and M_AFW1 (both central
     lattice M_I with +/-1sigma brackets and simultaneous joint profiling /
     Bayesian marginalization over exp + Sigma_R^full + lattice sigma(M_I)),
     and BchiPT dinucleon cross-channel bounds + PDG 2026 / 2604.25989 audit.

Requirements: Python 3 stdlib + numpy + scipy only. No network, CWD-independent.
"""

import time
import numpy as np
from scipy.linalg import eigh_tridiagonal, solve_banded
from scipy.integrate import solve_ivp
from scipy.optimize import minimize, minimize_scalar, brentq
from scipy.stats import chi2, poisson
from scipy.special import gammaln

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA / PDG 2026)
# ==============================================================================
HBAR_C = 197.3269804           # MeV fm
HBAR_MEV_S = 6.582119569e-22   # MeV s
HBAR_GEV_S = 6.582119569e-25   # GeV s
SEC_PER_YR = 365.25 * 86400.0  # s / Julian year
HBAR_GEV_YR = HBAR_GEV_S / SEC_PER_YR
M_N = 939.56542                # MeV (neutron mass)
V_EW = 246.22                  # GeV (electroweak vev)
ZETA3 = 1.2020569031595942

# Exact Super-K exposure (22.5 kt fiducial water, 6050.0 live-days, 8 neutrons/16O):
N_O16_PER_KT = (1.0e9 / 18.01528) * 6.02214076e23
E_SK_TOT = 22.5 * N_O16_PER_KT * 8.0 * (6050.0 / 365.25)  # 9.9671e34 n*yr
# Exact ILL free-neutron beam sensitivity from tau_90 = 0.86e8 s at n=0, b=0:
NT2_ILL = -np.log(0.10) * (0.86e8) ** 2                   # 1.7030e16 s^2


# ==============================================================================
# SECTION 1: COUPLED RADIAL STERNHEIMER SOLVER & MULTI-NUCLEUS COVARIANCE Sigma_R
# ==============================================================================
def fold_gaussian(r, rho, beta):
    """Exact spherical Gaussian folding of radial density rho(r) with range beta (fm)."""
    if beta <= 1e-6:
        return rho.copy()
    dr = r[1] - r[0]
    rp = r[None, :]
    rr = r[:, None]
    K = np.exp(-((rr - rp) / beta) ** 2) - np.exp(-((rr + rp) / beta) ** 2)
    return (1.0 / (np.sqrt(np.pi) * beta * r)) * (K @ (r * rho * dr))


def two_param_fermi(r, A_norm, R_half, a_diff):
    """Normalized 2-parameter Fermi density integrating to A_norm."""
    dr = r[1] - r[0]
    f = 1.0 / (1.0 + np.exp((r - R_half) / a_diff))
    norm = 4.0 * np.pi * np.sum(f * r ** 2 * dr)
    return A_norm * f / norm


def fit_2pf_radius(r, a_diff, target_rms):
    """Solve for half-density radius R_half matching target point rms radius."""
    dr = r[1] - r[0]
    def err(R_half):
        f = 1.0 / (1.0 + np.exp((r - R_half) / a_diff))
        r2 = np.sum(f * r ** 4 * dr) / np.sum(f * r ** 2 * dr)
        return np.sqrt(r2) - target_rms
    return brentq(err, 0.5, 8.0)


def solve_ws_states(A, states, r0, a_diff, U0, Vso, rmax=16.0, dr=0.025, use_reduced_mass=True):
    """Solve single-particle Woods-Saxon + spin-orbit radial Schrodinger bound states."""
    N_pts = int(round(rmax / dr)) - 1
    r = np.arange(1, N_pts + 1) * dr
    mu = M_N * (A - 1.0) / A if use_reduced_mass else M_N
    hb2_2mu = HBAR_C ** 2 / (2.0 * mu)

    R_half = r0 * (A - 1.0) ** (1.0 / 3.0)
    ex = np.exp((r - R_half) / a_diff)
    f = 1.0 / (1.0 + ex)
    df_dr = -ex / (a_diff * (1.0 + ex) ** 2)
    r_pi2 = 2.0  # (hbar / m_pi c)^2 in fm^2

    results = {}
    for (n_rad, l, two_j, occ) in states:
        j = 0.5 * two_j
        ls = 0.5 * (j * (j + 1.0) - l * (l + 1.0) - 0.75)
        V_tot = hb2_2mu * l * (l + 1.0) / (r ** 2) - U0 * f + Vso * r_pi2 * (1.0 / r) * df_dr * ls
        diag = 2.0 * hb2_2mu / dr ** 2 + V_tot
        off = np.full(N_pts - 1, -hb2_2mu / dr ** 2)
        evals, evecs = eigh_tridiagonal(diag, off, select='i', select_range=(0, n_rad - 1))
        E = evals[n_rad - 1]
        u = evecs[:, n_rad - 1]
        u = u / np.sqrt(np.sum(u ** 2) * dr)
        if u[0] < 0:
            u = -u
        r2 = np.sum((u ** 2) * (r ** 2) * dr)
        results[(n_rad, l, two_j)] = (-E, u, r2, occ)
    return r, results


def solve_sternheimer(r, mu, l, B, u, V_nbar):
    """
    4th-order Numerov solver for the inhomogeneous antineutron radial Sternheimer ODE:
      [-hbar^2/(2 mu) d^2/dr^2 + hbar^2 l(l+1)/(2 mu r^2) + V_nbar(r) + B] v(r) = -u(r)
    Returns (v, gamma_v2, gamma_uv) where both exact Eq. (10) width identities
    (in MeV^-1, i.e., Gamma / delta_m^2) are evaluated independently.
    """
    dr = r[1] - r[0]
    N = len(r)
    hb2_2mu = HBAR_C ** 2 / (2.0 * mu)
    g = l * (l + 1.0) / (r ** 2) + (V_nbar + B) / hb2_2mu
    s = u / hb2_2mu
    h2_12 = dr ** 2 / 12.0

    ab = np.zeros((3, N), dtype=np.complex128)
    ab[0, 1:] = 1.0 - h2_12 * g[1:]
    ab[1, :] = -(2.0 + 10.0 * h2_12 * g)
    ab[2, :-1] = 1.0 - h2_12 * g[:-1]

    rhs = np.zeros(N, dtype=np.complex128)
    rhs[1:-1] = h2_12 * (s[:-2] + 10.0 * s[1:-1] + s[2:])
    rhs[0] = h2_12 * (10.0 * s[0] + s[1])
    rhs[-1] = h2_12 * (s[-2] + 10.0 * s[-1])

    v = solve_banded((1, 1), ab, rhs)
    W_nbar = -np.imag(V_nbar)
    norm_u2 = np.sum(u ** 2) * dr
    gamma_v2 = 2.0 * np.sum(W_nbar * (np.abs(v) ** 2) * dr) / norm_u2
    gamma_uv = -2.0 * np.sum(u * np.imag(v) * dr) / norm_u2
    return v, gamma_v2, gamma_uv


O16_SM = [(1, 0, 1, 2.0), (1, 1, 3, 4.0), (1, 1, 1, 2.0)]
O16_TI = [(1, 0, 1, 1.6), (1, 1, 3, 4.2667), (1, 1, 1, 2.1333)]
AR40_SM = [(1, 0, 1, 2), (1, 1, 3, 4), (1, 1, 1, 2), (1, 2, 5, 6), (2, 0, 1, 2), (1, 2, 3, 4), (1, 3, 7, 2)]
FE56_SM = [(1, 0, 1, 2), (1, 1, 3, 4), (1, 1, 1, 2), (1, 2, 5, 6), (2, 0, 1, 2), (1, 2, 3, 4), (1, 3, 7, 8), (2, 1, 3, 2)]


def prepare_nuclei(dr=0.025):
    """Precompute neutron bound states for 16O(SM), 16O(TI), 40Ar(SM), 56Fe(SM)."""
    Vso_o_sm = brentq(
        lambda v: (solve_ws_states(16, O16_SM, 1.325, 0.60, 53.8, v, dr=dr, use_reduced_mass=True)[1][(1, 1, 3)][0]
                   - solve_ws_states(16, O16_SM, 1.325, 0.60, 53.8, v, dr=dr, use_reduced_mass=True)[1][(1, 1, 1)][0]) - 6.18,
        5.0, 40.0
    )
    r, res_o_sm = solve_ws_states(16, O16_SM, 1.325, 0.60, 53.8, Vso_o_sm, dr=dr, use_reduced_mass=True)

    Vso_o_ti = brentq(
        lambda v: (solve_ws_states(16, O16_TI, 1.442, 0.60, 48.8, v, dr=dr, use_reduced_mass=True)[1][(1, 1, 3)][0]
                   - solve_ws_states(16, O16_TI, 1.442, 0.60, 48.8, v, dr=dr, use_reduced_mass=True)[1][(1, 1, 1)][0]) - 6.18,
        5.0, 40.0
    )
    _, res_o_ti = solve_ws_states(16, O16_TI, 1.442, 0.60, 48.8, Vso_o_ti, dr=dr, use_reduced_mass=True)

    # 40Ar SM: tune (r0, U0) to S_n = 9.87 MeV and r_rms,n = 3.43 fm
    a_ar, Vso_ar = 0.55, 18.0
    def get_u0_ar(r0):
        return brentq(
            lambda U0: solve_ws_states(40, [(1, 3, 7, 2)], r0, a_ar, U0, Vso_ar, dr=dr, use_reduced_mass=True)[1][(1, 3, 7)][0] - 9.87,
            30.0, 80.0
        )
    r0_ar = brentq(
        lambda r0: np.sqrt(
            sum(occ * r2 for (_, _, r2, occ) in solve_ws_states(40, AR40_SM, r0, a_ar, get_u0_ar(r0), Vso_ar, dr=dr, use_reduced_mass=True)[1].values()) / 22.0
        ) - 3.43,
        1.15, 1.45
    )
    U0_ar = get_u0_ar(r0_ar)
    _, res_ar = solve_ws_states(40, AR40_SM, r0_ar, a_ar, U0_ar, Vso_ar, dr=dr, use_reduced_mass=True)

    # 56Fe SM: Friedman-Gal (2008) parameters r0=1.304, a=0.55, U0=51.1 MeV (with m_n -> r_rms=3.71 fm, B_2p3=11.12 MeV; Sternheimer uses reduced mass mu)
    _, res_fe = solve_ws_states(56, FE56_SM, 1.304, 0.55, 51.1, 0.0, dr=dr, use_reduced_mass=False)

    return r, {
        '16O_SM': (16, 8, O16_SM, res_o_sm),
        '16O_TI': (16, 8, O16_TI, res_o_ti),
        '40Ar_SM': (40, 18, AR40_SM, res_ar),
        '56Fe_SM': (56, 26, FE56_SM, res_fe),
    }


def eval_TR_all(r, nucs, re_b0, im_b0, beta, dr_skin_shift=0.0):
    """Evaluate suppression factor R = T_R (in 10^23 s^-1) across 16O(TI/SM), 40Ar, 56Fe."""
    b0 = re_b0 + 1j * im_b0
    _, _, _, res_o_sm = nucs['16O_SM']
    rho_o_n = sum(occ * u ** 2 / (4.0 * np.pi * r ** 2) for (_, u, _, occ) in res_o_sm.values())
    rho_o = (15.0 / 8.0) * rho_o_n
    if abs(dr_skin_shift) > 1e-6:
        R_o_2pf = fit_2pf_radius(r, 0.52, 2.57 + 0.5 * dr_skin_shift)
        rho_o = two_param_fermi(r, 15.0, R_o_2pf, 0.52)

    R_p_ar = fit_2pf_radius(r, 0.52, 3.33)
    R_n_ar = fit_2pf_radius(r, 0.55, 3.43 + dr_skin_shift)
    rho_ar = two_param_fermi(r, 18.0, R_p_ar, 0.52) + two_param_fermi(r, 21.0, R_n_ar, 0.55)

    R_p_fe = fit_2pf_radius(r, 0.52, 3.62)
    R_n_fe = fit_2pf_radius(r, 0.55, 3.71 + dr_skin_shift)
    rho_fe = two_param_fermi(r, 26.0, R_p_fe, 0.52) + two_param_fermi(r, 29.0, R_n_fe, 0.55)

    dens_map = {
        '16O_SM': (rho_o, 15.0),
        '16O_TI': (rho_o, 15.0),
        '40Ar_SM': (rho_ar, 39.0),
        '56Fe_SM': (rho_fe, 55.0),
    }

    out = {}
    max_id_rel_err = 0.0
    for key in ['16O_TI', '16O_SM', '40Ar_SM', '56Fe_SM']:
        A, Z, states, res = nucs[key]
        N_neut = sum(occ for (_, _, _, occ) in states)
        rho_core, A_eff = dens_map[key]
        rho_F = fold_gaussian(r, rho_core, beta)
        mu = M_N * (A - 1.0) / A
        kin = 1.0 + (mu / M_N) * (A_eff - 1.0) / A_eff
        V_nbar = -(2.0 * np.pi * HBAR_C ** 2 / mu) * kin * b0 * rho_F
        g_avg = 0.0
        for (nr, l, tj, occ) in states:
            _, g1, g2 = solve_sternheimer(r, mu, l, res[(nr, l, tj)][0], res[(nr, l, tj)][1], V_nbar)
            max_id_rel_err = max(max_id_rel_err, abs(g1 - g2) / abs(g1))
            g_avg += occ * g1 / N_neut
        out[key] = 1.0 / (g_avg * HBAR_MEV_S) / 1e23
    return out, max_id_rel_err


# ==============================================================================
# SECTION 2 & 3: EXPERIMENTAL DATASETS & STATISTICAL COMBINATION ENGINE
# ==============================================================================
def get_experiments(sk_mode='pooled', sno_mode='pooled', include_imb=True, true_bkg_n0=False):
    """
    Strictly non-overlapping independent n-nbar datasets (SK-I 2015 is excluded
    because its 1489.2 live-days are a strict subset of SK-I-IV 2021).
    """
    exps = []
    # 1. Super-K SK-I-IV (2021, arXiv:2012.02607)
    if sk_mode == 'pooled':
        exps.append({
            'name': 'Super-K', 'nuc': '16O',
            'bins': [(11, 9.3, E_SK_TOT, 0.041)],
            'rel_eps': 0.33, 'rel_b': 0.28, 'free_b': False,
        })
    elif sk_mode == '4period':
        n_O = 22.5 * N_O16_PER_KT * 8.0
        exps.append({
            'name': 'Super-K(4p)', 'nuc': '16O',
            'bins': [
                (0, 1.98, n_O * 1489.2 / 365.25, 0.037),
                (1, 1.03, n_O * 798.6 / 365.25, 0.033),
                (1, 0.74, n_O * 518.1 / 365.25, 0.037),
                (9, 5.50, n_O * 3244.1 / 365.25, 0.044),
            ],
            'rel_eps': 0.33, 'rel_b': 0.28, 'free_b': False,
        })

    # 2. SNO (2017, arXiv:1705.00696)
    if sno_mode == 'pooled':
        exps.append({
            'name': 'SNO', 'nuc': '2H',
            'bins': [(23, 30.5, 20.47e31, 0.540)],
            'rel_eps': 0.117, 'rel_b': 0.245, 'free_b': False,
        })
    elif sno_mode == '3phase':
        exps.append({
            'name': 'SNO(3p)', 'nuc': '2H',
            'bins': [
                (8, 7.8, 5.78e31, 0.550),
                (10, 12.2, 8.23e31, 0.558),
                (5, 10.5, 6.47e31, 0.509),
            ],
            'rel_eps': 0.117, 'rel_b': 0.245, 'free_b': False,
        })

    # 3. Soudan 2 (2002, hep-ex/0205093)
    exps.append({
        'name': 'Soudan2', 'nuc': '56Fe',
        'bins': [(5, 4.5, 21.924e32, 0.18)],
        'rel_eps': 0.27, 'rel_b': 1.2 / 4.5, 'free_b': False,
    })

    # 4. Frejus (1990, Phys. Lett. B 240, 237): n=0, true MC b=2.5 (beam b=2.1)
    exps.append({
        'name': 'Frejus', 'nuc': '56Fe',
        'bins': [(0, 2.5 if true_bkg_n0 else 0.0, 5.0e32, 0.30)],
        'rel_eps': 0.20, 'rel_b': 0.30 if true_bkg_n0 else 0.0, 'free_b': False,
    })

    # 5. Kamiokande (1986, Phys. Rev. D 34, 902): n=0, true b=0.9 (SK-I Table III)
    exps.append({
        'name': 'Kamiokande', 'nuc': '16O',
        'bins': [(0, 0.9 if true_bkg_n0 else 0.0, 3.0e32, 0.33)],
        'rel_eps': 0.20, 'rel_b': 0.30 if true_bkg_n0 else 0.0, 'free_b': False,
    })

    # 6. IMB (1984, Phys. Rev. Lett. 52, 720): n=3, unsubtracted background => free_b >= 0
    if include_imb:
        exps.append({
            'name': 'IMB', 'nuc': '16O',
            'bins': [(3, 0.0, 3.2e32, 0.50)],
            'rel_eps': 0.20, 'rel_b': 0.0, 'free_b': True,
        })

    # 7. ILL (1994, Z. Phys. C 63, 409): free neutron beam, n=0, b=0
    exps.append({
        'name': 'ILL', 'nuc': 'free',
        'bins': [(0, 0.0, NT2_ILL, 1.0)],
        'rel_eps': 0.05, 'rel_b': 0.0, 'free_b': False,
    })

    # 8. MicroBooNE (2023/2024, arXiv:2308.03924): 40Ar LArTPC
    # Signal eff = (70.22 +/- 6.04)% => relative syst = 8.61% (Sec. 5);
    # Bkg = 3.20 +/- 1.79(stat., sqrt(3.20)) +/- 0.57(syst., 17.68% from 32 test-sample events).
    exps.append({
        'name': 'MicroBooNE', 'nuc': '40Ar',
        'bins': [(2, 3.20, 3.32e26, 0.7022)],
        'rel_eps': 0.0861, 'rel_b': 0.57 / 3.20, 'free_b': False,
    })
    return exps


def rolke_single_bin(n_obs, b0, sig_b, sig_eps_rel, cl=0.90, bounded=True):
    """Exact Rolke profile-likelihood upper limit mu_90 for a single Poisson bin."""
    d_crit = chi2.ppf(cl, 1)
    def prof_nll(mu):
        def obj(x):
            re, b = x[0], x[1]
            if re <= 1e-5 or b < 0.0:
                return 1e30
            lam = mu * re + b
            if lam <= 1e-14:
                return 1e30 if n_obs > 0 else 0.5 * ((re - 1.0) / sig_eps_rel) ** 2 + 0.5 * ((b - b0) / sig_b) ** 2
            nll = -(n_obs * np.log(lam) - lam - gammaln(n_obs + 1.0)) if n_obs > 0 else lam
            if sig_eps_rel > 0:
                nll += 0.5 * ((re - 1.0) / sig_eps_rel) ** 2
            if sig_b > 0:
                nll += 0.5 * ((b - b0) / sig_b) ** 2
            return nll
        bnds = [((1e-4, 5.0) if sig_eps_rel > 0 else (1.0, 1.0)),
                ((0.0, max(50.0, 5.0 * (b0 + n_obs + 5.0))) if sig_b > 0 else (b0, b0))]
        res = minimize(obj, [1.0, max(b0, 1e-4)], method='L-BFGS-B', bounds=bnds, options={'ftol': 1e-14})
        return res.fun

    mu_min_bound = 0.0 if bounded else -(b0 - 1e-4)
    r_min = minimize_scalar(prof_nll, bounds=(mu_min_bound, max(5.0, n_obs + 10.0)), method='bounded')
    mu_hat = r_min.x
    nll_min = r_min.fun
    if bounded and prof_nll(0.0) < nll_min:
        mu_hat, nll_min = 0.0, prof_nll(0.0)
    mu_hi = max(mu_hat + 5.0, n_obs + 20.0)
    while 2.0 * (prof_nll(mu_hi) - nll_min) < d_crit:
        mu_hi *= 1.5
    mu_ul = brentq(lambda m: 2.0 * (prof_nll(m) - nll_min) - d_crit, max(0.0, mu_hat), mu_hi, xtol=1e-7)
    return mu_ul


def bayes_single_quad(n_obs, b0, sig_b, sig_eps_rel, cl=0.90, rel_R=0.0):
    """Deterministic quadrature for single-bin Bayesian marginalization (Super-K 2015 Eq. 2)."""
    def trunc_grid(mean, sigma, npts=41):
        if sigma <= 0:
            return np.array([mean]), np.array([1.0])
        lo = max(1e-6 * mean, mean - 5.0 * sigma)
        hi = mean + 5.0 * sigma
        xs = np.linspace(lo, hi, npts)
        w = np.exp(-0.5 * ((xs - mean) / sigma) ** 2)
        w[0] *= 0.5
        w[-1] *= 0.5
        w /= np.sum(w)
        return xs, w

    bs, wb = trunc_grid(b0, sig_b, 41)
    re, we = trunc_grid(1.0, sig_eps_rel, 41)
    rR, wR = trunc_grid(1.0, rel_R, 41)
    if rel_R > 0 and sig_eps_rel > 0:
        S = (re[:, None] / rR[None, :]).ravel()
        W_S = (we[:, None] * wR[None, :]).ravel()
    elif rel_R > 0:
        S, W_S = 1.0 / rR, wR
    else:
        S, W_S = re, we

    mu_max = (max(n_obs - b0, 0.0) + 12.0 * np.sqrt(max(n_obs, 1.0) + sig_b ** 2) + 20.0) * (2.5 if rel_R > 0 else 1.0)
    mus = np.linspace(0.0, mu_max, 500)
    post = np.empty_like(mus)
    for i, mu in enumerate(mus):
        lam = mu * S[:, None] + bs[None, :]
        lp = n_obs * np.log(np.maximum(lam, 1e-300)) - lam - gammaln(n_obs + 1.0)
        post[i] = np.sum(np.exp(lp) * W_S[:, None] * wb[None, :])
    cdf = np.cumsum(0.5 * (post[:-1] + post[1:]) * np.diff(mus))
    cdf = np.concatenate([[0.0], cdf / cdf[-1]])
    return float(np.interp(cl, cdf, mus))


def feldman_cousins_exact_poisson(n_obs, b, cl=0.90):
    """Exact no-systematics Feldman-Cousins (1998) Poisson upper limit mu_90."""
    n_max = int(max(40, n_obs + 6.0 * np.sqrt(max(n_obs, b, 1.0)) + 25))
    ns = np.arange(n_max + 1)
    mu_best_n = np.maximum(0.0, ns - b)
    log_p_best = poisson.logpmf(ns, mu_best_n + b)

    def p_val(mu):
        log_p = poisson.logpmf(ns, mu + b)
        R_n = log_p - log_p_best
        R_obs = R_n[n_obs]
        # Sum probabilities of outcomes with R_n <= R_obs (or > R_obs for acceptance region)
        order = np.argsort(-R_n)
        cum = 0.0
        in_acc = False
        for k in order:
            if k == n_obs:
                in_acc = True
            cum += np.exp(log_p[k])
            if cum >= cl:
                return 1.0 if in_acc else -1.0
        return 1.0 if in_acc else -1.0

    # Binary search on mu where n_obs leaves the 90% acceptance region
    lo, hi = max(0.0, n_obs - b), max(10.0, n_obs + 15.0)
    while p_val(hi) > 0:
        hi *= 1.5
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if p_val(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def build_profile_evaluator(exps, R_nom, cov_logR=None, nuis_dist='gauss'):
    """Build exact analytical-gradient profile-NLL evaluator prof_nll(g) for g = (10^8 s / tau)^2."""
    nuc_list = []
    L_R = None
    if cov_logR is not None:
        nuc_list, C_R = cov_logR
        L_R = np.linalg.cholesky(C_R)

    exp_idx = []
    idx = 0
    for e in exps:
        has_e = e['rel_eps'] > 0
        has_b = (e['rel_b'] > 0) and any(b0 > 0 for (_, b0, _, _) in e['bins'])
        ie = idx if has_e else -1
        if has_e:
            idx += 1
        ib = idx if has_b else -1
        if has_b:
            idx += 1
        exp_idx.append((ie, ib))
    n_exp_nuis = idx
    n_R_nuis = len(nuc_list)
    n_tot = n_exp_nuis + n_R_nuis

    c_noms = []
    for e in exps:
        cs = []
        for (_, _, E_val, eps0) in e['bins']:
            if e['nuc'] == 'free':
                cs.append(E_val * eps0 / 1e16)
            else:
                cs.append(E_val * eps0 * SEC_PER_YR / (R_nom[e['nuc']] * 1e39))
        c_noms.append(cs)
    nuc_to_pos = {nuc: k for k, nuc in enumerate(nuc_list)}

    def nll_and_grad(theta, g):
        grad = theta.copy()
        nll = 0.5 * np.dot(theta, theta)
        if n_R_nuis > 0:
            d_R = L_R @ theta[n_exp_nuis:]
            grad_dR = np.zeros(n_R_nuis)

        for ei, e in enumerate(exps):
            ie, ib = exp_idx[ei]
            if ie >= 0:
                ze = theta[ie]
                if nuis_dist == 'lognorm':
                    re = np.exp(e['rel_eps'] * ze)
                    dre_dze = e['rel_eps'] * re
                else:
                    re = 1.0 + e['rel_eps'] * ze
                    if re <= 1e-4:
                        return 1e30, np.zeros_like(theta)
                    dre_dze = e['rel_eps']
            else:
                re, dre_dze = 1.0, 0.0

            if ib >= 0:
                zb = theta[ib]
                if nuis_dist == 'lognorm':
                    rb = np.exp(e['rel_b'] * zb)
                    drb_dzb = e['rel_b'] * rb
                else:
                    rb = 1.0 + e['rel_b'] * zb
                    if rb < 0.0:
                        return 1e30, np.zeros_like(theta)
                    drb_dzb = e['rel_b']
            else:
                rb, drb_dzb = 1.0, 0.0

            if e['nuc'] in nuc_to_pos:
                k = nuc_to_pos[e['nuc']]
                rR = np.exp(d_R[k])
            else:
                k, rR = -1, 1.0

            scale_sig = re / rR
            for bi, (n_obs, b0, _, _) in enumerate(e['bins']):
                mu = g * c_noms[ei][bi] * scale_sig
                if e.get('free_b', False):
                    b_hat = max(n_obs - mu, 0.0)
                    lam = mu + b_hat
                    if n_obs > 0:
                        nll -= (n_obs * np.log(lam) - lam - gammaln(n_obs + 1.0))
                    else:
                        nll += lam
                    d_nll_dlam = (1.0 - n_obs / lam) if (mu > n_obs) else 0.0
                else:
                    lam = mu + b0 * rb
                    if lam <= 1e-14:
                        if n_obs > 0:
                            return 1e30, np.zeros_like(theta)
                        d_nll_dlam = 1.0
                    else:
                        if n_obs > 0:
                            nll -= (n_obs * np.log(lam) - lam - gammaln(n_obs + 1.0))
                            d_nll_dlam = 1.0 - n_obs / lam
                        else:
                            nll += lam
                            d_nll_dlam = 1.0
                    if ib >= 0:
                        grad[ib] += d_nll_dlam * b0 * drb_dzb

                if ie >= 0:
                    grad[ie] += d_nll_dlam * (g * c_noms[ei][bi] / rR) * dre_dze
                if k >= 0:
                    grad_dR[k] += d_nll_dlam * (-mu)

        if n_R_nuis > 0:
            grad[n_exp_nuis:] += L_R.T @ grad_dR
        return nll, grad

    bounds = []
    for ei, e in enumerate(exps):
        ie, ib = exp_idx[ei]
        if ie >= 0:
            bounds.append((-6.0, 6.0) if nuis_dist == 'lognorm' else (max(-6.0, -0.99 / e['rel_eps']), 6.0))
        if ib >= 0:
            bounds.append((-6.0, 6.0) if nuis_dist == 'lognorm' else (max(-6.0, -0.9999 / e['rel_b']), 6.0))
    for _ in range(n_R_nuis):
        bounds.append((-6.0, 6.0))

    last_x = [np.zeros(n_tot)]
    def prof_nll(g):
        if n_tot == 0:
            return nll_and_grad(np.array([]), g)[0]
        res = minimize(nll_and_grad, last_x[0], args=(float(g),), jac=True, method='L-BFGS-B',
                       bounds=bounds, options={'ftol': 1e-14, 'gtol': 1e-11})
        if res.success:
            last_x[0] = res.x.copy()
        return res.fun

    return prof_nll


def profile_likelihood_global(exps, R_nom, cov_logR=None, nuis_dist='gauss', cl=0.90,
                              bounded=True, d_crit=None):
    """Compute profile-likelihood 90% CL upper limit on g = (10^8 s / tau)^2."""
    if d_crit is None:
        d_crit = chi2.ppf(cl, 1)  # 2.70554 for Rolke 90% CL (1.64237 for 1-sided q_mu)
    prof_nll = build_profile_evaluator(exps, R_nom, cov_logR, nuis_dist)

    nll_0 = prof_nll(0.0)
    if bounded:
        res_min = minimize_scalar(prof_nll, bounds=(0.0, 0.5), method='bounded', options={'xatol': 1e-7})
        if res_min.fun < nll_0:
            g_hat, nll_min = res_min.x, res_min.fun
        else:
            g_hat, nll_min = 0.0, nll_0
    else:
        res_min = minimize_scalar(prof_nll, bounds=(-0.15, 0.5), method='bounded', options={'xatol': 1e-7})
        g_hat, nll_min = res_min.x, res_min.fun

    g_hi = max(g_hat + 0.05, 0.05)
    while 2.0 * (prof_nll(g_hi) - nll_min) < d_crit:
        g_hi *= 2.0
    g_ul = brentq(lambda g: 2.0 * (prof_nll(g) - nll_min) - d_crit, max(0.0, g_hat), g_hi, xtol=1e-8)
    return {
        'g_hat': g_hat, 'g_ul': g_ul, 'tau_ul': 1.0 / np.sqrt(g_ul),
        'ts0': 2.0 * max(0.0, nll_0 - nll_min), 'prof_nll': prof_nll, 'nll_min': nll_min
    }


def bayesian_global_mc(exps, R_nom, cov_logR=None, nuis_dist='lognorm', prior='flat_gamma',
                       cl=0.90, n_mc=100000, seed=2026, g_max=None):
    """
    Vectorized Bayesian MC marginalization over experimental nuisances and
    correlated Sigma_R using antithetic normal variates and a fine non-uniform
    quadrature grid (dense near g = 0 to avoid trapezoidal discretization bias).
    Supports flat prior in Gamma_free ~ tau^{-2} ('flat_gamma') and flat prior
    in delta_m ~ tau^{-1} ('flat_dm'), and log-normal or truncated-Gaussian
    nuisance distributions.
    """
    rng = np.random.default_rng(seed)
    half = n_mc // 2
    n_draw = 2 * half
    nuc_list = [] if cov_logR is None else cov_logR[0]
    nuc_to_pos = {nuc: k for k, nuc in enumerate(nuc_list)}
    if cov_logR is not None:
        L_R = np.linalg.cholesky(cov_logR[1])
        zR = rng.standard_normal((half, len(nuc_list)))
        zR = np.vstack([zR, -zR])
        rR_draws = np.exp(zR @ L_R.T)
    else:
        rR_draws = np.ones((n_draw, 1))

    re_list, rb_list = [], []
    valid = np.ones(n_draw, dtype=bool)
    for e in exps:
        if e['rel_eps'] > 0:
            z = rng.standard_normal(half)
            z = np.concatenate([z, -z])
            if nuis_dist == 'lognorm':
                re_list.append(np.exp(e['rel_eps'] * z))
            else:
                re = 1.0 + e['rel_eps'] * z
                valid &= (re > 0.05)  # truncated Gaussian requires positive cutoff (see theorem)
                re_list.append(np.clip(re, 0.05, None))
        else:
            re_list.append(np.ones(n_draw))
        has_b = (e['rel_b'] > 0) and any(b0 > 0 for (_, b0, _, _) in e['bins'])
        if has_b:
            z = rng.standard_normal(half)
            z = np.concatenate([z, -z])
            if nuis_dist == 'lognorm':
                rb_list.append(np.exp(e['rel_b'] * z))
            else:
                rb = 1.0 + e['rel_b'] * z
                valid &= (rb >= 0.0)
                rb_list.append(np.clip(rb, 0.0, None))
        else:
            rb_list.append(np.ones(n_draw))

    rR_draws = rR_draws[valid]
    re_list = [a[valid] for a in re_list]
    rb_list = [a[valid] for a in rb_list]
    M_tot = int(np.sum(valid))

    c_noms = []
    for e in exps:
        cs = []
        for (_, _, E_val, eps0) in e['bins']:
            if e['nuc'] == 'free':
                cs.append(E_val * eps0 / 1e16)
            else:
                cs.append(E_val * eps0 * SEC_PER_YR / (R_nom[e['nuc']] * 1e39))
        c_noms.append(cs)

    if g_max is None:
        g_max = 1.5
    if prior == 'flat_gamma':
        x_grid = np.unique(np.concatenate([
            np.linspace(0.0, min(0.12, g_max), 180),
            np.linspace(min(0.12, g_max), min(0.50, g_max), 100),
            np.linspace(min(0.50, g_max), g_max, 70),
        ]))
        g_grid = x_grid
    elif prior == 'flat_dm':
        s_max = np.sqrt(g_max)
        x_grid = np.unique(np.concatenate([
            np.linspace(0.0, min(0.35, s_max), 180),
            np.linspace(min(0.35, s_max), min(0.80, s_max), 100),
            np.linspace(min(0.80, s_max), s_max, 70),
        ]))
        g_grid = x_grid ** 2
    else:
        raise ValueError(prior)

    marg = np.zeros_like(g_grid)
    chunk = 5000
    for start in range(0, M_tot, chunk):
        sl = slice(start, min(start + chunk, M_tot))
        M = sl.stop - sl.start
        logL = np.zeros((M, len(g_grid)))
        for ei, e in enumerate(exps):
            rR = rR_draws[sl, nuc_to_pos[e['nuc']]] if e['nuc'] in nuc_to_pos else np.ones(M)
            scale = re_list[ei][sl] / rR
            if e.get('free_b', False):
                # Exact marginalization over improper flat prior b >= 0 for IMB (n=3):
                # int_0^inf Pois(3|mu+b) db = e^{-mu} (1 + mu + mu^2/2 + mu^3/6)
                mu = (c_noms[ei][0] * scale)[:, None] * g_grid[None, :]
                logL += np.log(np.maximum(np.exp(-mu) * (1.0 + mu + 0.5 * mu ** 2 + mu ** 3 / 6.0), 1e-300))
                continue
            rb = rb_list[ei][sl]
            for bi, (n_obs, b0, _, _) in enumerate(e['bins']):
                lam = (c_noms[ei][bi] * scale)[:, None] * g_grid[None, :] + (b0 * rb)[:, None]
                if n_obs > 0:
                    shift = n_obs * np.log(n_obs) - n_obs
                    logL += n_obs * np.log(np.maximum(lam, 1e-300)) - lam - shift
                else:
                    logL += -lam
        marg += np.sum(np.exp(logL), axis=0)
    marg /= M_tot

    cdf = np.cumsum(0.5 * (marg[:-1] + marg[1:]) * np.diff(x_grid))
    cdf = np.concatenate([[0.0], cdf / cdf[-1]])
    x_ul = float(np.interp(cl, cdf, x_grid))
    g_ul = x_ul if prior == 'flat_gamma' else x_ul ** 2
    return {'g_ul': g_ul, 'tau_ul': 1.0 / np.sqrt(g_ul), 'g_grid': g_grid, 'marg': marg}


def true_bkg_toymc_fc_cls(exps_tb, R_nom, cov_logR, g_test, nuis_dist='gauss', n_toys=500, seed=2026):
    """
    Finite-sample frequentist profile-construction Toy-MC verification (Cowan et al. 2011)
    using TRUE published backgrounds (b_Frejus = 2.5 +/- 30%, b_Kamiokande = 0.9 +/- 30%)
    and MATCHED nuisance parameterization ('gauss' for the headline 5.24e8 s Rolke model,
    'lognorm' for the 5.33e8 s log-normal Rolke model). Fixes true nuisances at the
    conditional MLE theta_hat_hat(g) and fluctuates both Poisson counts n_i and auxiliary
    constraint observables z_aux ~ N(theta_hat_hat, I).
    Computes two-sided Feldman-Cousins p_FC, one-sided p_1sided, CL_b, and CL_s.
    """
    rng = np.random.default_rng(seed)
    nuc_list = [] if cov_logR is None else cov_logR[0]
    L_R = None if cov_logR is None else np.linalg.cholesky(cov_logR[1])

    exp_idx, idx = [], 0
    for e in exps_tb:
        ie = idx if e['rel_eps'] > 0 else -1
        if ie >= 0:
            idx += 1
        ib = idx if (e['rel_b'] > 0 and e['bins'][0][1] > 0) else -1
        if ib >= 0:
            idx += 1
        exp_idx.append((ie, ib))
    n_exp_nuis = idx
    n_R_nuis = len(nuc_list)
    n_tot = n_exp_nuis + n_R_nuis
    nuc_to_pos = {nuc: k for k, nuc in enumerate(nuc_list)}

    c_vec = np.array([
        (e['bins'][0][2] * e['bins'][0][3] / 1e16) if e['nuc'] == 'free'
        else (e['bins'][0][2] * e['bins'][0][3] * SEC_PER_YR / (R_nom[e['nuc']] * 1e39))
        for e in exps_tb
    ])
    b0_vec = np.array([e['bins'][0][1] for e in exps_tb])
    re_s = np.array([e['rel_eps'] for e in exps_tb])
    rb_s = np.array([e['rel_b'] for e in exps_tb])
    n_obs0 = np.array([e['bins'][0][0] for e in exps_tb])

    bounds = []
    for ei, e in enumerate(exps_tb):
        ie, ib = exp_idx[ei]
        if ie >= 0:
            bounds.append((-6.0, 6.0) if nuis_dist == 'lognorm' else (max(-6.0, -0.99 / re_s[ei]), 6.0))
        if ib >= 0:
            bounds.append((-6.0, 6.0) if nuis_dist == 'lognorm' else (max(-6.0, -0.9999 / rb_s[ei]), 6.0))
    for _ in range(n_R_nuis):
        bounds.append((-6.0, 6.0))
    b_lo = np.array([b[0] + 1e-3 for b in bounds])
    b_hi = np.array([b[1] - 1e-3 for b in bounds])

    def eval_nll_grad(theta, g, n_vec, z_aux, need_dg=False):
        diff = theta - z_aux
        grad = diff.copy()
        nll = 0.5 * np.dot(diff, diff)
        dg = 0.0
        if n_R_nuis > 0:
            d_R = L_R @ theta[n_exp_nuis:]
            grad_dR = np.zeros(n_R_nuis)
        for ei, e in enumerate(exps_tb):
            ie, ib = exp_idx[ei]
            if ie >= 0:
                if nuis_dist == 'lognorm':
                    re = np.exp(re_s[ei] * theta[ie])
                    dre = re_s[ei] * re
                else:
                    re = 1.0 + re_s[ei] * theta[ie]
                    if re <= 1e-4:
                        return (1e30, np.zeros_like(theta), 0.0) if need_dg else (1e30, np.zeros_like(theta))
                    dre = re_s[ei]
            else:
                re, dre = 1.0, 0.0
            if ib >= 0:
                if nuis_dist == 'lognorm':
                    rb = np.exp(rb_s[ei] * theta[ib])
                    drb = rb_s[ei] * rb
                else:
                    rb = 1.0 + rb_s[ei] * theta[ib]
                    if rb < 0.0:
                        return (1e30, np.zeros_like(theta), 0.0) if need_dg else (1e30, np.zeros_like(theta))
                    drb = rb_s[ei]
            else:
                rb, drb = 1.0, 0.0
            k = nuc_to_pos.get(e['nuc'], -1)
            rR = np.exp(d_R[k]) if k >= 0 else 1.0
            scale_i = c_vec[ei] * (re / rR)
            mu = g * scale_i
            lam = mu + b0_vec[ei] * rb
            ni = n_vec[ei]
            if ni > 0:
                if lam <= 1e-14:
                    return (1e30, np.zeros_like(theta), 0.0) if need_dg else (1e30, np.zeros_like(theta))
                nll -= ni * np.log(lam) - lam - gammaln(ni + 1.0)
                dn = 1.0 - ni / lam
            else:
                nll += lam
                dn = 1.0
            if need_dg:
                dg += dn * scale_i
            if ie >= 0:
                grad[ie] += dn * (g * c_vec[ei] / rR) * dre
            if ib >= 0:
                grad[ib] += dn * b0_vec[ei] * drb
            if k >= 0:
                grad_dR[k] += dn * (-mu)
        if n_R_nuis > 0:
            grad[n_exp_nuis:] += L_R.T @ grad_dR
        if need_dg:
            return nll, grad, dg
        return nll, grad

    bounds_joint = [(0.0, max(1.0, 10.0 * g_test))] + bounds

    def fit_cond(g, n_vec, z_aux, x0=None):
        if x0 is None:
            x0 = np.clip(z_aux, b_lo, b_hi)
        res = minimize(eval_nll_grad, x0, args=(float(g), n_vec, z_aux), jac=True,
                       method='L-BFGS-B', bounds=bounds, options={'ftol': 1e-10, 'gtol': 1e-6})
        return res.fun, res.x

    def fit_joint(n_vec, z_aux, g0, th0):
        def obj_j(x):
            nll, gr, dg = eval_nll_grad(x[1:], x[0], n_vec, z_aux, need_dg=True)
            out_g = np.empty_like(x)
            out_g[0] = dg
            out_g[1:] = gr
            return nll, out_g
        x0 = np.empty(n_tot + 1)
        x0[0] = g0
        x0[1:] = th0
        res = minimize(obj_j, x0, jac=True, method='L-BFGS-B',
                       bounds=bounds_joint, options={'ftol': 1e-10, 'gtol': 1e-6})
        return res.fun, float(res.x[0])

    def q_for_data(n_vec, z_aux, need_fc=True):
        nll_t, th_t = fit_cond(g_test, n_vec, z_aux)
        _, _, dg_t = eval_nll_grad(th_t, g_test, n_vec, z_aux, need_dg=True)
        # By envelope theorem, d(prof_nll)/dg|_{g_test} = dg_t.
        # If dg_t < 0, global MLE g_hat > g_test => one-sided q_1 = 0 immediately!
        if (not need_fc) and (dg_t < 0.0):
            return 0.0, 0.0
        nll_min, g_hat = fit_joint(n_vec, z_aux, g_test, th_t)
        q_fc = 2.0 * max(0.0, nll_t - min(nll_t, nll_min))
        q_1s = 0.0 if g_hat > g_test else q_fc
        return q_1s, q_fc

    z0 = np.zeros(n_tot)
    q1_obs, qfc_obs = q_for_data(n_obs0, z0)
    _, th_hat_sb = fit_cond(g_test, n_obs0, z0)
    _, th_hat_b = fit_cond(0.0, n_obs0, z0)

    def lam_from_theta(g, th):
        d_R = L_R @ th[n_exp_nuis:] if n_R_nuis > 0 else None
        lams = np.empty(len(exps_tb))
        for ei, e in enumerate(exps_tb):
            ie, ib = exp_idx[ei]
            if ie >= 0:
                re = np.exp(re_s[ei] * th[ie]) if nuis_dist == 'lognorm' else max(1e-4, 1.0 + re_s[ei] * th[ie])
            else:
                re = 1.0
            if ib >= 0:
                rb = np.exp(rb_s[ei] * th[ib]) if nuis_dist == 'lognorm' else max(0.0, 1.0 + rb_s[ei] * th[ib])
            else:
                rb = 1.0
            k = nuc_to_pos.get(e['nuc'], -1)
            rR = np.exp(d_R[k]) if k >= 0 else 1.0
            lams[ei] = max(0.0, g * c_vec[ei] * (re / rR) + b0_vec[ei] * rb)
        return lams

    lam_sb_cond = lam_from_theta(g_test, th_hat_sb)
    lam_b_cond = lam_from_theta(0.0, th_hat_b)

    def clip_z_aux(z_vec):
        if nuis_dist == 'gauss':
            for ei, e in enumerate(exps_tb):
                ie, ib = exp_idx[ei]
                if ie >= 0:
                    z_vec[ie] = max(z_vec[ie], -0.95 / re_s[ei])
                if ib >= 0:
                    z_vec[ib] = max(z_vec[ib], -0.95 / rb_s[ei])
        return z_vec

    q1_sb = np.empty(n_toys)
    qfc_sb = np.empty(n_toys)
    q1_b = np.empty(n_toys)
    for t in range(n_toys):
        n_sb = rng.poisson(lam_sb_cond)
        z_sb = clip_z_aux(th_hat_sb + rng.standard_normal(n_tot))
        q1_sb[t], qfc_sb[t] = q_for_data(n_sb, z_sb)

        n_b = rng.poisson(lam_b_cond)
        z_b = clip_z_aux(th_hat_b + rng.standard_normal(n_tot))
        q1_b[t], _ = q_for_data(n_b, z_b, need_fc=False)

    p1 = float(np.mean(q1_sb >= q1_obs))
    pfc = float(np.mean(qfc_sb >= qfc_obs))
    clb = float(np.mean(q1_b >= q1_obs))
    cls = p1 / max(clb, 1e-6)
    return q1_obs, qfc_obs, p1, pfc, clb, cls, float(np.quantile(qfc_sb, 0.90))


# ==============================================================================
# SECTION 4: 4-LOOP alpha_s(mu) + 2-LOOP BUCHOFF-WAGMAN RG & JOINT UV SCALES
# ==============================================================================
def qcd_beta_coeffs(nf):
    b0 = 11.0 - (2.0 / 3.0) * nf
    b1 = 102.0 - (38.0 / 3.0) * nf
    b2 = 2857.0 / 2.0 - (5033.0 / 18.0) * nf + (325.0 / 54.0) * nf ** 2
    b3 = (
        (149753.0 / 6.0 + 3564.0 * ZETA3)
        - (1078361.0 / 162.0 + 6508.0 / 27.0 * ZETA3) * nf
        + (50065.0 / 162.0 + 6472.0 / 81.0 * ZETA3) * nf ** 2
        + (1093.0 / 729.0) * nf ** 3
    )
    return b0, b1, b2, b3


def run_alpha_s_segment(as_start, mu_start, mu_end, nf):
    if abs(mu_end - mu_start) / mu_start < 1e-12:
        return as_start
    b0, b1, b2, b3 = qcd_beta_coeffs(nf)
    def rhs(t, y):
        a = y[0] / (4.0 * np.pi)
        return [4.0 * np.pi * (-2.0 * (b0 * a ** 2 + b1 * a ** 3 + b2 * a ** 4 + b3 * a ** 5))]
    sol = solve_ivp(rhs, [np.log(mu_start), np.log(mu_end)], [as_start],
                    method='DOP853', rtol=1e-12, atol=1e-14)
    return float(sol.y[0, -1])


def alpha_s_4loop(mu, as_mz=0.1180, mz=91.1876, mb=4.18, mt_pole=172.76, mc=1.27):
    """
    4-loop MSbar alpha_s(mu) with 2-loop CKS (hep-ph/9708255) threshold decoupling:
      - At MSbar masses m_b(m_b)=4.18 GeV and m_c(m_c)=1.27 GeV (going down nf -> nf-1):
          alpha_s^(nf-1)(m_q) = alpha_s^(nf)(m_q) * [1 + (11/72) (alpha_s/pi)^2]
      - At top pole mass M_t=172.76 GeV (going up 5 -> 6):
          alpha_s^(6)(M_t) = alpha_s^(5)(M_t) * [1 + (7/24) (alpha_s/pi)^2]
    """
    if mu >= mt_pole:
        as_mt_5 = run_alpha_s_segment(as_mz, mz, mt_pole, 5)
        as_mt_6 = as_mt_5 * (1.0 + (7.0 / 24.0) * (as_mt_5 / np.pi) ** 2)
        return run_alpha_s_segment(as_mt_6, mt_pole, mu, 6), 6
    elif mu >= mb:
        return run_alpha_s_segment(as_mz, mz, mu, 5), 5
    elif mu >= mc:
        as_mb_5 = run_alpha_s_segment(as_mz, mz, mb, 5)
        as_mb_4 = as_mb_5 * (1.0 + (11.0 / 72.0) * (as_mb_5 / np.pi) ** 2)
        return run_alpha_s_segment(as_mb_4, mb, mu, 4), 4
    else:
        as_mb_5 = run_alpha_s_segment(as_mz, mz, mb, 5)
        as_mb_4 = as_mb_5 * (1.0 + (11.0 / 72.0) * (as_mb_5 / np.pi) ** 2)
        as_mc_4 = run_alpha_s_segment(as_mb_4, mb, mc, 4)
        as_mc_3 = as_mc_4 * (1.0 + (11.0 / 72.0) * (as_mc_4 / np.pi) ** 2)
        return run_alpha_s_segment(as_mc_3, mc, mu, 3), 3


def gamma_nnbar(op, nf):
    """Buchoff & Wagman (2016/2018, arXiv:1506.00647 Table I) 1- and 2-loop MSbar gamma_I."""
    if op == 'Q1':  return 4.0,  335.0 / 3.0 - 34.0 * nf / 9.0
    if op == 'Q2':  return -4.0,  91.0 / 3.0 - 26.0 * nf / 9.0
    if op == 'Q3':  return 0.0,   64.0 - 10.0 * nf / 3.0
    if op == 'Q4':  return 24.0, 229.0 - 46.0 * nf / 3.0
    if op == 'Q5':  return 12.0, 238.0 - 14.0 * nf
    if op == 'Q1t': return 4.0,  797.0 / 3.0 - 118.0 * nf / 9.0
    if op == 'Q3t': return 0.0,  218.0 - 38.0 * nf / 3.0
    raise ValueError(op)


def rg_factor_MSbar(op, mu_high, mu_low=2.0, as_mz=0.1180, mb=4.18, mt_pole=172.76):
    """Exact 2-loop MSbar RG factor U_I(mu_high, mu_low) across MSbar m_b and pole M_t thresholds."""
    as_mb_5 = run_alpha_s_segment(as_mz, 91.1876, mb, 5)
    as_mb_4 = as_mb_5 * (1.0 + (11.0 / 72.0) * (as_mb_5 / np.pi) ** 2)
    as_mt_5 = run_alpha_s_segment(as_mz, 91.1876, mt_pole, 5)
    as_mt_6 = as_mt_5 * (1.0 + (7.0 / 24.0) * (as_mt_5 / np.pi) ** 2)

    def seg(mu1, mu2, nf):
        b0, b1, b2, b3 = qcd_beta_coeffs(nf)
        g0, g1 = gamma_nnbar(op, nf)
        if nf == 4:
            a_start = run_alpha_s_segment(as_mb_4, mb, mu1, 4)
        elif nf == 5:
            a_start = run_alpha_s_segment(as_mz, 91.1876, mu1, 5)
        else:
            a_start = run_alpha_s_segment(as_mt_6, mt_pole, mu1, 6)
        def rhs(t, y):
            a = y[0] / (4.0 * np.pi)
            da_dt = -2.0 * (b0 * a ** 2 + b1 * a ** 3 + b2 * a ** 4 + b3 * a ** 5)
            return [4.0 * np.pi * da_dt, -(g0 * a + g1 * a ** 2)]
        sol = solve_ivp(rhs, [np.log(mu1), np.log(mu2)], [a_start, 0.0],
                        method='DOP853', rtol=1e-12, atol=1e-14)
        return float(np.exp(sol.y[1, -1]))

    U = 1.0
    if mu_high <= mb:
        return seg(mu_low, mu_high, 4)
    U *= seg(mu_low, mb, 4)
    if mu_high <= mt_pole:
        return U * seg(mb, mu_high, 5)
    U *= seg(mb, mt_pole, 5)
    U *= seg(mt_pole, mu_high, 6)
    return U


def main():
    t_start = time.time()
    print("=" * 84)
    print("PC-1514 (PC-001514) STANDALONE VERIFICATION SUITE")
    print("=" * 84)

    # --------------------------------------------------------------------------
    # SECTION 1: STERNHEIMER ODE & MULTI-NUCLEUS COVARIANCE Sigma_R
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] Coupled Radial Sternheimer ODE & Multi-Nucleus Covariance Sigma_R")
    r, nucs = prepare_nuclei(dr=0.025)

    # 1a. Benchmarks
    c90, max_err_90 = eval_TR_all(r, nucs, 1.3, 1.9, beta=0.90)
    c85, max_err_85 = eval_TR_all(r, nucs, 1.3, 1.9, beta=0.85)
    zr, max_err_zr = eval_TR_all(r, nucs, 1.3, 1.9, beta=0.0)
    max_id_err = max(max_err_90, max_err_85, max_err_zr)
    assert max_id_err < 1e-12, f"Sternheimer Eq.(10) identity mismatch: {max_id_err}"

    # Barrow-Richard (2022) Eq. (5) DGR-2 WS benchmark on 16O
    V_dgr2 = -(107.0 + 222.0j) / (1.0 + np.exp((r - 2.388) / 0.523))
    mu_o = M_N * 15.0 / 16.0
    g_dgr2 = sum(
        occ * solve_sternheimer(r, mu_o, l, nucs['16O_SM'][3][(nr, l, tj)][0],
                                nucs['16O_SM'][3][(nr, l, tj)][1], V_dgr2)[1]
        for (nr, l, tj, occ) in O16_SM
    ) / 8.0
    TR_dgr2 = 1.0 / (g_dgr2 * HBAR_MEV_S) / 1e23

    print(f"  Eq.(10) width-identity max relative discrepancy : {max_id_err:.2e}  [PASS < 1e-12]")
    print(f"  16O SM (FG08 beta=0.90) : T_R = {c90['16O_SM']:.4f}e23 s^-1  (FG08 pub: 0.543, diff {(c90['16O_SM']-0.543)/0.543*100:+.2f}%)")
    print(f"  16O TI (FG08 beta=0.90) : T_R = {c90['16O_TI']:.4f}e23 s^-1  (FG08 pub: 0.517, diff {(c90['16O_TI']-0.517)/0.517*100:+.2f}%)")
    print(f"  40Ar SM (beta=0.90)     : T_R = {c90['40Ar_SM']:.4f}e23 s^-1  (BGPR20 pub: 0.56, diff {(c90['40Ar_SM']-0.560)/0.560*100:+.2f}%)")
    print(f"  56Fe SM (FG08 beta=0.90): T_R = {c90['56Fe_SM']:.4f}e23 s^-1  (FG08 pub: 0.666, diff {(c90['56Fe_SM']-0.666)/0.666*100:+.2f}%)")
    print(f"  16O Zero-range (beta=0) : T_R = {zr['16O_SM']:.4f}e23 s^-1  (Barrow22 pub: 0.65)")
    print(f"  16O DGR-2 WS Eq.(5)     : T_R = {TR_dgr2:.4f}e23 s^-1  (Barrow22 pub: 0.65)")
    assert abs(c90['16O_SM'] - 0.543) / 0.543 < 0.015
    assert abs(c90['16O_TI'] - 0.517) / 0.517 < 0.03
    assert abs(c90['40Ar_SM'] - 0.560) / 0.560 < 0.045
    assert abs(c90['56Fe_SM'] - 0.666) / 0.666 < 0.05

    # 1b. Parametric antiprotonic-atom covariance Sigma_R^param (FGM05 nucl-th/0504030)
    keys3 = ['16O_TI', '40Ar_SM', '56Fe_SM']
    h_re, h_im, h_be, h_sk = 0.05, 0.05, 0.025, 0.05
    p_re, _ = eval_TR_all(r, nucs, 1.3 + h_re, 1.9, 0.85)
    m_re, _ = eval_TR_all(r, nucs, 1.3 - h_re, 1.9, 0.85)
    p_im, _ = eval_TR_all(r, nucs, 1.3, 1.9 + h_im, 0.85)
    m_im, _ = eval_TR_all(r, nucs, 1.3, 1.9 - h_im, 0.85)
    p_be, _ = eval_TR_all(r, nucs, 1.3, 1.9, 0.85 + h_be)
    m_be, _ = eval_TR_all(r, nucs, 1.3, 1.9, 0.85 - h_be)
    p_sk, _ = eval_TR_all(r, nucs, 1.3, 1.9, 0.85, dr_skin_shift=+h_sk)
    m_sk, _ = eval_TR_all(r, nucs, 1.3, 1.9, 0.85, dr_skin_shift=-h_sk)

    J = np.zeros((3, 4))
    for col, (pp, mm, hh, sig) in enumerate([
        (p_re, m_re, h_re, 0.1), (p_im, m_im, h_im, 0.1),
        (p_be, m_be, h_be, 0.05), (p_sk, m_sk, h_sk, 0.05)
    ]):
        J[:, col] = [(pp[k] - mm[k]) / (2.0 * hh) * sig / c85[k] for k in keys3]

    cov_opt = J[:, :3] @ J[:, :3].T
    sd_opt = np.sqrt(np.diag(cov_opt))
    corr_opt = cov_opt / np.outer(sd_opt, sd_opt)
    print(f"  Antiprotonic-atom parametric rel. std (16O_TI, 40Ar, 56Fe): "
          f"({sd_opt[0]*100:.2f}%, {sd_opt[1]*100:.2f}%, {sd_opt[2]*100:.2f}%)")
    print(f"  Optical-potential correlation matrix rho_opt:")
    for row_lbl, row in zip(keys3, corr_opt):
        print(f"    {row_lbl:7s}: [{row[0]:+.4f}, {row[1]:+.4f}, {row[2]:+.4f}]")
    assert np.all(sd_opt > 0.035) and np.all(sd_opt < 0.045)
    assert np.all(corr_opt > 0.96)

    # 1c. Extreme optical-potential model sweep: cross-nucleus ratios Fe/O and Ar/O
    fe_o_ratios, ar_o_ratios = [], []
    print("  Extreme optical-potential sweep (cross-nucleus ratio stability):")
    for label, rb, ib, be in [
        ("FG05 central (1.3,1.9,0.85)", 1.3, 1.9, 0.85),
        ("FG08 central (1.3,1.9,0.90)", 1.3, 1.9, 0.90),
        ("Zero-range   (1.3,1.9,0.00)", 1.3, 1.9, 0.00),
        ("Shallow Re  (0.65,1.9,0.85)", 0.65, 1.9, 0.85),
        ("Deep Re      (2.6,1.9,0.85)", 2.6, 1.9, 0.85),
        ("Weak Im      (1.3,1.3,0.85)", 1.3, 1.3, 0.85),
        ("Strong Im    (1.3,2.8,0.85)", 1.3, 2.8, 0.85),
    ]:
        rm, _ = eval_TR_all(r, nucs, rb, ib, be)
        r_feo = rm['56Fe_SM'] / rm['16O_TI']
        r_aro = rm['40Ar_SM'] / rm['16O_TI']
        fe_o_ratios.append(r_feo)
        ar_o_ratios.append(r_aro)
        print(f"    {label}: 16O_TI={rm['16O_TI']:.4f}, 40Ar={rm['40Ar_SM']:.4f}, 56Fe={rm['56Fe_SM']:.4f} | "
              f"Fe/O={r_feo:.3f}, Ar/O={r_aro:.3f}")
    print(f"  Sweep range: R(56Fe)/R(16O_TI) in [{min(fe_o_ratios):.3f}, {max(fe_o_ratios):.3f}] "
          f"(vs inconsistent SK21/PDG pairing 1.4/0.517 = {1.4/0.517:.3f}!)")
    print(f"               R(40Ar)/R(16O_TI) in [{min(ar_o_ratios):.3f}, {max(ar_o_ratios):.3f}]")
    assert min(fe_o_ratios) > 1.15 and max(fe_o_ratios) < 1.45

    # Build covariance matrices for (16O, 40Ar, 56Fe, 2H):
    NUC4 = ['16O', '40Ar', '56Fe', '2H']
    SIG_2H_HM = 0.0316 / 0.260  # Haidenbauer-Meissner (2020): 0.260 +/- 0.0316 (12.15%)
    C_param = np.zeros((4, 4))
    C_param[:3, :3] = cov_opt + np.diag([0.025 ** 2, 0.015 ** 2, 0.015 ** 2])
    C_param[3, 3] = SIG_2H_HM ** 2

    # Full 20% correlated Sigma_R (19% shared interior-extrapolation + 6% nucleus-specific across A>=16; total 19.92%, rho=0.909)
    C_full = np.zeros((4, 4))
    C_full[:3, :3] = (0.19 ** 2) * np.ones((3, 3)) + np.diag([0.06 ** 2, 0.06 ** 2, 0.06 ** 2])
    C_full[3, 3] = SIG_2H_HM ** 2
    C_sk_full = np.array([[0.19 ** 2 + 0.06 ** 2]])

    # --------------------------------------------------------------------------
    # SECTION 2: INDIVIDUAL-EXPERIMENT BENCHMARK REPRODUCTIONS
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Individual-Experiment Benchmark Reproductions (Zero Double-Counting)")
    R_STD = {'16O': 0.517, '40Ar': 0.560, '56Fe': 0.666, '2H': 0.260}
    R_STERN = {'16O': c90['16O_TI'], '40Ar': c90['40Ar_SM'], '56Fe': c90['56Fe_SM'], '2H': 0.260}
    R_DGR_FE = {'16O': 0.517, '40Ar': 0.560, '56Fe': 1.400, '2H': 0.248}
    R_OOST = {'16O': 0.517, '40Ar': 0.560, '56Fe': 0.666, '2H': 0.110}

    # 1. Super-K SK-I-IV (2021)
    mu_sk = rolke_single_bin(11, 9.3, 0.28 * 9.3, 0.33, cl=0.90, bounded=True)
    Tm_sk = E_SK_TOT * 0.041 / mu_sk
    tau_sk_fix = np.sqrt(Tm_sk * SEC_PER_YR / (R_STD['16O'] * 1e23)) / 1e8
    print(f"  1. Super-K SK-I-IV (2021) [Rolke B] : mu90={mu_sk:.2f}, T_m={Tm_sk:.2e} yr (pub 3.6e32), tau={tau_sk_fix:.2f}e8 s (pub 4.7)")
    assert abs(Tm_sk - 3.6e32) / 3.6e32 < 0.015 and abs(tau_sk_fix - 4.7) / 4.7 < 0.01

    # Validation only (EXCLUDED from global fit): Super-K SK-I (2015, 1109.4227) Bayesian Eq.(2)
    # 1489.2 d = 2.45e34 n-yr, eps=12.1% +/- 22.9% (plus 3.0% exposure syst, Table II => 23.1%), n=24, b=24.1 +/- 23.7%
    E_sk1 = 2.45e34
    sig_sk1_norm = np.hypot(0.229, 0.030)
    mu_sk1_0 = bayes_single_quad(24, 24.1, 0.237 * 24.1, sig_sk1_norm, cl=0.90, rel_R=0.0)
    mu_sk1_invR = bayes_single_quad(24, 24.1, 0.237 * 24.1, np.hypot(sig_sk1_norm, 0.30), cl=0.90, rel_R=0.0)
    Tm_sk1 = E_sk1 * 0.121 / mu_sk1_0
    tau_sk1_fix = np.sqrt(Tm_sk1 * SEC_PER_YR / (R_STD['16O'] * 1e23)) / 1e8
    tau_sk1_invR = np.sqrt((E_sk1 * 0.121 / mu_sk1_invR) * SEC_PER_YR / (R_STD['16O'] * 1e23)) / 1e8
    print(f"     [EXCLUDED subset] SK-I (2015) [Bayes]: T_m={Tm_sk1:.2e} yr (pub 1.9e32), "
          f"tau={tau_sk1_fix:.2f}(fix R, pub 3.4)/{tau_sk1_invR:.2f}(30% quad in 1/R, pub 2.7)e8 s")
    assert abs(Tm_sk1 - 1.9e32) / 1.9e32 < 0.02 and abs(tau_sk1_fix - 3.4) < 0.05 and abs(tau_sk1_invR - 2.7) < 0.20

    # 2. SNO (2017)
    mu_sno_b = rolke_single_bin(23, 30.5, 0.245 * 30.5, 0.117, cl=0.90, bounded=True)
    mu_sno_u = rolke_single_bin(23, 30.5, 0.245 * 30.5, 0.117, cl=0.90, bounded=False)
    Tm_sno_b = 20.47e31 * 0.540 / mu_sno_b
    Tm_sno_u = 20.47e31 * 0.540 / mu_sno_u
    tau_sno_b_hm = np.sqrt(Tm_sno_b * SEC_PER_YR / (R_STD['2H'] * 1e23)) / 1e8
    tau_sno_b_oo = np.sqrt(Tm_sno_b * SEC_PER_YR / (R_OOST['2H'] * 1e23)) / 1e8
    print(f"  2. SNO (2017) [Rolke B/UB]          : mu90={mu_sno_b:.2f}/{mu_sno_u:.2f} (pub 9.38/7.46), "
          f"T_m={Tm_sno_b:.2e}/{Tm_sno_u:.2e} yr (pub 1.18/1.48e31), tau_B={tau_sno_b_hm:.2f}(HM20)/{tau_sno_b_oo:.2f}(Oost)e8 s")
    assert abs(mu_sno_b - 9.38) < 0.03 and abs(mu_sno_u - 7.46) < 0.03

    # 3. Soudan 2 (2002)
    mu_sd2 = feldman_cousins_exact_poisson(5, 4.5, cl=0.90)
    Tm_sd2 = 21.924e32 * 0.18 / mu_sd2
    tau_sd2_dgr = np.sqrt(Tm_sd2 * SEC_PER_YR / (1.400e23)) / 1e8
    tau_sd2_fg = np.sqrt(Tm_sd2 * SEC_PER_YR / (0.666e23)) / 1e8
    print(f"  3. Soudan 2 (2002) [FC]             : mu90={mu_sd2:.2f} (pub 5.5), T_m={Tm_sd2:.2e} yr (pub 7.2e31), "
          f"tau={tau_sd2_dgr:.2f}(old DGR) -> {tau_sd2_fg:.2f}(FG08)e8 s")
    assert abs(mu_sd2 - 5.5) < 0.05 and abs(Tm_sd2 - 7.2e31) / 7.2e31 < 0.015

    # 4. Frejus (1990)
    Tm_fr = 5.0e32 * 0.30 / (-np.log(0.10))
    tau_fr_dgr = np.sqrt(Tm_fr * SEC_PER_YR / (1.400e23)) / 1e8
    tau_fr_fg = np.sqrt(Tm_fr * SEC_PER_YR / (0.666e23)) / 1e8
    print(f"  4. Frejus (1990) [n=0]              : T_m={Tm_fr:.2e} yr (pub 6.5e31), tau={tau_fr_dgr:.2f}(old DGR) -> {tau_fr_fg:.2f}(FG08)e8 s")
    assert abs(Tm_fr - 6.5e31) / 6.5e31 < 0.01

    # 5. Kamiokande (1986)
    Tm_kam = 3.0e32 * 0.33 / (-np.log(0.10))
    tau_kam = np.sqrt(Tm_kam * SEC_PER_YR / (0.517e23)) / 1e8
    print(f"  5. Kamiokande (1986) [n=0]          : T_m={Tm_kam:.2e} yr (pub 4.3e31), tau={tau_kam:.2f}(FG08)e8 s")
    assert abs(Tm_kam - 4.3e31) / 4.3e31 < 0.01

    # 6. IMB (1984)
    mu_imb = 0.5 * chi2.ppf(0.90, 2 * (3 + 1))  # 6.6808
    Tm_imb = 3.2e32 * 0.50 / mu_imb
    print(f"  6. IMB (1984) [n=3, unsub. b]       : mu90={mu_imb:.2f}, T_m={Tm_imb:.2e} yr (pub 2.4e31)")
    assert abs(Tm_imb - 2.4e31) / 2.4e31 < 0.01

    # 7. ILL (1994): cross-check calibrated eps*N*<t^2> = 1.703e16 s^2 against published beam parameters
    # I = 1.25e11 n/s, T = 2.4e7 s, sqrt(<t^2>) = 0.109 s, eps ~ 0.48 (Baldo-Ceolin 1994 / Phillips 2016)
    nt2_ill_beam = 0.48 * 1.25e11 * 2.4e7 * (0.109 ** 2)
    tau_ill = np.sqrt(NT2_ILL / (-np.log(0.10))) / 1e8
    print(f"  7. ILL (1994) [free n, n=0, b=0]    : tau={tau_ill:.2f}e8 s (pub 0.86; eps*N*<t^2>={NT2_ILL:.3e} vs beam {nt2_ill_beam:.3e} s^2)")
    assert abs(NT2_ILL - nt2_ill_beam) / NT2_ILL < 0.02

    # 8. MicroBooNE (2023/2024, arXiv:2308.03924): single-bin TRolke on CNN selection
    # eff=(70.22 +/- 6.04)% [8.61% rel], b=3.20 +/- 0.57(syst.) [17.68% rel], n=2
    mu_ub_u = rolke_single_bin(2, 3.20, 0.57, 0.0861, cl=0.90, bounded=False)
    mu_ub_b = rolke_single_bin(2, 3.20, 0.57, 0.0861, cl=0.90, bounded=True)
    Tm_ub_u = 3.32e26 * 0.7022 / mu_ub_u
    Tm_ub_b = 3.32e26 * 0.7022 / mu_ub_b
    print(f"  8. MicroBooNE (2023/24) [40Ar TRolke]: T_m={Tm_ub_u:.2e}(UB)/{Tm_ub_b:.2e}(B) yr (pub 1.1e26 yr; global weight < 1e-7)")
    assert abs(Tm_ub_u - 1.1e26) / 1.1e26 < 0.06

    # --------------------------------------------------------------------------
    # SECTION 3: GLOBAL 8-EXPERIMENT, 5-TARGET COMBINATION
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Global 8-Experiment, 5-Target Combination & Sensitivity Studies")
    exps_all = get_experiments('pooled', 'pooled', include_imb=True, true_bkg_n0=False)
    exps_all_tb = get_experiments('pooled', 'pooled', include_imb=True, true_bkg_n0=True)
    exps_mp = get_experiments('4period', '3phase', include_imb=True, true_bkg_n0=False)
    exps_sk = [exps_all[0]]
    exps_sk_4p = [exps_mp[0]]

    # 3a. Exact n=0 background-factorization identity check
    r_fix_b0 = profile_likelihood_global(exps_all, R_STD, cov_logR=None, bounded=True)
    r_fix_tb = profile_likelihood_global(exps_all_tb, R_STD, cov_logR=None, bounded=True)
    r_ful_b0 = profile_likelihood_global(exps_all, R_STD, cov_logR=(NUC4, C_full), bounded=True)
    r_ful_tb = profile_likelihood_global(exps_all_tb, R_STD, cov_logR=(NUC4, C_full), bounded=True)
    diff_fact = max(abs(r_fix_b0['tau_ul'] - r_fix_tb['tau_ul']), abs(r_ful_b0['tau_ul'] - r_ful_tb['tau_ul']))
    print(f"  Exact n=0 factorization check |tau(b_true) - tau(b=0)| = {diff_fact:.2e}  [PASS < 1e-5]")
    assert diff_fact < 1e-5

    # 3b. Profile likelihood summary
    r_sk_fix = profile_likelihood_global(exps_sk, R_STD, cov_logR=None, bounded=True)
    r_sk_4p_fix = profile_likelihood_global(exps_sk_4p, R_STD, cov_logR=None, bounded=True)
    r_sk_ful = profile_likelihood_global(exps_sk, R_STD, cov_logR=(['16O'], C_sk_full), bounded=True)
    r_all_par = profile_likelihood_global(exps_all, R_STD, cov_logR=(NUC4, C_param), bounded=True)
    r_all_ful_ub = profile_likelihood_global(exps_all, R_STD, cov_logR=(NUC4, C_full), bounded=False)
    r_all_ful_ln = profile_likelihood_global(exps_all, R_STD, cov_logR=(NUC4, C_full), nuis_dist='lognorm', bounded=True)
    r_mp_fix = profile_likelihood_global(exps_mp, R_STD, cov_logR=None, bounded=True)
    r_mp_ful = profile_likelihood_global(exps_mp, R_STD, cov_logR=(NUC4, C_full), bounded=True)
    r_all_stern = profile_likelihood_global(exps_all, R_STERN, cov_logR=None, bounded=True)
    r_all_oost = profile_likelihood_global(exps_all, R_OOST, cov_logR=None, bounded=True)
    r_all_dgrfe = profile_likelihood_global(exps_all, R_DGR_FE, cov_logR=None, bounded=True)

    d_1s = chi2.ppf(0.80, 1)  # 1.64237 for 1-sided 90% CL q_mu
    r_sk_1s_fix = profile_likelihood_global(exps_sk, R_STD, cov_logR=None, bounded=True, d_crit=d_1s)
    r_sk_1s_ful = profile_likelihood_global(exps_sk, R_STD, cov_logR=(['16O'], C_sk_full), bounded=True, d_crit=d_1s)
    r_all_1s_fix = profile_likelihood_global(exps_all, R_STD, cov_logR=None, bounded=True, d_crit=d_1s)
    r_all_1s_ful = profile_likelihood_global(exps_all, R_STD, cov_logR=(NUC4, C_full), bounded=True, d_crit=d_1s)

    print(f"  Global MLE (full 20% R): g_hat = {r_ful_b0['g_hat']:.5f}, TS_0 = {r_ful_b0['ts0']:.4f} ({np.sqrt(r_ful_b0['ts0']):.2f} sigma)")
    print(f"  Rolke B (fixed FG08/HM20 R)        : SK={r_sk_fix['tau_ul']:.3f} (4p:{r_sk_4p_fix['tau_ul']:.3f}) -> Global={r_fix_b0['tau_ul']:.3f}e8 s (4p+3p:{r_mp_fix['tau_ul']:.3f}) | rate gain {(r_sk_fix['g_ul']/r_fix_b0['g_ul']-1)*100:+.1f}%")
    print(f"  Rolke B (parametric Sigma_R^param) : Global={r_all_par['tau_ul']:.3f}e8 s")
    print(f"  Rolke B (full 20% Sigma_R^full)    : SK={r_sk_ful['tau_ul']:.3f} -> Global={r_ful_b0['tau_ul']:.3f}e8 s (UB:{r_all_ful_ub['tau_ul']:.3f}, 4p+3p:{r_mp_ful['tau_ul']:.3f}, LN:{r_all_ful_ln['tau_ul']:.3f}) | rate gain {(r_sk_ful['g_ul']/r_ful_b0['g_ul']-1)*100:+.1f}% (vs SK fixed-R: {(r_sk_fix['g_ul']/r_ful_b0['g_ul']-1)*100:+.1f}%)")
    print(f"  Nuclear-model check (fixed R)      : Sternheimer={r_all_stern['tau_ul']:.3f}, Oosterhof R_d={r_all_oost['tau_ul']:.3f}, old DGR Fe={r_all_dgrfe['tau_ul']:.3f}e8 s")
    print(f"  One-sided q_mu (fixed / 20% R)     : SK={r_sk_1s_fix['tau_ul']:.3f}/{r_sk_1s_ful['tau_ul']:.3f} -> Global={r_all_1s_fix['tau_ul']:.3f}/{r_all_1s_ful['tau_ul']:.3f}e8 s")
    assert r_ful_b0['tau_ul'] > 5.20 and abs(r_ful_b0['tau_ul'] - r_all_ful_ub['tau_ul']) < 1e-4
    assert r_fix_b0['tau_ul'] > 5.30

    # 3c. True-background Asimov expected sensitivity (using b_Frejus=2.5, b_Kam=0.9)
    exps_tb_clean = [e for e in get_experiments('pooled', 'pooled', include_imb=False, true_bkg_n0=True)
                     if e['name'] != 'MicroBooNE']
    exps_asimov = []
    for e in exps_tb_clean:
        e2 = dict(e)
        e2['bins'] = [(b0, b0, E_val, eps0) for (_, b0, E_val, eps0) in e['bins']]
        exps_asimov.append(e2)
    r_as_sk_fix = profile_likelihood_global(exps_asimov[:1], R_STD, cov_logR=None, bounded=True)
    r_as_all_fix = profile_likelihood_global(exps_asimov, R_STD, cov_logR=None, bounded=True)
    r_as_sk_ful = profile_likelihood_global(exps_asimov[:1], R_STD, cov_logR=(['16O'], C_sk_full), bounded=True)
    r_as_all_ful = profile_likelihood_global(exps_asimov, R_STD, cov_logR=(NUC4, C_full), bounded=True)
    print(f"  True-bkg Asimov sensitivity (fixed R) : SK={r_as_sk_fix['tau_ul']:.3f} -> Global={r_as_all_fix['tau_ul']:.3f}e8 s (rate gain {(r_as_sk_fix['g_ul']/r_as_all_fix['g_ul']-1)*100:+.1f}%)")
    print(f"  True-bkg Asimov sensitivity (20% R)   : SK={r_as_sk_ful['tau_ul']:.3f} -> Global={r_as_all_ful['tau_ul']:.3f}e8 s (rate gain {(r_as_sk_ful['g_ul']/r_as_all_ful['g_ul']-1)*100:+.1f}%)")

    # 3d. True-background frequentist profile-construction Toy-MC FC & CL_s verification (n_toys=1000, MATCHED nuis_dist)
    print("  True-bkg Profile-Construction Toy-MC FC & CL_s (full 20% Sigma_R^full, 1000 toys/pt, matched nuisances):")
    q1_sk, _, p1_sk, pfc_sk, clb_sk, cls_sk, q90_sk = true_bkg_toymc_fc_cls(
        exps_tb_clean[:1], R_STD, (['16O'], C_sk_full), 1.0 / (4.598 ** 2), nuis_dist='gauss', n_toys=1000, seed=101
    )
    print(f"    SK alone (Gauss) @ tau=4.60e8 s: q_obs={q1_sk:.3f} | p_FC={pfc_sk:.3f} (q90={q90_sk:.2f}) | p_1s={p1_sk:.3f}, CL_b={clb_sk:.3f}, CL_s={cls_sk:.3f}")
    fc_pts = {}
    for tau_t in [5.24, 5.50]:
        q1o, _, p1, pfc, clb, cls, q90 = true_bkg_toymc_fc_cls(
            exps_tb_clean, R_STD, (NUC4, C_full), 1.0 / (tau_t ** 2), nuis_dist='gauss', n_toys=1000, seed=202
        )
        fc_pts[tau_t] = (q1o, pfc, cls, clb)
        print(f"    Global   (Gauss) @ tau={tau_t:.2f}e8 s: q_obs={q1o:.3f} | p_FC={pfc:.3f} (q90={q90:.2f}) | p_1s={p1:.3f}, CL_b={clb:.3f}, CL_s={cls:.3f}")
    q1_ln, _, p1_ln, pfc_ln, clb_ln, cls_ln, q90_ln = true_bkg_toymc_fc_cls(
        exps_tb_clean, R_STD, (NUC4, C_full), 1.0 / (5.329 ** 2), nuis_dist='lognorm', n_toys=1000, seed=303
    )
    print(f"    Global   (LN)    @ tau=5.33e8 s: q_obs={q1_ln:.3f} | p_FC={pfc_ln:.3f} (q90={q90_ln:.2f}) | p_1s={p1_ln:.3f}, CL_b={clb_ln:.3f}, CL_s={cls_ln:.3f}")
    assert abs(fc_pts[5.24][0] - chi2.ppf(0.90, 1)) < 0.01, "Matched Gaussian q_obs at 5.24e8 s must equal chi2_0.90(1)!"
    assert fc_pts[5.24][1] < 0.115 and fc_pts[5.24][2] < 0.105, "Matched frequentist FC/CL_s must confirm Rolke 5.24e8 s!"

    # 3e. Bayesian marginalization: prior & nuisance-shape sensitivity (fine non-uniform grid, antithetic MC)
    b_sk_fix_g = bayesian_global_mc(exps_sk, R_STD, None, 'lognorm', 'flat_gamma', n_mc=80000, seed=1001)
    b_sk_ful_g = bayesian_global_mc(exps_sk, R_STD, (['16O'], C_sk_full), 'lognorm', 'flat_gamma', n_mc=80000, seed=1002)
    b_all_fix_g = bayesian_global_mc(exps_all, R_STD, None, 'lognorm', 'flat_gamma', n_mc=80000, seed=1003)
    b_all_par_g = bayesian_global_mc(exps_all, R_STD, (NUC4, C_param), 'lognorm', 'flat_gamma', n_mc=80000, seed=1004)
    b_all_ful_g = bayesian_global_mc(exps_all, R_STD, (NUC4, C_full), 'lognorm', 'flat_gamma', n_mc=80000, seed=1005)
    b_all_ful_dm = bayesian_global_mc(exps_all, R_STD, (NUC4, C_full), 'lognorm', 'flat_dm', n_mc=80000, seed=1006)
    b_all_fix_dm = bayesian_global_mc(exps_all, R_STD, None, 'lognorm', 'flat_dm', n_mc=80000, seed=1007)
    b_sk_ful_dm = bayesian_global_mc(exps_sk, R_STD, (['16O'], C_sk_full), 'lognorm', 'flat_dm', n_mc=80000, seed=1008)
    b_all_ful_tg = bayesian_global_mc(exps_all, R_STD, (NUC4, C_full), 'gauss', 'flat_gamma', n_mc=80000, seed=1009)
    b_sk_fix_tg = bayesian_global_mc(exps_sk, R_STD, None, 'gauss', 'flat_gamma', n_mc=80000, seed=1010)
    print("  Bayesian marginalization (prior & nuisance-shape sensitivity):")
    print(f"    LogNorm, flat Gamma_free (fixed / param / 20% R) : SK={b_sk_fix_g['tau_ul']:.3f}/-/{b_sk_ful_g['tau_ul']:.3f} -> "
          f"Global={b_all_fix_g['tau_ul']:.3f} / {b_all_par_g['tau_ul']:.3f} / {b_all_ful_g['tau_ul']:.3f}e8 s")
    print(f"    LogNorm, flat delta_m    (fixed / 20% R)         : SK=-/{b_sk_ful_dm['tau_ul']:.3f} -> "
          f"Global={b_all_fix_dm['tau_ul']:.3f} / {b_all_ful_dm['tau_ul']:.3f}e8 s")
    print(f"    Trunc-Gauss (r>0.05), flat Gamma_free            : SK(fix)={b_sk_fix_tg['tau_ul']:.3f} -> Global(20% R)={b_all_ful_tg['tau_ul']:.3f}e8 s")
    assert b_all_ful_g['tau_ul'] > b_sk_ful_g['tau_ul'] + 0.40
    assert b_all_ful_dm['tau_ul'] > b_all_ful_g['tau_ul'] + 0.90

    # 3f. Leave-one-out ablation & continuous 16O blind-spot envelope tau_90(F_O)
    print("  Leave-one-out ablation (Rolke B, full 20% Sigma_R^full):")
    for drop in ['SNO', 'ILL', 'Soudan2', 'Kamiokande', 'Frejus', 'Super-K']:
        sub = [e for e in exps_all if e['name'] != drop]
        rs = profile_likelihood_global(sub, R_STD, cov_logR=(NUC4, C_full), bounded=True)
        print(f"    Drop {drop:11s} -> tau_90 = {rs['tau_ul']:.3f}e8 s")

    print("  Continuous 16O in-medium blind-spot envelope tau_90(F_O) [cf. Barrow et al. 2511.01829]:")
    blind_res = {}
    for F_O in [1.0, 0.8, 0.6, 0.5, 0.3, 0.1, 0.0]:
        if F_O == 0.0:
            exps_F = [e for e in exps_all if e['nuc'] != '16O']
            R_F = R_STD.copy()
        else:
            exps_F = exps_all
            R_F = R_STD.copy()
            R_F['16O'] = R_STD['16O'] / F_O
        rf_fix = profile_likelihood_global(exps_F, R_F, cov_logR=None, bounded=True)
        rf_20 = profile_likelihood_global(exps_F, R_F, cov_logR=(NUC4, C_full), bounded=True)
        bf_20 = bayesian_global_mc(exps_F, R_F, (NUC4, C_full), 'lognorm', 'flat_gamma', n_mc=50000, seed=3000 + int(F_O * 10))
        blind_res[F_O] = (rf_fix['tau_ul'], rf_20['tau_ul'], bf_20['tau_ul'])
        print(f"    F_O = {F_O:3.1f}: Rolke(fix)={rf_fix['tau_ul']:.3f}, Rolke(20% R)={rf_20['tau_ul']:.3f}, Bayes-LN(20% R)={bf_20['tau_ul']:.3f}e8 s")
    assert blind_res[0.5][1] > 4.00 and blind_res[0.0][1] > 2.85

    exps_light = [e for e in exps_all if e['nuc'] in ('2H', 'free')]
    r_light_hm = profile_likelihood_global(exps_light, R_STD, cov_logR=(['2H'], np.array([[SIG_2H_HM ** 2]])), bounded=True)
    r_light_oo = profile_likelihood_global(exps_light, R_OOST, cov_logR=(['2H'], np.array([[(0.030 / 0.110) ** 2]])), bounded=True)
    print(f"  Light-only (2H + free n, NO heavy optical pot.): HM20={r_light_hm['tau_ul']:.3f}e8 s | Oosterhof={r_light_oo['tau_ul']:.3f}e8 s | ILL={tau_ill:.3f}e8 s")
    assert r_light_hm['tau_ul'] > 1.55 and r_light_oo['tau_ul'] > 2.00

    # --------------------------------------------------------------------------
    # SECTION 4: 4-LOOP alpha_s + 2-LOOP RG, JOINT UV SCALES & BchiPT AUDIT
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] 4-Loop alpha_s + 2-Loop MSbar RG, Joint UV Scales & Dinucleon Audit")
    # 4a. Evanescent-Fierz 2-loop RG identity check
    for nf in (4, 5, 6):
        _, g1 = gamma_nnbar('Q1', nf)
        _, g1t = gamma_nnbar('Q1t', nf)
        b0 = 11.0 - 2.0 * nf / 3.0
        assert abs((g1t - g1) - 14.0 * b0) < 1e-12
    r1_0 = 101.0 / 30.0 + (8.0 / 15.0) * np.log(2.0)
    r1t_0 = -109.0 / 30.0 + (8.0 / 15.0) * np.log(2.0)
    assert abs((r1_0 - r1t_0) - 7.0) < 1e-12
    print("  Exact 2-loop evanescent-Fierz identity gamma1(Q1t)-gamma1(Q1) = 14*beta_0 (Nf=4,5,6) [PASS]")

    # 4b. Rinaldi (2019) Table V reproduction (2 GeV -> 700 TeV) & top-threshold scheme invariance
    as2, _ = alpha_s_4loop(2.0, as_mz=0.1180)
    as700_pole, _ = alpha_s_4loop(700e3, as_mz=0.1180)
    as_mt_ms_5 = run_alpha_s_segment(0.1180, 91.1876, 162.5, 5)
    as_mt_ms_6 = as_mt_ms_5 * (1.0 - (11.0 / 72.0) * (as_mt_ms_5 / np.pi) ** 2)
    as700_msbar = run_alpha_s_segment(as_mt_ms_6, 162.5, 700e3, 6)
    rel_mt_scheme = abs(as700_pole - as700_msbar) / as700_msbar
    assert rel_mt_scheme < 2e-4, f"Top-threshold pole vs MSbar matching mismatch: {rel_mt_scheme}"
    M2_rin = {'Q1': -46.0, 'Q2': 95.0, 'Q3': -50.0, 'Q5': -1.06}
    M700_pub = {'Q1': -26.0, 'Q2': 144.0, 'Q3': -47.0, 'Q5': -0.23}
    print(f"  4-loop alpha_s(2 GeV, Nf=4) = {as2:.4f} (Rinaldi 2019: 0.2948); top-threshold pole/MSbar rel diff at 700 TeV = {rel_mt_scheme:.2e} [PASS]")
    for op in ('Q1', 'Q2', 'Q3', 'Q5'):
        U700 = rg_factor_MSbar(op, 700e3, 2.0, as_mz=0.1180)
        M700 = M2_rin[op] * U700
        print(f"    {op}: U(700 TeV, 2 GeV) = {U700:.4f} => M(700 TeV) = {M700:+.2f}e-5 GeV^6 (Rinaldi Table V: {M700_pub[op]:+.2f})")
        assert abs(M700 - M700_pub[op]) / abs(M700_pub[op]) < 0.03

    # 4c. Self-consistent central-M_I and SIMULTANEOUSLY JOINT-PROFILED / BAYESIAN UV scale bounds
    M_LAT = {
        'Q1': (46.0e-5, 13.0e-5, 0, 'Q1 (dim-9)'),
        'Q2': (95.0e-5, 17.0e-5, 0, 'Q2 (dim-9)'),
        'Q3': (50.0e-5, 12.0e-5, 0, 'Q3 (dim-9)'),
        'Q5': (1.06e-5, 0.48e-5, 1, 'Q5^P (dim-11, eta=v^2/L^2)'),
    }
    g_prof_grid = np.concatenate([np.linspace(0.0, 0.25, 251), np.linspace(0.255, 1.2, 190)])
    prof_all_fn = r_ful_b0['prof_nll']
    prof_sk_fn = r_sk_ful['prof_nll']
    nll_curve_all = np.array([prof_all_fn(g) for g in g_prof_grid])
    nll_curve_all -= np.min(nll_curve_all)
    nll_curve_sk = np.array([prof_sk_fn(g) for g in g_prof_grid])
    nll_curve_sk -= np.min(nll_curve_sk)

    def solve_L_fixed_M(op, dm_max, M2_val, p_eta):
        def f(L):
            U = rg_factor_MSbar(op, L, 2.0, as_mz=0.1180)
            return M2_val * U * (V_EW ** (2 * p_eta)) / (L ** (5 + 2 * p_eta)) - dm_max
        return brentq(f, 10.0, 1e8)

    def solve_L_joint_prof(op, p_eta, M0, sigM, nll_curve, dist_M='gauss'):
        d_crit = chi2.ppf(0.90, 1)
        relM = sigM / M0
        def prof2(L):
            U = rg_factor_MSbar(op, L, 2.0, as_mz=0.1180)
            pref = U * (V_EW ** (2 * p_eta)) / (L ** (5 + 2 * p_eta)) * 1e8 / HBAR_GEV_S
            z_lo = -5.0 if dist_M == 'lognorm' else max(-5.0, -0.98 / relM)
            def obj(z):
                Mv = M0 * np.exp(relM * z) if dist_M == 'lognorm' else M0 * (1.0 + relM * z)
                gv = (pref * Mv) ** 2
                if gv > g_prof_grid[-1]:
                    return 1e10
                return float(np.interp(gv, g_prof_grid, nll_curve)) + 0.5 * z ** 2
            res = minimize_scalar(obj, bounds=(z_lo, 4.0), method='bounded', options={'xatol': 1e-6})
            return 2.0 * res.fun
        L_lo = 100e3 if p_eta == 0 else 10e3
        L_hi = 1500e3 if p_eta == 0 else 80e3
        return brentq(lambda L: prof2(L) - d_crit, L_lo, L_hi, xtol=1.0)

    def solve_L_joint_bayes(op, p_eta, M0, sigM, marg_g_grid, marg_L):
        relM = sigM / M0
        rng = np.random.default_rng(777)
        zM = rng.standard_normal(5000)
        zM = np.concatenate([zM, -zM])
        rM2 = np.exp(2.0 * relM * zM)
        L_ref = 700e3 if p_eta == 0 else 38e3
        # Fine non-uniform dimensionless grids u = g_nom (flat Gamma) and v = sqrt(g_nom) (flat delta_m)
        u_grid = np.unique(np.concatenate([
            np.linspace(0.0, 0.15, 500),
            np.linspace(0.15, 1.50, 300),
            np.geomspace(1.50, 40.0, 150),
        ]))
        v_grid = np.unique(np.concatenate([
            np.linspace(0.0, 0.40, 500),
            np.linspace(0.40, 2.00, 300),
            np.geomspace(2.00, 8.00, 150),
        ]))
        for _ in range(3):
            U = rg_factor_MSbar(op, L_ref, 2.0, as_mz=0.1180)
            scale_nom = U * (V_EW ** (2 * p_eta)) * M0 * 1e8 / HBAR_GEV_S
            L_mat = np.interp(u_grid[:, None] * rM2[None, :], marg_g_grid, marg_L, right=0.0)
            post_u = np.mean(L_mat, axis=1)
            cdf_u = np.cumsum(0.5 * (post_u[:-1] + post_u[1:]) * np.diff(u_grid))
            cdf_u = np.concatenate([[0.0], cdf_u / cdf_u[-1]])
            u90 = float(np.interp(0.90, cdf_u, u_grid))
            L_ref = (scale_nom / np.sqrt(u90)) ** (1.0 / (5 + 2 * p_eta))
        L_mat_v = np.interp((v_grid[:, None] ** 2) * rM2[None, :], marg_g_grid, marg_L, right=0.0)
        post_v = np.mean(L_mat_v, axis=1)
        cdf_v = np.cumsum(0.5 * (post_v[:-1] + post_v[1:]) * np.diff(v_grid))
        cdf_v = np.concatenate([[0.0], cdf_v / cdf_v[-1]])
        v90 = float(np.interp(0.90, cdf_v, v_grid))
        L_dm = (scale_nom / v90) ** (1.0 / (5 + 2 * p_eta))
        return L_ref, L_dm

    print("  Self-consistent 90% CL UV scale lower bounds Lambda_I (TeV) at mu = Lambda_I:")
    dm_glob = HBAR_GEV_S / (r_ful_b0['tau_ul'] * 1e8)
    dm_glob_fix = HBAR_GEV_S / (r_fix_b0['tau_ul'] * 1e8)
    dm_sk = HBAR_GEV_S / (r_sk_fix['tau_ul'] * 1e8)
    joint_L = {}
    for op, (M0, dM, p_eta, label) in M_LAT.items():
        L_sk_c = solve_L_fixed_M(op, dm_sk, M0, p_eta)
        L_gl_fix = solve_L_fixed_M(op, dm_glob_fix, M0, p_eta)
        L_gl_c = solve_L_fixed_M(op, dm_glob, M0, p_eta)
        L_gl_lo = solve_L_fixed_M(op, dm_glob, M0 - dM, p_eta)
        L_gl_hi = solve_L_fixed_M(op, dm_glob, M0 + dM, p_eta)
        L_jp_g = solve_L_joint_prof(op, p_eta, M0, dM, nll_curve_all, 'gauss')
        L_jp_ln = solve_L_joint_prof(op, p_eta, M0, dM, nll_curve_all, 'lognorm')
        L_jp_sk = solve_L_joint_prof(op, p_eta, M0, dM, nll_curve_sk, 'gauss')
        L_jb_g, L_jb_dm = solve_L_joint_bayes(op, p_eta, M0, dM, b_all_ful_g['g_grid'], b_all_ful_g['marg'])
        joint_L[op] = (L_jp_g, L_jp_sk, L_gl_c)
        print(f"    {label:27s}: central={L_gl_c/1e3:6.1f} [{L_gl_lo/1e3:5.1f},{L_gl_hi/1e3:6.1f}] (fixR:{L_gl_fix/1e3:6.1f}, SK:{L_sk_c/1e3:6.1f}) | "
              f"JOINT Prof(G/LN)={L_jp_g/1e3:6.1f}/{L_jp_ln/1e3:6.1f} (SK-joint:{L_jp_sk/1e3:5.1f}) | "
              f"JOINT Bayes(G/dm)={L_jb_g/1e3:6.1f}/{L_jb_dm/1e3:6.1f}")

    # Verify Q2 crosses the 1 PeV threshold even under simultaneous joint profiling (while SK alone stays below 1 PeV!)
    assert joint_L['Q2'][0] > 1000e3 and joint_L['Q2'][1] < 1000e3, "Q2 must cross 1 PeV under joint global fit!"

    # AFW1 benchmark: H_eff = (1/(16 M^5)) [Q4 + (3/5) Q1_tilde], using exact 1-loop RI-matched Q1_tilde RG!
    a2 = as2 / (4.0 * np.pi)
    ri_match_q1t_to_q1 = (1.0 - a2 * r1t_0) / (1.0 - a2 * r1_0)
    def solve_M_afw1(dm_max, M1_2):
        def f(M):
            U1t = rg_factor_MSbar('Q1t', M, 2.0, as_mz=0.1180)
            M1t_M = M1_2 * ri_match_q1t_to_q1 * U1t
            return (3.0 / 80.0) * M1t_M / (M ** 5) - dm_max
        return brentq(f, 10.0, 1e7)

    M_afw_glob = solve_M_afw1(dm_glob, 46.0e-5)
    M_afw_sk = solve_M_afw1(dm_sk, 46.0e-5)
    # Also jointly profiled AFW1
    def solve_M_afw1_joint(nll_curve):
        d_crit = chi2.ppf(0.90, 1)
        M0, relM = 46.0e-5, 13.0 / 46.0
        def prof2(M):
            U1t = rg_factor_MSbar('Q1t', M, 2.0, as_mz=0.1180)
            pref = (3.0 / 80.0) * ri_match_q1t_to_q1 * U1t / (M ** 5) * 1e8 / HBAR_GEV_S
            def obj(z):
                Mv = M0 * (1.0 + relM * z)
                gv = (pref * Mv) ** 2
                return (float(np.interp(gv, g_prof_grid, nll_curve)) if gv <= g_prof_grid[-1] else 1e10) + 0.5 * z ** 2
            res = minimize_scalar(obj, bounds=(max(-5.0, -0.98 / relM), 4.0), method='bounded', options={'xatol': 1e-6})
            return 2.0 * res.fun
        return brentq(lambda M: prof2(M) - d_crit, 50e3, 800e3, xtol=1.0)

    M_afw_j_glob = solve_M_afw1_joint(nll_curve_all)
    M_afw_j_sk = solve_M_afw1_joint(nll_curve_sk)
    print(f"    AFW1 scalar diquark model  : central={M_afw_glob/1e3:6.1f} TeV (SK:{M_afw_sk/1e3:5.1f}) | "
          f"JOINT Prof(G)={M_afw_j_glob/1e3:6.1f} TeV (SK-joint:{M_afw_j_sk/1e3:5.1f} TeV)")

    # 4d. BchiPT (2604.25989 Table 5 & 6) dinucleon cross-channel predictions & PDG 2026 audit
    print("\n  BchiPT (arXiv:2604.25989) Dinucleon Cross-Channel Bounds & PDG 2026 Audit:")
    C_nn_glob = 0.5 * dm_glob
    C_nn_sk = 0.5 * dm_sk
    print(f"    |C_nn| = |delta_m|/2 < {C_nn_glob:.3e} GeV (global 5.24e8 s) vs < {C_nn_sk:.3e} GeV (SK 4.69e8 s)")
    sk_direct = {'pp->pi+pi+': (7.22e31, 2.88), 'pn->pi+pi0': (1.70e32, 0.10), 'nn->pi0pi0': (4.04e32, 0.04)}
    for ch, (tau_dir, g1_GeVinv) in sk_direct.items():
        tau_imp = HBAR_GEV_YR / ((C_nn_glob ** 2) * g1_GeVinv)
        print(f"    Implied (Delta=0) {ch:11s}: tau > {tau_imp:.2e} yr  ({tau_imp/tau_dir:6.0f}x above direct SK {tau_dir:.2e} yr)")
        assert tau_imp > 200.0 * tau_dir

    # Direct PDG 2026 audit of nn -> pi+ pi- (Frejus 1991: 7.0e29 yr per 56Fe vs Heeck-Takhistov WC recast 7.2e31* yr per 16O imported in 2604.25989)
    tau_frej_pipi = 7.0e29  # yr per 56Fe (PDG 2026 rpp2026-list-p.pdf p. 30; Berger 1991 PLB 269, 227)
    G_frej_pipi = HBAR_GEV_YR / tau_frej_pipi
    bnd_2604 = 9.09e-64            # GeV^2 (printed in 2604.25989 Table 6 from rounded Gamma_A = 3.0e-64 GeV / 0.33)
    bnd_pdg_fixedk = G_frej_pipi / 0.33  # GeV^2 at 2604.25989's fixed kappa_A^N = 9
    relax_fixedk = bnd_pdg_fixedk / bnd_2604
    # Accounting for 56Fe (N=30 neutrons) vs 16O (N=8 neutrons) pair-counting scaling kappa_Fe/kappa_O ~ 30/8 = 3.75:
    scale_fe_o = 30.0 / 8.0
    bnd_pdg_scaled = bnd_pdg_fixedk / scale_fe_o
    relax_scaled = bnd_pdg_scaled / bnd_2604
    print(f"    PDG 2026 audit nn->pi+pi-  : direct Frejus tau > {tau_frej_pipi:.1e} yr (per 56Fe) => Gamma_A < {G_frej_pipi:.2e} GeV")
    print(f"      Direct bound (Delta_nn^(pi+pi-))^2 + 0.21(C_pn^(pi0))^2 <= {bnd_pdg_fixedk:.2e} GeV^2 at fixed kappa=9 ({relax_fixedk:.1f}x vs 9.09e-64 in 2604.25989 Tab. 6)")
    print(f"      With N_Fe/N_O = 30/8 = 3.75 pair-count scaling for 56Fe : <= {bnd_pdg_scaled:.2e} GeV^2 ({relax_scaled:.1f}x looser than 2604.25989 Tab. 6)")
    assert relax_fixedk > 95.0 and relax_fixedk < 105.0 and relax_scaled > 25.0 and relax_scaled < 28.0

    # Exact mathematical normalizability check for log-normal vs truncated-Gaussian at n=0:
    sig_e = 0.33
    print(f"    Log-normal n=0 E[1/eps]/eps0^-1 = exp(sig^2/2) = {np.exp(0.5 * sig_e**2):.5f} < inf (strictly normalizable on Gamma in [0,inf))")

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY. Total runtime: {elapsed:.2f} s")
    print("=" * 84)


if __name__ == "__main__":
    main()
