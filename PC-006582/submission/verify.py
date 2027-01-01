#!/usr/bin/env python3
"""
Verification script for PC-006582:
  Empirical consistency of the three-generation CKM description of quark flavour
  (Late-2026 global CKM metrology, pull decomposition, CKM non-unitarity / VLQ
   singlet bounds, and Delta F=2 / rare-FCNC New Physics limits).

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
All numerical inputs are verified directly from opened 2024-2026 primary sources
(PDG 2026 Review chapters, FLAG 2024 arXiv:2411.04268, HFLAV 2024 arXiv:2411.18639,
CKMfitter Summer 2025, and 2025-2026 experimental/theory arXiv papers cited inline).
"""
import os
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_var] = "1"

import math
import time
import numpy as np
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import chi2 as chi2_dist, norm

T_START = time.time()

# =============================================================================
# SECTION 0: VERIFIED SM PHYSICAL CONSTANTS (PDG 2026 Ch. 1, 10, 72, 74)
# =============================================================================
HBAR_GEV_PS = 6.582119569e-13   # GeV * ps (PDG 2026 Ch. 1)
GF = 1.1663785e-5               # GeV^-2 (PDG 2026 Ch. 10 Eq. 10.24)
MW = 80.3625                    # GeV (PDG 2026 Ch. 10 Eq. 10.33, +/- 0.0077)
MZ = 91.1879                    # GeV (PDG 2026 Ch. 10 Eq. 10.29, +/- 0.0020)
ALPHA_MZ = 1.0 / 127.951        # running alpha(M_Z) (PDG 2026 Ch. 10)
SW2_MSBAR = 0.23122             # MS-bar sin^2 theta_W(M_Z) (PDG 2026 Ch. 10 Table 10.2)
SW2_EFF = 0.23152               # effective sin^2 theta_W (PDG 2026 Ch. 10 Table 10.5)
ALPHA_S = 0.1180                # alpha_s(M_Z) (PDG 2026 Ch. 10, +/- 0.0009)
MT_POLE = 172.60                # GeV direct top mass (PDG 2026 Ch. 10 Eq. 10.37)
M_K0 = 0.497611                 # GeV (PDG 2026 Meson Summary)
DM_K = 3.484e-15                # GeV (PDG 2026 Meson Summary)
M_BD = 5.27972                  # GeV (PDG 2026 Ch. 72 p. 3)
M_BP = 5.27941                  # GeV (PDG 2026 Ch. 72 p. 3)
M_BS = 5.36693                  # GeV (PDG 2026 Meson Summary)
M_D0 = 1.86484                  # GeV (PDG 2026 Meson Summary)
M_TAU = 1.77686                 # GeV (PDG 2026)
TAU_BP = 1.637                  # ps (PDG 2026 Ch. 72 Table 72.1)
TAU_BD = 1.5113                 # ps (PDG 2026 Ch. 72 Table 72.1)
TAU_BSH = 1.611                 # ps (PDG 2026 Ch. 72 Table 72.1)
TAU_D0 = 0.4103                 # ps (HFLAV 2024 arXiv:2411.18639)

# Exact FLAG 2024 (arXiv:2411.04268, Nf=2+1+1) implied correlation between
# f_Bs*sqrt(B_Bs) = 256.1(5.7) MeV and f_Bd*sqrt(B_Bd) = 210.6(5.5) MeV
# reproducing xi = 1.216(16) exactly:
_REL_BS = 5.7 / 256.1
_REL_BD = 5.5 / 210.6
_REL_XI = 0.016 / 1.216
RHO_BD_BS_FLAG = (_REL_BS**2 + _REL_BD**2 - _REL_XI**2) / (2.0 * _REL_BS * _REL_BD)


# =============================================================================
# SECTION 1: EXACT 3x3 CKM PARAMETERIZATION & SM OBSERVABLE FORMULAS
# =============================================================================
def ckm_matrix(lam, A, rhobar, etabar):
    """Exact unitary 3x3 CKM matrix from exact Wolfenstein parameters (PDG 2026 Eqs. 12.4-12.6)."""
    s12 = lam
    c12 = math.sqrt(max(1e-15, 1.0 - s12**2))
    s23 = A * lam**2
    c23 = math.sqrt(max(1e-15, 1.0 - s23**2))
    z = complex(rhobar, -etabar)
    s13_emid = (A * lam**3 * z * c23) / (c12 * (1.0 - A**2 * lam**4 * z))
    s13 = abs(s13_emid)
    c13 = math.sqrt(max(1e-15, 1.0 - s13**2))
    emid = s13_emid / s13 if s13 > 0.0 else 1.0 + 0.0j
    eid = emid.conjugate()
    return np.array([
        [c12 * c13,                            s12 * c13,                            s13 * emid],
        [-s12 * c23 - c12 * s23 * s13 * eid,   c12 * c23 - s12 * s23 * s13 * eid,    s23 * c13],
        [s12 * s23 - c12 * c23 * s13 * eid,   -c12 * s23 - s12 * c23 * s13 * eid,    c23 * c13],
    ], dtype=np.complex128)


def ckm_angles_deg(V):
    """Return (alpha_deg, beta_deg, gamma_deg, beta_s_rad) from exact CKM matrix."""
    beta = math.degrees(np.angle(-(V[1, 0] * np.conj(V[1, 2])) / (V[2, 0] * np.conj(V[2, 2]))))
    gamma = math.degrees(np.angle(-(V[0, 0] * np.conj(V[0, 2])) / (V[1, 0] * np.conj(V[1, 2]))))
    alpha = 180.0 - beta - gamma
    beta_s = float(np.angle(-(V[2, 1] * np.conj(V[2, 2])) / (V[1, 1] * np.conj(V[1, 2]))))
    return alpha, beta, gamma, beta_s


def S0(x):
    """Inami-Lim box function S_0(x)."""
    return (4.0 * x - 11.0 * x**2 + x**3) / (4.0 * (1.0 - x)**2) - 1.5 * x**3 * math.log(x) / (1.0 - x)**3


def S0_xy(x, y):
    """General Inami-Lim box function S_0(x, y) for two heavy up-type quarks."""
    if abs(x - y) < 1e-8:
        return S0(0.5 * (x + y))
    term_y = (0.25 + 1.5 / (1.0 - y) - 0.75 / (1.0 - y)**2) * math.log(y)
    term_x = (0.25 + 1.5 / (1.0 - x) - 0.75 / (1.0 - x)**2) * math.log(x)
    return x * y * ((term_y - term_x) / (y - x) - 0.75 / ((1.0 - x) * (1.0 - y)))


def S0_ct(xc, xt):
    """Leading-xc charm-top Inami-Lim box function S_0(x_c, x_t) (Brod et al. arXiv:1911.06822)."""
    return xc * (math.log(xt / xc) - 0.75 * xt / (1.0 - xt) - 0.75 * xt**2 * math.log(xt) / (1.0 - xt)**2)


def predict_dmq(V, q, fB_sqrtB_GeV, mt_msbar, etaB=0.5510):
    """SM neutral B_q mixing mass difference Delta m_q [ps^-1] (PDG 2026 Ch. 74 Eq. 74.6)."""
    xt = (mt_msbar / MW)**2
    mB = M_BD if q == 'd' else M_BS
    Vq = V[2, 0] if q == 'd' else V[2, 1]
    Vtb = V[2, 2]
    dm_GeV = (GF**2 * MW**2) / (6.0 * math.pi**2) * etaB * S0(xt) * mB * fB_sqrtB_GeV**2 * abs(np.conj(Vq) * Vtb)**2
    return dm_GeV / HBAR_GEV_PS


def predict_epsK(V, BK_hat, FK_GeV, kappa_eps, mt_msbar, mc_msbar, eta_tt, eta_ut, delta_mfv=0.0):
    """Brod-Gorbahn-Stamou u-t unitarity SM formula for |epsilon_K| (arXiv:1911.06822, 2207.07669)."""
    xt = (mt_msbar / MW)**2
    xc = (mc_msbar / MW)**2
    Stt = S0(xt) * (1.0 + delta_mfv) + S0(xc) - 2.0 * S0_ct(xc, xt)
    Sut = S0(xc) - S0_ct(xc, xt)
    lam_u = V[0, 0] * np.conj(V[0, 1])
    lam_t = V[2, 0] * np.conj(V[2, 1])
    Ceps = (GF**2 * FK_GeV**2 * M_K0 * MW**2) / (6.0 * math.sqrt(2.0) * math.pi**2 * DM_K)
    return kappa_eps * Ceps * BK_hat * (-lam_t.real * lam_t.imag * eta_tt * Stt - (lam_u * lam_t).imag * eta_ut * Sut)


def predict_B_taunu(V, fBp_GeV):
    """SM B+ -> tau+ nu_tau branching fraction (PDG 2026 Ch. 71 Eq. 71.1)."""
    pref = (GF**2 * M_BP * M_TAU**2) / (8.0 * math.pi * HBAR_GEV_PS) * (1.0 - (M_TAU / M_BP)**2)**2
    return pref * fBp_GeV**2 * abs(V[0, 2])**2 * TAU_BP


def predict_Bs_mumu(V, fBs_MeV, Mt_pole=MT_POLE, alpha_s=ALPHA_S, tau_H_s=TAU_BSH, eta_BBS=0.995):
    """Time-integrated SM B(B_s -> mu+ mu-) (Czaja & Misiak 2024 arXiv:2407.03810 Eqs. 23-25)."""
    Rs = (fBs_MeV / 227.7)**2 * (abs(np.conj(V[2, 2]) * V[2, 1]) / (0.0424 * 0.980))**2 * (tau_H_s / 1.615)
    return 3.65e-9 * (Mt_pole / 173.1)**3.06 * (alpha_s / 0.1184)**(-0.18) * Rs * eta_BBS


def predict_K_pinunu(V, Xt=1.481, Pc0=0.404, kappa_p0=5.173e-11, delta_EM=-0.003):
    """SM B(K+ -> pi+ nu nubar) (Buras et al. arXiv:1503.02693 Sec. 2; Dery arXiv:2607.13136)."""
    lam = abs(V[0, 1])
    lam_t = np.conj(V[2, 1]) * V[2, 0]
    lam_c = np.conj(V[1, 1]) * V[1, 0]
    kappa_p = kappa_p0 * (lam / 0.225)**8
    Pc = Pc0 * (lam / 0.225)**(-4)
    term_im = (lam_t.imag / lam**5) * Xt
    term_re = (lam_c.real / lam) * Pc + (lam_t.real / lam**5) * Xt
    return kappa_p * (1.0 + delta_EM) * (term_im**2 + term_re**2)


def predict_B_Knunu(V):
    """SM B(B+ -> K+ nu nubar) = SD + LD_tau (HPQCD 2022 arXiv:2207.13371)."""
    sd = 4.97e-6 * (abs(V[2, 2] * np.conj(V[2, 1])) / 0.04185)**2
    ld = 0.609e-6 * (abs(V[0, 2]) / 0.00370)**2
    return sd + ld


def asym_res(pred, obs, err_p, err_m):
    e = err_p if pred >= obs else err_m
    return (pred - obs) / e


def rfit_chi2(pred, obs, err_stat, err_th):
    """CKMfitter Rfit likelihood contribution: flat inside +/- err_th, Gaussian on err_stat outside."""
    diff = abs(pred - obs)
    if diff <= err_th:
        return 0.0
    if err_stat <= 0.0:
        return 1e8 * (diff - err_th)**2
    return ((diff - err_th) / err_stat)**2


def num_hess_cov(fn, x_best):
    """Profiled covariance matrix 2 * H^{-1} via central finite differences."""
    n = len(x_best)
    eps = np.maximum(np.abs(x_best) * 1e-4, 1e-6)
    H = np.zeros((n, n))
    f0 = fn(x_best)
    for i in range(n):
        ei = np.zeros(n)
        ei[i] = eps[i]
        H[i, i] = (fn(x_best + ei) - 2.0 * f0 + fn(x_best - ei)) / (eps[i]**2)
        for j in range(i + 1, n):
            ej = np.zeros(n)
            ej[j] = eps[j]
            H[i, j] = H[j, i] = (
                fn(x_best + ei + ej) - fn(x_best + ei - ej)
                - fn(x_best - ei + ej) + fn(x_best - ei - ej)
            ) / (4.0 * eps[i] * eps[j])
    return 2.0 * np.linalg.inv(H)


def solve_fit(chi2_fn, x0, method='BFGS'):
    if method == 'BFGS':
        res = minimize(chi2_fn, x0, method='BFGS', options={'gtol': 1e-6, 'maxiter': 800})
        if not res.success or res.fun > 1e6:
            res = minimize(chi2_fn, res.x, method='Nelder-Mead', options={'maxiter': 15000, 'xatol': 1e-7, 'fatol': 1e-7})
            res = minimize(chi2_fn, res.x, method='BFGS', options={'gtol': 1e-6, 'maxiter': 800})
    else:
        res = minimize(chi2_fn, x0, method='Powell', options={'xtol': 1e-6, 'ftol': 1e-6, 'maxiter': 8000})
        res = minimize(chi2_fn, res.x, method='Nelder-Mead', options={'xatol': 1e-6, 'fatol': 1e-6, 'maxiter': 20000})
    return res


# =============================================================================
# SECTION 2: SUITE 1 — EXACT ALGEBRA, FORMULA BENCHMARKS & BELLE II ALPHA UPDATE
# =============================================================================
def run_suite_1_benchmarks():
    print("=" * 78)
    print("SUITE 1: EXACT UNITARITY, FORMULA BENCHMARKS & BELLE II 2026 ALPHA UPDATE")
    print("=" * 78)
    # 1a. Exact unitarity & Wolfenstein apex at CKMfitter Summer 2025 central point
    V_ckm = ckm_matrix(0.22504, 0.8215, 0.1562, 0.3564)
    unit_err = float(np.max(np.abs(V_ckm.conj().T @ V_ckm - np.eye(3))))
    apex = -(V_ckm[0, 0] * np.conj(V_ckm[0, 2])) / (V_ckm[1, 0] * np.conj(V_ckm[1, 2]))
    apex_err = abs(apex - complex(0.1562, 0.3564))
    assert unit_err < 1e-15, f"Unitarity violation: {unit_err}"
    assert apex_err < 1e-15, f"Wolfenstein apex error: {apex_err}"

    # Verify S0_xy continuous limit at x_U -> x_t
    xt_test = (MT_POLE / MW)**2
    s0_lim_err = abs(S0_xy(xt_test, xt_test + 1e-5) - S0(xt_test))
    assert s0_lim_err < 1e-5, f"S0_xy limit error: {s0_lim_err}"

    # 1b. Published observable formula benchmarks
    # Czaja & Misiak 2024 (arXiv:2407.03810): fBs=230.3, |Vcb|=0.04197, tau_Hs=1.622, Mt=172.57 -> 3.64e-9
    V_cm = ckm_matrix(0.22504, 0.04197 / 0.22504**2, 0.1562, 0.3564)
    br_bsmu_cm = predict_Bs_mumu(V_cm, fBs_MeV=230.3, Mt_pole=172.57, alpha_s=0.1180, tau_H_s=1.622, eta_BBS=0.995)
    assert abs(br_bsmu_cm - 3.64e-9) / 3.64e-9 < 0.005, f"Bs->mumu bench mismatch: {br_bsmu_cm}"

    # Brod et al. 2022 (arXiv:2207.07669) / CKMfitter S25 central algebraic & mixing benchmarks
    J_ckm = float((V_ckm[0, 1] * V_ckm[1, 2] * np.conj(V_ckm[0, 2]) * np.conj(V_ckm[1, 1])).imag)
    a_c, b_c, g_c, bs_c = ckm_angles_deg(V_ckm)
    assert abs(J_ckm - 3.124e-5) / 3.124e-5 < 0.003
    assert abs(math.sin(2.0 * math.radians(b_c)) - 0.7167) < 0.001
    assert abs(bs_c - 0.01886) < 1e-4

    fBs_sqrtB_ckm = 0.22875 * math.sqrt(1.313)
    fBd_sqrtB_ckm = (0.22875 / 1.2118) * math.sqrt(1.313 / 1.007)
    dmd_ckm_3L = predict_dmq(V_ckm, 'd', fBd_sqrtB_ckm, mt_msbar=162.80, etaB=0.5510)
    dms_ckm_3L = predict_dmq(V_ckm, 's', fBs_sqrtB_ckm, mt_msbar=162.80, etaB=0.5510)
    eps_ckm_1L = predict_epsK(V_ckm, BK_hat=0.7692, FK_GeV=0.15547, kappa_eps=0.949,
                              mt_msbar=165.26, mc_msbar=1.2977, eta_tt=0.54, eta_ut=0.404)
    eps_ckm_3L = predict_epsK(V_ckm, BK_hat=0.7692, FK_GeV=0.15547, kappa_eps=0.949,
                              mt_msbar=162.80, mc_msbar=1.2730, eta_tt=0.5445, eta_ut=0.4040)
    br_btau_ckm = predict_B_taunu(V_ckm, fBp_GeV=0.1895)
    assert abs(dmd_ckm_3L - 0.5068) / 0.5068 < 0.025
    assert abs(dms_ckm_3L - 17.766) / 17.766 < 0.015
    assert abs(eps_ckm_1L - 2.228e-3) / 2.228e-3 < 0.015
    assert abs(eps_ckm_3L - 2.170e-3) / 2.170e-3 < 0.005
    assert abs(RHO_BD_BS_FLAG - 0.8639) < 0.0005

    print(f"  Unitarity max err = {unit_err:.2e}, Apex err = {apex_err:.2e}, S0_xy limit err = {s0_lim_err:.2e}")
    print(f"  CKMfitter S25 algebraic bench: J={J_ckm*1e5:.3f}e-5 (3.124e-5), sin2b={math.sin(2*math.radians(b_c)):.4f} (0.7167), beta_s={bs_c:.5f} (0.01886)")
    print(f"  FLAG 2024 implied corr rho(fBs*sqrt(BBs), fBd*sqrt(BBd)) = {RHO_BD_BS_FLAG:.4f}")
    print(f"  Czaja-Misiak B(Bs->mumu) bench = {br_bsmu_cm*1e9:.3f}e-9 (published: 3.64e-9)")
    print(f"  Mixing bench (CKMfitter lat, 3L mt=162.8): dmd={dmd_ckm_3L:.4f} (exp 0.5068), dms={dms_ckm_3L:.3f} (exp 17.766), |eps_K|={eps_ckm_3L*1e3:.3f}e-3 (Brod 2.170e-3), B(B+->taunu)={br_btau_ckm*1e4:.3f}e-4")

    # 1c. Exact Belle II June 2026 (arXiv:2606.20797) 6-parameter B->pi pi isospin likelihood
    tau_ratio = TAU_BP / TAU_BD
    B_p0_obs, B_p0_err = 5.268, math.hypot(0.258, 0.111)
    B_pm_obs, B_pm_err = 5.467, math.hypot(0.150, 0.067)
    B_00_obs, B_00_err = 1.482, math.hypot(0.145, 0.024)
    C_pm_obs, C_pm_err = -0.311, 0.030
    S_pm_obs, S_pm_err = -0.666, 0.029
    C00_old, C00_old_err = -0.33, 0.22
    C00_b2, C00_b2_err = 0.05, math.hypot(0.28, 0.07)
    S00_b2 = 0.61
    S00_b2_ep = math.hypot(0.75, 0.11)
    S00_b2_em = math.hypot(0.79, 0.11)
    rho_b2 = 0.066

    def chi2_pipi(params, phi2_rad, include_b2):
        phi2bar, a, abar, Delta, mu = params
        Ap0 = mu * np.exp(1j * (Delta - phi2_rad))
        Abp0 = mu * np.exp(1j * (Delta + phi2_rad))
        Apm = mu * a
        Abpm = mu * abar * np.exp(2j * phi2bar)
        A00 = Ap0 - Apm / math.sqrt(2.0)
        Ab00 = Abp0 - Abpm / math.sqrt(2.0)
        Bp0_p = tau_ratio * 0.5 * (abs(Ap0)**2 + abs(Abp0)**2)
        Bpm_p = 0.5 * (abs(Apm)**2 + abs(Abpm)**2)
        B00_p = 0.5 * (abs(A00)**2 + abs(Ab00)**2)
        Cpm_p = (abs(Apm)**2 - abs(Abpm)**2) / (abs(Apm)**2 + abs(Abpm)**2)
        Spm_p = 2.0 * (Abpm * np.conj(Apm)).imag / (abs(Apm)**2 + abs(Abpm)**2)
        C00_p = (abs(A00)**2 - abs(Ab00)**2) / (abs(A00)**2 + abs(Ab00)**2)
        S00_p = 2.0 * (Ab00 * np.conj(A00)).imag / (abs(A00)**2 + abs(Ab00)**2)
        c2 = ((B_p0_obs - Bp0_p) / B_p0_err)**2 + ((B_pm_obs - Bpm_p) / B_pm_err)**2 + ((B_00_obs - B00_p) / B_00_err)**2
        c2 += ((C_pm_obs - Cpm_p) / C_pm_err)**2 + ((S_pm_obs - Spm_p) / S_pm_err)**2
        if include_b2:
            c2 += ((C00_old - C00_p) / C00_old_err)**2
            s_err = S00_b2_ep if S00_p > S00_b2 else S00_b2_em
            dc = (C00_b2 - C00_p) / C00_b2_err
            ds = (S00_b2 - S00_p) / s_err
            c2 += (dc**2 + ds**2 - 2.0 * rho_b2 * dc * ds) / (1.0 - rho_b2**2)
        else:
            c2 += ((-0.23 - C00_p) / 0.18)**2
        return c2

    def prof_pipi(phi2_deg, include_b2):
        phi2_rad = math.radians(phi2_deg)
        best = 1e9
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                for p2b0 in (phi2_rad - 0.35, phi2_rad + 0.35):
                    x0 = [p2b0, 0.88, 1.21, s1 * 0.8 + (0.0 if s2 > 0 else math.pi), 2.21]
                    res = minimize(chi2_pipi, x0, args=(phi2_rad, include_b2), method='BFGS', options={'gtol': 1e-6})
                    if res.fun < best:
                        best = res.fun
        return best

    # Physical branch below the mirror solution at [99.9, 108.0] deg
    grid = np.linspace(72.0, 96.0, 97)  # 0.25 deg grid
    c2_new = np.array([prof_pipi(g, True) for g in grid])
    c2_old = np.array([prof_pipi(g, False) for g in grid])
    d_new = c2_new - c2_new.min()
    d_old = c2_old - c2_old.min()
    i_new = grid[d_new <= 1.0]
    i_old = grid[d_old <= 1.0]

    def combine_base(cen, sp, sm):
        c2_base = np.where(grid >= cen, ((grid - cen) / sp)**2, ((grid - cen) / sm)**2)
        c2_tot = c2_base + (d_new - d_old)
        c2_tot -= c2_tot.min()
        c = float(grid[np.argmin(c2_tot)])
        in1 = grid[c2_tot <= 1.0]
        return c, float(in1[-1] - c), float(c - in1[0])

    pdg_upd = combine_base(84.1, 3.7, 3.0)
    ckm_upd = combine_base(86.0, 3.9, 3.2)
    assert abs(i_new[0] - 78.6) <= 0.3 and abs(i_new[-1] - 86.2) <= 0.3
    print(f"  Belle II 2026 B->pipi 1sig: [{i_old[0]:.2f}, {i_old[-1]:.2f}] -> [{i_new[0]:.2f}, {i_new[-1]:.2f}] deg (paper: [78.6, 86.2])")
    print(f"  Non-double-counted alpha (PDG base): {pdg_upd[0]:.2f} +{pdg_upd[1]:.2f}/-{pdg_upd[2]:.2f} deg")
    print(f"  Non-double-counted alpha (CKM base): {ckm_upd[0]:.2f} +{ckm_upd[1]:.2f}/-{ckm_upd[2]:.2f} deg")
    return {'pipi_old': (i_old[0], i_old[-1]), 'pipi_new': (i_new[0], i_new[-1]), 'pdg_upd': pdg_upd, 'ckm_upd': ckm_upd}


# =============================================================================
# SECTION 3: UNIFIED LATE-2026 GLOBAL CKM FIT ENGINE
# =============================================================================
def get_nuisance_spec(lattice_set='FLAG24', ld_qed_charm=True, charm_ff_set=None):
    """Return 20 correlated/uncorrelated hadronic & SM theory nuisance specs.

    Our baseline adopts the FLAG 2024 Nf=2+1+1 averages f_+^{DK}(0)=0.7430(27)
    and f_+^{Dpi}(0)=0.6296(50) (arXiv:2411.04268, Table 29 / Summary Table 1)
    as our own lattice choice. Setting charm_ff_set='FNALMILC22' switches to
    Fermilab Lattice / MILC 2022 f_+^{DK}(0)=0.7452(31) and f_+^{Dpi}(0)=0.6300(51)
    (arXiv:2212.12648), which are the lattice values used by BESIII (2601.21196, 2607.23945).
    """
    if lattice_set == 'FLAG24':
        # FLAG 2024 (arXiv:2411.04268, Nf=2+1+1) + Gorbahn-Jager-Kvedaraite 2025 (arXiv:2411.19861)
        fBs_sB, efBs_sB, sfBs_sB, tfBs_sB = 0.2561, 0.0057, 0.0020, 0.0053
        fBd_sB, efBd_sB, sfBd_sB, tfBd_sB = 0.2106, 0.0055, 0.0020, 0.0051
        fBs, efBs, sfBs, tfBs = 0.2303, 0.0013, 0.0005, 0.0012
        fBp, efBp, sfBp, tfBp = 0.1895, 0.0013, 0.0005, 0.0012
        BK, eBK, sBK, tBK = 0.7627, 0.0060, 0.0020, 0.0057      # arXiv:2411.19861 NNLO
        FK, eFK, sFK, tFK = 0.1557, 0.0003, 0.0002, 0.0002
        k_eps, ek_eps, sk_eps, tk_eps = 0.94, 0.02, 0.01, 0.017  # arXiv:1911.06822
        eta_tt, e_ett, s_ett, t_ett = 0.5445, 0.0230, 0.0005, 0.0230  # arXiv:1911.06822 + 2108.00017
        eta_ut, e_eut, s_eut, t_eut = 0.4040, 0.0054, 0.0008, 0.0053  # arXiv:1911.06822 + 2207.07669
        mt, emt, smt, tmt = 162.80, 0.58, 0.27, 0.52            # 3-loop MSbar from PDG 2026 Mt=172.60(27)
        mc, emc, smc, tmc = 1.2730, 0.0028, 0.0013, 0.0025      # PDG 2026 Ch. 10 Eq. 10.38
        fKpi, efKpi, sfKpi, tfKpi = 0.9698, 0.0017, 0.0011, 0.0013
        fKfpi, efKfpi, sfKfpi, tfKfpi = 1.1934, 0.0019, 0.0009, 0.0017
        fDK, efDK, sfDK, tfDK = 0.7430, 0.0027, 0.0015, 0.0022
        fDpi, efDpi, sfDpi, tfDpi = 0.6296, 0.0050, 0.0030, 0.0040
        rho_bb = RHO_BD_BS_FLAG
    else:
        # CKMfitter Summer 2025 Table 2 lattice set (Dec 16, 2025)
        fBs_sB, efBs_sB, sfBs_sB, tfBs_sB = 0.26212, 0.00395, 0.0014, 0.0037
        fBd_sB, efBd_sB, sfBd_sB, tfBd_sB = 0.21555, 0.00375, 0.0014, 0.0035
        fBs, efBs, sfBs, tfBs = 0.22875, 0.00199, 0.00069, 0.00187
        fBp, efBp, sfBp, tfBp = 0.18877, 0.00189, 0.00065, 0.00177
        BK, eBK, sBK, tBK = 0.7692, 0.0121, 0.0019, 0.0120
        FK, eFK, sFK, tFK = 0.15547, 0.00060, 0.00018, 0.00057
        k_eps, ek_eps, sk_eps, tk_eps = 0.949, 0.029, 0.013, 0.026
        eta_tt, e_ett, s_ett, t_ett = 0.54, 0.03, 0.0, 0.03
        eta_ut, e_eut, s_eut, t_eut = 0.404, 0.007, 0.0, 0.007
        mt, emt, smt, tmt = 165.26, 0.32, 0.11, 0.30
        mc, emc, smc, tmc = 1.2977, 0.0121, 0.0013, 0.0120
        fKpi, efKpi, sfKpi, tfKpi = 0.9675, 0.0025, 0.0011, 0.0023
        fKfpi, efKfpi, sfKfpi, tfKfpi = 1.1987, 0.0011, 0.0009, 0.0007
        fDK, efDK, sfDK, tfDK = 0.742, 0.0045, 0.0020, 0.0040
        fDpi, efDpi, sfDpi, tfDpi = 0.624, 0.0072, 0.0040, 0.0060
        r1 = efBs_sB / fBs_sB
        r2 = efBd_sB / fBd_sB
        rxi = 0.0105 / 1.2160
        rho_bb = (r1**2 + r2**2 - rxi**2) / (2.0 * r1 * r2)

    if charm_ff_set == 'FNALMILC22':
        # Fermilab Lattice & MILC 2022 (arXiv:2212.12648) used in BESIII 2601.21196 & 2607.23945
        fDK, efDK, sfDK, tfDK = 0.7452, 0.0031, 0.0018, 0.0025
        fDpi, efDpi, sfDpi, tfDpi = 0.6300, 0.0051, 0.0031, 0.0040

    e_qed = 0.010 if ld_qed_charm else 0.0005
    names = [
        'fKpi', 'fKfpi', 'fDK', 'fDpi', 'etaEW_DK', 'etaEW_Dpi',
        'fBs_sB', 'fBd_sB', 'fBs', 'fBp', 'BK', 'FK',
        'kappa_eps', 'eta_tt', 'eta_ut', 'mt', 'mc', 'eta_B', 'Pc0', 'Xt'
    ]
    means = np.array([
        fKpi, fKfpi, fDK, fDpi, 1.009, 1.009,
        fBs_sB, fBd_sB, fBs, fBp, BK, FK,
        k_eps, eta_tt, eta_ut, mt, mc, 0.5510, 0.404, 1.481
    ])
    sigmas = np.array([
        efKpi, efKfpi, efDK, efDpi, e_qed, e_qed,
        efBs_sB, efBd_sB, efBs, efBp, eBK, eFK,
        ek_eps, e_ett, e_eut, emt, emc, 0.0022, 0.024, 0.009
    ])
    s_stat = np.array([
        sfKpi, sfKfpi, sfDK, sfDpi, 0.0, 0.0,
        sfBs_sB, sfBd_sB, sfBs, sfBp, sBK, sFK,
        sk_eps, s_ett, s_eut, smt, smc, 0.0, 0.0, 0.0
    ])
    s_th = np.array([
        tfKpi, tfKfpi, tfDK, tfDpi, e_qed, e_qed,
        tfBs_sB, tfBd_sB, tfBs, tfBp, tBK, tFK,
        tk_eps, t_ett, t_eut, tmt, tmc, 0.0022, 0.024, 0.009
    ])
    return names, means, sigmas, s_stat, s_th, rho_bb


def build_model(
    alpha_upd,
    vud_mode='EFT2026',
    vcb_mode='PDG_scaled',
    vub_mode='PDG_comb',
    charm_mode='Full2026',
    gamma_mode='LHCb2026',
    alpha_mode='BelleII2026',
    lattice_set='FLAG24',
    charm_ff_set=None,
    include_tau=False,
    include_BKnunu=False,
    subset='ALL',        # 'ALL', 'TREE_NO_LAM', 'LOOP_NO_LAM'
    lam_prior=None,      # (val, err) used only for TREE/LOOP comparison at common lambda
    drop_obs=None,
    rfit=False,
):
    ld_qed = (charm_mode != 'Full2026_noLDQED')
    names, nu_mean, nu_sig, nu_stat, nu_th, rho_bb = get_nuisance_spec(lattice_set, ld_qed, charm_ff_set=charm_ff_set)
    if charm_mode == 'RawBESIII_noEtaEW':
        nu_mean[4] = 1.0
        nu_mean[5] = 1.0
        nu_sig[4] = 0.0005
        nu_sig[5] = 0.0005

    # Exact Kmu2/pimu2 pairing: FLAG 2024 isoQCD fK+/fpi+=1.1934(19) pairs with PDG Ch.71 Eq.(71.12) 0.27599(41);
    # CKMfitter pure-QCD fK/fpi=1.1987(11) pairs with PDG Ch.67 pure-QCD 0.27679(34).
    kmu2_val = 0.27599 if lattice_set == 'FLAG24' else 0.27679
    kmu2_err = 0.00041 if lattice_set == 'FLAG24' else 0.00034

    def obs_terms(x):
        lam, A, rhobar, etabar = x[:4]
        nu = x[4:]
        V = ckm_matrix(lam, A, rhobar, etabar)
        alpha_p, beta_p, gamma_p, beta_s_p = ckm_angles_deg(V)

        items = {}

        def add(tag, pred, obs, ep, em=None, st=None, th=None, sector='tree'):
            if drop_obs == tag:
                return
            if subset == 'TREE_NO_LAM' and sector != 'tree_3':
                return
            if subset == 'LOOP_NO_LAM' and sector != 'loop':
                return
            if em is None:
                em = ep
            if rfit and (th is not None):
                c = rfit_chi2(pred, obs, st, th)
            else:
                c = asym_res(pred, obs, ep, em)**2
            items[tag] = (pred, obs, ep, em, c)

        # --- FIRST ROW (sector='tree_12') ---
        if vud_mode == 'EFT2026':
            # Novario, Cirigliano et al. Nov 2026 (arXiv:2611.18830)
            add('Vud_0+', abs(V[0, 0]), 0.9739, 0.0006, 0.0006, 0.00011, 0.00059, sector='tree_12')
        elif vud_mode == 'PDG2026':
            # PDG 2026 Ch. 12 Eq. (12.7) & Ch. 67 Eq. (67.4)
            add('Vud_0+', abs(V[0, 0]), 0.97367, 0.00032, 0.00032, 0.00011, 0.00030, sector='tree_12')
        elif vud_mode == 'Wu_EM':
            # Wu et al. Dec 2026 VS-IMSRG 1.8/2.0 EM (arXiv:2612.03502)
            add('Vud_0+', abs(V[0, 0]), 0.97305, 0.00080, sector='tree_12')
        add('Vud_n', abs(V[0, 0]), 0.97403, 0.00042, sector='tree_12')    # best tau_n + PERKEO III (arXiv:2611.18830)
        add('Vud_pi', abs(V[0, 0]), 0.97346, 0.00283, sector='tree_12')   # PIBETA (arXiv:2611.18830)
        add('Kl3', abs(V[0, 1]) * nu[0], 0.21656, 0.00035, sector='tree_12')  # PDG 2026 Ch. 67 Eq. (67.11)
        add('Kmu2', (abs(V[0, 1]) / abs(V[0, 0])) * nu[1], kmu2_val, kmu2_err, sector='tree_12')
        if include_tau:
            add('Vus_tau', abs(V[0, 1]), 0.2208, 0.0014, sector='tree_12')  # HFLAV 2024 arXiv:2411.18639 / PDG 2026 Ch. 12

        # --- SECOND ROW (sector='tree_12') ---
        # Following FLAG 2024 (arXiv:2411.04268 Eqs. 144 & 148) and Kitahara et al. (arXiv:2511.22383 Table 1 & Fig. 12),
        # we model the BESIII 2026 products as eta_EW * f_+(0) * |V_{cq}| with eta_EW=1.009 +/- 0.010 (1% LD-QED),
        # using our chosen FLAG 2024 f_+(0) inputs in A1 (and FNAL/MILC 22 in sensitivity check A10c).
        add('DKlnu', nu[4] * nu[2] * abs(V[1, 1]), 0.7183, 0.0016, sector='tree_12')   # BESIII Jan 2026 arXiv:2601.21196
        add('Dpilnu', nu[5] * nu[3] * abs(V[1, 0]), 0.1425, 0.0006, sector='tree_12')  # BESIII Jul 2026 arXiv:2607.23945
        if charm_mode == 'PDG_Sirlin_Ds':
            add('Ds_lnu', abs(V[1, 1]), 0.9764, 0.0100, sector='tree_12')              # PDG 2026 Ch. 71 Eq. (71.24)
        else:
            add('Ds_lnu', abs(V[1, 1]), 0.991, 0.007, sector='tree_12')                # Kitahara Nov 2025 arXiv:2511.22383 Eq. (4.24)
        add('Dp_lnu', abs(V[1, 0]), 0.2223, 0.0030, sector='tree_12')                  # PDG 2026 Ch. 71 Eq. (71.24)
        add('Vcd_nuN', abs(V[1, 0]), 0.230, 0.011, sector='tree_12')                   # PDG 2026 Ch. 12 Sec. 12.2.3

        # --- THIRD-ROW TREE (sector='tree_3') ---
        if vcb_mode == 'PDG_scaled':
            # PDG 2026 Ch. 12 Eq. (12.11) & Ch. 75 Eq. (75.3) scaled incl+excl: (40.7 +/- 1.3)e-3
            add('Vcb_B', abs(V[1, 2]), 0.0407, 0.0013, 0.0013, 0.0005, 0.0012, sector='tree_3')
        elif vcb_mode == 'Incl2026':
            # Fael, Milutin, Prim, Vos Sept 2026 unified HQE (arXiv:2609.28752)
            add('Vcb_B', abs(V[1, 2]), 0.04232, 0.00030, 0.00030, 0.00028, 0.00010, sector='tree_3')
        elif vcb_mode == 'Excl2026':
            # PDG 2026 Ch. 75 Eq. (75.20) exclusive average
            add('Vcb_B', abs(V[1, 2]), 0.03950, 0.00050, 0.00050, 0.00030, 0.00040, sector='tree_3')
        elif vcb_mode == 'Both_unscaled':
            add('Vcb_incl', abs(V[1, 2]), 0.04232, 0.00030, sector='tree_3')
            add('Vcb_excl', abs(V[1, 2]), 0.03950, 0.00050, sector='tree_3')
        add('Vcb_ATLAS', abs(V[1, 2]), 0.050, 0.011, 0.014, sector='tree_3')           # ATLAS Mar 2026 arXiv:2603.16414
        add('Vcb_CMS', abs(V[1, 2]), 0.0459, 0.0078, 0.0090, sector='tree_3')          # CMS Oct 2026 arXiv:2611.01274

        if vub_mode == 'PDG_comb':
            # PDG 2026 Ch. 12 Eq. (12.12) & Ch. 75 Eq. (75.31) combined incl+excl
            add('Vub_B', abs(V[0, 2]), 0.00389, 0.00016, 0.00016, 0.00008, 0.00014, sector='tree_3')
        elif vub_mode == 'Both_unscaled':
            # Incl (PDG + Belle II Dec 2025 arXiv:2512.08056): 4.03(16)e-3; Excl (PDG 2026): 3.75(20)e-3
            add('Vub_incl', abs(V[0, 2]), 0.00403, 0.00016, sector='tree_3')
            add('Vub_excl', abs(V[0, 2]), 0.00375, 0.00020, sector='tree_3')
        add('Vub_Vcb_Lb', abs(V[0, 2]) / abs(V[1, 2]), 0.0790, 0.0057, sector='tree_3')    # PDG 2026 Ch. 75 / CKMfitter S25
        add('Vub_Vcb_Bs_hi', abs(V[0, 2]) / abs(V[1, 2]), 0.0861, 0.0068, sector='tree_3') # FLAG 2024 arXiv:2411.04268
        add('Vub_Vcb_Bs_lo', abs(V[0, 2]) / abs(V[1, 2]), 0.0779, 0.0102, sector='tree_3') # FLAG 2024 arXiv:2411.04268
        # B+ -> tau+ nu: inverse-variance avg of PDG 2026 Ch. 71 Table 71.5 (1.06(20)e-4) + Belle II hadronic (1.24(41)(19)e-4, Ch. 71 p. 12)
        add('B_taunu', predict_B_taunu(V, nu[9]), 1.09e-4, 0.18e-4, sector='tree_3')
        add('Vtb_st', abs(V[2, 2]), 1.002, 0.024, sector='tree_3')                     # PDG 2026 Ch. 12 Eq. (12.15)

        if gamma_mode == 'LHCb2026':
            # LHCb Nov 2026 (arXiv:2611.26449) + Belle/Belle II (cited in 2611.26449)
            add('gamma_LHCb', gamma_p, 63.2, 2.3, 2.2, sector='tree_3')
            add('gamma_Belle', gamma_p, 78.6, 7.2, 7.3, sector='tree_3')
        else:
            add('gamma_pre', gamma_p, 66.4, 2.7, 2.8, sector='tree_3')                 # PDG 2026 / CKMfitter S25

        # --- LOOP MIXING, CPV ANGLES & RARE FCNCs (sector='loop') ---
        add('sin2beta', math.sin(2.0 * math.radians(beta_p)), 0.710, 0.011, sector='loop')  # PDG 2026 Ch. 76 Eq. 76.5
        add('cos2beta', math.cos(2.0 * math.radians(beta_p)), 0.91, 0.25, sector='loop')    # PDG 2026 Ch. 76 p. 3
        if alpha_mode == 'BelleII2026':
            add('alpha', alpha_p, alpha_upd[0], alpha_upd[1], alpha_upd[2], sector='loop')  # Updated w/ arXiv:2606.20797
        else:
            add('alpha', alpha_p, 84.1, 3.7, 3.0, sector='loop')                            # PDG 2026 Ch. 76 Eq. 76.10
        add('phis', -2.0 * beta_s_p, -0.053, 0.013, sector='loop')                          # PDG 2026 Ch. 74 Eq. 74.29
        add('dmd', predict_dmq(V, 'd', nu[7], nu[15], nu[17]), 0.5068, 0.0019, sector='loop')  # PDG 2026 Ch. 74 Eq. 74.16
        add('dms', predict_dmq(V, 's', nu[6], nu[15], nu[17]), 17.766, 0.006, sector='loop')   # PDG 2026 Ch. 74 Eq. 74.18
        add('epsK', predict_epsK(V, nu[10], nu[11], nu[12], nu[15], nu[16], nu[13], nu[14]),
            2.228e-3, 0.011e-3, sector='loop')                                                 # PDG 2026 / CKMfitter S25
        br_bsmu = predict_Bs_mumu(V, nu[8] * 1e3)
        # PDG 2026 Ch. 72 Sec. 72.6 (3.34(27)e-9) + 1.72% non-parametric SM err (arXiv:2407.03810)
        add('Bs_mumu', br_bsmu, 3.34e-9, math.hypot(0.27e-9, 0.0172 * br_bsmu), sector='loop')
        # NA62 July 2026 combined 2016-2024 (arXiv:2607.16413 & 2611.16530)
        add('K_pinunu', predict_K_pinunu(V, Xt=nu[19], Pc0=nu[18]), 9.6e-11, 1.9e-11, 1.8e-11, sector='loop')
        if include_BKnunu:
            br_bkn = predict_B_Knunu(V)
            add('B_Knunu', br_bkn, 1.3e-5, math.hypot(0.4e-5, 0.055 * br_bkn), sector='loop')

        # Nuisance penalty
        nu_c2 = 0.0
        if lam_prior is not None:
            nu_c2 += ((lam - lam_prior[0]) / lam_prior[1])**2
        if not rfit:
            for i in range(len(nu)):
                if i in (6, 7):
                    continue
                nu_c2 += ((nu[i] - nu_mean[i]) / nu_sig[i])**2
            d6 = (nu[6] - nu_mean[6]) / nu_sig[6]
            d7 = (nu[7] - nu_mean[7]) / nu_sig[7]
            nu_c2 += (d6**2 + d7**2 - 2.0 * rho_bb * d6 * d7) / (1.0 - rho_bb**2)
        else:
            for i in range(len(nu)):
                if i in (6, 7):
                    continue
                nu_c2 += rfit_chi2(nu[i], nu_mean[i], nu_stat[i], nu_th[i])
            xi_val = nu[6] / nu[7]
            xi_mean = nu_mean[6] / nu_mean[7]
            xi_th = 0.015 if lattice_set == 'FLAG24' else 0.008
            xi_st = 0.006 if lattice_set == 'FLAG24' else 0.007
            nu_c2 += rfit_chi2(nu[6], nu_mean[6], nu_stat[6], nu_th[6])
            nu_c2 += rfit_chi2(xi_val, xi_mean, xi_st, xi_th)

        return items, nu_c2

    def chi2_fn(x):
        if x[0] <= 0.15 or x[0] >= 0.30 or x[1] <= 0.5 or x[1] >= 1.2 or abs(x[2]) > 0.8 or abs(x[3]) > 0.8:
            return 1e10
        items, nu_c2 = obs_terms(x)
        return sum(v[4] for v in items.values()) + nu_c2

    x0 = np.concatenate([[0.2245, 0.838, 0.156, 0.353], nu_mean])
    return chi2_fn, obs_terms, x0, names, nu_mean, nu_sig, rho_bb


# =============================================================================
# SECTION 4: SUITE 2 — PILLAR A: LATE-2026 GLOBAL SM FITS & SENSITIVITY MATRIX
# =============================================================================
def run_suite_2_pillar_a(alpha_upd):
    print("\n" + "=" * 78)
    print("SUITE 2 (PILLAR A): UNIFIED LATE-2026 SM GLOBAL FITS & SENSITIVITY MATRIX")
    print("=" * 78)
    scenarios = [
        ("A1. Conservative Baseline (EFT26 Vud, PDG Vcb, 1% QED, FLAG24)",
         dict(vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A2. Traditional PDG26 |Vud|=0.97367(32)",
         dict(vud_mode='PDG2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A3. Inclusive |Vcb|=42.32(30)e-3 (Fael 2026)",
         dict(vud_mode='EFT2026', vcb_mode='Incl2026', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A4. Exclusive |Vcb|=39.50(50)e-3 (PDG/FLAG24)",
         dict(vud_mode='EFT2026', vcb_mode='Excl2026', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A5. Aggressive Unscaled (PDG Vud, incl+excl Vcb/Vub, no QED, +tau)",
         dict(vud_mode='PDG2026', vcb_mode='Both_unscaled', vub_mode='Both_unscaled', charm_mode='Full2026_noLDQED',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', include_tau=True)),
        ("A6. Aggressive Unscaled + B+->K+nunu (World Avg)",
         dict(vud_mode='PDG2026', vcb_mode='Both_unscaled', vub_mode='Both_unscaled', charm_mode='Full2026_noLDQED',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', include_tau=True, include_BKnunu=True)),
        ("A7. Late-2026 + CKMfitter S25 Lattice (pure-QCD Kmu2)",
         dict(vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='CKMfitterS25')),
        ("A8. Pre-2026 Benchmark (PDG Vud, Sirlin Ds, pre-2026 g/a, CKM lat)",
         dict(vud_mode='PDG2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='PDG_Sirlin_Ds',
              gamma_mode='PreRun3', alpha_mode='PDG2026', lattice_set='CKMfitterS25')),
        ("A9. Wu Dec 2026 VS-IMSRG EM |Vud|=0.97305(80)",
         dict(vud_mode='Wu_EM', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A10a. Charm ablation: NO 1% LD-QED on D->K/pi lnu",
         dict(vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026_noLDQED',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A10b. Charm ablation: Raw BESIII omitting eta_EW=1.009",
         dict(vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='RawBESIII_noEtaEW',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24')),
        ("A10c. Charm lattice sensitivity: FNAL/MILC22 f+(0)=0.7452,0.6300",
         dict(vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026',
              gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', charm_ff_set='FNALMILC22')),
    ]

    results = {}
    for lbl, kw in scenarios:
        fn, ofn, x0, nu_names, nu_mean, nu_sig, rho_bb = build_model(alpha_upd, **kw)
        r = solve_fit(fn, x0, method='BFGS')
        its, nu_c2 = ofn(r.x)
        ndof = len(its) - 4
        pval = float(chi2_dist.sf(r.fun, ndof))
        zsig = float(norm.isf(pval / 2.0)) if 0.0 < pval < 1.0 else (10.0 if pval == 0.0 else 0.0)
        cov = num_hess_cov(fn, r.x) if lbl.startswith(("A1.", "A3.", "A4.", "A7.")) else None
        errs = np.sqrt(np.maximum(np.diag(cov), 0.0)) if cov is not None else None
        V = ckm_matrix(*r.x[:4])
        a_p, b_p, g_p, bs_p = ckm_angles_deg(V)
        key = lbl.split('.')[0]
        results[key] = {
            'x': r.x, 'cov': cov, 'errs': errs, 'chi2': r.fun, 'ndof': ndof,
            'pval': pval, 'zsig': zsig, 'V': V, 'items': its, 'nu_c2': nu_c2,
            'fn': fn, 'ofn': ofn, 'nu_names': nu_names, 'nu_mean': nu_mean, 'nu_sig': nu_sig,
        }
        if errs is not None:
            print(f"  {lbl}")
            print(f"    chi2/dof={r.fun:.2f}/{ndof} (p={pval:.4f}, {zsig:.2f}s) | "
                  f"lam={r.x[0]:.5f}({errs[0]*1e5:.0f}), A={r.x[1]:.4f}({errs[1]*1e4:.0f}), "
                  f"rho={r.x[2]:.4f}({errs[2]*1e4:.0f}), eta={r.x[3]:.4f}({errs[3]*1e4:.0f})")
            print(f"    |Vcb|={abs(V[1,2])*1e3:.2f}e-3, |Vub|={abs(V[0,2])*1e3:.3f}e-3, "
                  f"|Vtd|={abs(V[2,0])*1e3:.3f}e-3, |Vts|={abs(V[2,1])*1e3:.2f}e-3 | "
                  f"a={a_p:.2f}, b={b_p:.2f}, g={g_p:.2f} deg")
        else:
            print(f"  {lbl}")
            print(f"    chi2/dof={r.fun:.2f}/{ndof} (p={pval:.4f}, {zsig:.2f}s) | "
                  f"lam={r.x[0]:.5f}, A={r.x[1]:.4f}, rho={r.x[2]:.4f}, eta={r.x[3]:.4f}")

    # Key assertions: A1 < 3sig, A4 > 3sig, A5 > 5sig, A8 < 1.5sig
    assert results['A1']['zsig'] < 2.5
    assert results['A4']['zsig'] > 3.5
    assert results['A5']['zsig'] > 5.0
    assert results['A8']['zsig'] < 1.5
    return results


# =============================================================================
# SECTION 5: SUITE 3 — PILLAR B: ANGLE SUM, LOO PULLS, 3-FRAMEWORK, TREE vs LOOP, 5 CLUSTERS
# =============================================================================
def run_suite_3_pillar_b(alpha_res, a_results):
    print("\n" + "=" * 78)
    print("SUITE 3 (PILLAR B): ANGLE SUM, LOO PULLS, 3-FRAMEWORK, TREE/LOOP & 5 CLUSTERS")
    print("=" * 78)
    alpha_upd = alpha_res['pdg_upd']
    a1 = a_results['A1']

    # --- 3.1 Direct angle-sum test ---
    print("\n[B1. Direct Unitarity-Triangle Angle-Sum Test (alpha + beta + gamma = 180 deg)]")
    beta_dir = 0.5 * math.degrees(math.asin(0.710))
    beta_err = math.degrees(0.011 / (2.0 * math.cos(math.asin(0.710))))
    w1, w2 = 1.0 / 2.25**2, 1.0 / 7.25**2
    g_comb = (63.2 * w1 + 78.6 * w2) / (w1 + w2)
    eg_comb = 1.0 / math.sqrt(w1 + w2)
    g_tension = (78.6 - 63.2) / math.hypot(2.3, 7.3)
    print(f"  Direct beta = {beta_dir:.2f} +/- {beta_err:.2f} deg; LHCb vs Belle/Belle II gamma tension = {g_tension:.2f} sig; combined gamma = {g_comb:.2f} +/- {eg_comb:.2f} deg")
    for nm, (ac, ap, am), (gc, ge) in [
        ("PDG-alpha-upd + beta + LHCb26-gamma", alpha_res['pdg_upd'], (63.2, 2.3)),
        ("PDG-alpha-upd + beta + Comb26-gamma", alpha_res['pdg_upd'], (g_comb, eg_comb)),
        ("CKM-alpha-upd + beta + LHCb26-gamma", alpha_res['ckm_upd'], (63.2, 2.3)),
        ("CKM-alpha-upd + beta + Comb26-gamma", alpha_res['ckm_upd'], (g_comb, eg_comb)),
        ("Pre-2026 PDG alpha + beta + gamma",   (84.1, 3.7, 3.0),     (66.4, 2.75)),
    ]:
        s = ac + beta_dir + gc
        se = math.sqrt(ap**2 + beta_err**2 + ge**2)
        print(f"  {nm:<38}: {s:.2f} +/- {se:.2f} deg -> deficit = {s - 180.0:+.2f} deg ({(s - 180.0)/se:+.2f} sig)")

    # --- 3.2 Exact Leave-One-Out Pulls (all 30 observables in A1) ---
    print("\n[B2. Exact Leave-One-Out (LOO) Pulls in Late-2026 Conservative Baseline A1]")
    print(f"  {'Observable':<15} {'Measured':>12} {'Fit Pred':>12} {'chi2_in':>8} {'LOO dchi2':>10} {'LOO Pull':>9}")
    loo_pulls = {}
    for tag, (pred, obs, ep, em, c_in) in a1['items'].items():
        fn_d, _, _, *_ = build_model(
            alpha_upd, vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb',
            charm_mode='Full2026', gamma_mode='LHCb2026', alpha_mode='BelleII2026',
            lattice_set='FLAG24', drop_obs=tag
        )
        rd = solve_fit(fn_d, a1['x'], method='BFGS')
        dchi2 = max(0.0, a1['chi2'] - rd.fun)
        items_at_loo, _ = a1['ofn'](rd.x)
        pred_loo = items_at_loo[tag][0]
        sgn = 1.0 if (obs - pred_loo) >= 0.0 else -1.0
        pull = sgn * math.sqrt(dchi2)
        loo_pulls[tag] = (pred_loo, dchi2, pull)
        print(f"  {tag:<15} {obs:12.5g} {pred:12.5g} {c_in:8.2f} {dchi2:10.2f} {pull:+8.2f}s")
    loop_tags = ['sin2beta', 'cos2beta', 'phis', 'dmd', 'dms', 'epsK', 'Bs_mumu', 'K_pinunu']
    max_loop_pull = max(abs(loo_pulls[t][2]) for t in loop_tags)
    print(f"  Max |LOO pull| among all 8 loop observables = {max_loop_pull:.2f} sig (excluding direct alpha: {loo_pulls['alpha'][2]:+.2f} sig)")
    assert max_loop_pull < 1.5

    # --- 3.3 Three-Framework Comparison (Gaussian vs Rfit vs Bayesian Posterior) ---
    print("\n[B3. Three-Framework Statistical Comparison on Baseline A1 (Gaussian / Rfit / Bayesian)]")
    # (2) CKMfitter-style Rfit
    fn_rf, ofn_rf, _, *_ = build_model(
        alpha_upd, vud_mode='EFT2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb',
        charm_mode='Full2026', gamma_mode='LHCb2026', alpha_mode='BelleII2026',
        lattice_set='FLAG24', rfit=True
    )
    res_rf = solve_fit(fn_rf, a1['x'], method='Rfit')
    p_rf = float(chi2_dist.sf(res_rf.fun, 26))
    z_rf = float(norm.isf(p_rf / 2.0))
    print(f"  Rfit A1: chi2/dof = {res_rf.fun:.2f}/26 (p = {p_rf:.4f}, Z = {z_rf:.2f} sig)")

    def rfit_profile_1d(param_idx, center, step, npts=10):
        c2_0 = res_rf.fun
        def scan_dir(sgn):
            vs, dcs = [center], [0.0]
            y_cur = np.delete(res_rf.x, param_idx)
            v = center
            for _ in range(npts):
                v += sgn * step
                def sub_fn(y):
                    return fn_rf(np.insert(y, param_idx, v))
                r = minimize(sub_fn, y_cur, method='Powell', options={'xtol': 1e-5, 'ftol': 1e-5, 'maxiter': 2500})
                y_cur = r.x
                dc = max(0.0, r.fun - c2_0)
                vs.append(v)
                dcs.append(dc)
                if dc > 4.6:
                    break
            return vs, dcs
        vl, dcl = scan_dir(-1.0)
        vr, dcr = scan_dir(+1.0)
        def cross(vs, dcs, thr):
            for k in range(len(dcs) - 1):
                if dcs[k] <= thr <= dcs[k + 1]:
                    t = (thr - dcs[k]) / max(1e-12, dcs[k + 1] - dcs[k])
                    return vs[k] + t * (vs[k + 1] - vs[k])
            return vs[-1]
        return cross(vl, dcl, 1.0), cross(vr, dcr, 1.0), cross(vl, dcl, 4.0), cross(vr, dcr, 4.0)

    for idx, nm, stp in [(0, 'lambda', 0.00035), (1, 'A', 0.008), (2, 'rhobar', 0.007), (3, 'etabar', 0.006)]:
        l1, r1, l2, r2 = rfit_profile_1d(idx, res_rf.x[idx], stp)
        print(f"    Rfit {nm:<7} = {res_rf.x[idx]:.5f} +{r1 - res_rf.x[idx]:.5f}/-{res_rf.x[idx] - l1:.5f} (68%) | 95% CL: [{l2:.5f}, {r2:.5f}]")

    # Rfit on A2, A3, A4
    rfit_sens = {}
    for key, kw in [
        ('A2', dict(vud_mode='PDG2026', vcb_mode='PDG_scaled', vub_mode='PDG_comb', charm_mode='Full2026', gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', rfit=True)),
        ('A3', dict(vud_mode='EFT2026', vcb_mode='Incl2026',   vub_mode='PDG_comb', charm_mode='Full2026', gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', rfit=True)),
        ('A4', dict(vud_mode='EFT2026', vcb_mode='Excl2026',   vub_mode='PDG_comb', charm_mode='Full2026', gamma_mode='LHCb2026', alpha_mode='BelleII2026', lattice_set='FLAG24', rfit=True)),
    ]:
        fn_r, ofn_r, _, *_ = build_model(alpha_upd, **kw)
        rr = solve_fit(fn_r, res_rf.x, method='Rfit')
        nd = len(ofn_r(rr.x)[0]) - 4
        pv = float(chi2_dist.sf(rr.fun, nd))
        zv = float(norm.isf(pv / 2.0))
        rfit_sens[key] = (rr.fun, nd, pv, zv)
        print(f"  Rfit {key}: chi2/dof = {rr.fun:.2f}/{nd} (p = {pv:.4f}, Z = {zv:.2f} sig)")
    assert rfit_sens['A4'][3] > 3.0, "Exclusive |Vcb| must exceed 3 sigma even under Rfit!"

    # (3) Bayesian Posterior via Student-t Importance Sampling
    rng = np.random.default_rng(20261228)
    N_IS = 25000
    d = len(a1['x'])
    L_cov = np.linalg.cholesky(a1['cov'] * 1.05)
    df_t = 12.0
    z_norm = rng.standard_normal((N_IS, d))
    chi_draw = rng.chisquare(df_t, size=N_IS)
    scale_t = np.sqrt(df_t / chi_draw)[:, None]
    samples = a1['x'][None, :] + (z_norm @ L_cov.T) * scale_t
    quad_prop = np.sum(z_norm**2, axis=1) * (df_t / chi_draw)
    log_q = -0.5 * (df_t + d) * np.log1p(quad_prop / df_t)
    log_p = np.array([-0.5 * a1['fn'](s) for s in samples])
    log_w = log_p - log_q
    log_w -= np.max(log_w)
    w = np.exp(log_w)
    w /= np.sum(w)
    ess = float(1.0 / np.sum(w**2))
    print(f"  Bayesian Posterior (IS N={N_IS}, ESS={ess:.0f}, {100.0*ess/N_IS:.1f}% efficiency):")
    for idx, nm in enumerate(['lambda', 'A', 'rhobar', 'etabar']):
        vals = samples[:, idx]
        mean = float(np.sum(w * vals))
        std = float(math.sqrt(np.sum(w * (vals - mean)**2)))
        order = np.argsort(vals)
        cdf = np.cumsum(w[order])
        q025, q16, q50, q84, q975 = np.interp([0.025, 0.15865, 0.5, 0.84135, 0.975], cdf, vals[order])
        print(f"    Bayes {nm:<7} = {mean:.5f} +/- {std:.5f} (68% [{q16:.5f}, {q84:.5f}], 95% [{q025:.5f}, {q975:.5f}])")
        assert abs(mean - a1['x'][idx]) < 0.15 * a1['errs'][idx]
    assert ess > 2000.0

    # --- 3.4 Exact Tree-Only vs Loop-Only Consistency Test ---
    print("\n[B4. Tree-Only vs Loop-Only Consistency in (A, rhobar, etabar) at Common lambda]")
    lam_p = (a1['x'][0], a1['errs'][0])
    fn_lp, ofn_lp, x0_lp, *_ = build_model(alpha_upd, subset='LOOP_NO_LAM', lam_prior=lam_p)
    r_lp = solve_fit(fn_lp, a1['x'])
    cov_lp = num_hess_cov(fn_lp, r_lp.x)
    mu_lp, C_lp = r_lp.x[1:4], cov_lp[1:4, 1:4]
    nd_lp = len(ofn_lp(r_lp.x)[0]) - 3
    print(f"  Loop-only: chi2/dof={r_lp.fun:.2f}/{nd_lp} (p={chi2_dist.sf(r_lp.fun, nd_lp):.4f}) | "
          f"A={mu_lp[0]:.4f}({math.sqrt(C_lp[0,0])*1e4:.0f}), rho={mu_lp[1]:.4f}({math.sqrt(C_lp[1,1])*1e4:.0f}), eta={mu_lp[2]:.4f}({math.sqrt(C_lp[2,2])*1e4:.0f})")
    for lbl, vcb_m in [("Conservative PDG-scaled |Vcb|", 'PDG_scaled'),
                       ("Inclusive |Vcb| (Fael 2026)",   'Incl2026'),
                       ("Exclusive |Vcb| (PDG/FLAG24)",  'Excl2026')]:
        fn_tr, ofn_tr, _, *_ = build_model(alpha_upd, vcb_mode=vcb_m, subset='TREE_NO_LAM', lam_prior=lam_p)
        r_tr = solve_fit(fn_tr, a1['x'])
        cov_tr = num_hess_cov(fn_tr, r_tr.x)
        mu_tr, C_tr = r_tr.x[1:4], cov_tr[1:4, 1:4]
        diff3 = mu_tr - mu_lp
        c2_3d = float(diff3 @ np.linalg.inv(C_tr + C_lp) @ diff3)
        p_3d = float(chi2_dist.sf(c2_3d, 3))
        z_3d = float(norm.isf(p_3d / 2.0))
        diff2 = mu_tr[1:3] - mu_lp[1:3]
        c2_2d = float(diff2 @ np.linalg.inv(C_tr[1:3, 1:3] + C_lp[1:3, 1:3]) @ diff2)
        p_2d = float(chi2_dist.sf(c2_2d, 2))
        z_2d = float(norm.isf(p_2d / 2.0))
        print(f"  Tree ({lbl:<29}) vs Loop: 3D chi2={c2_3d:.2f}/3 (p={p_3d:.4f}, {z_3d:.2f}s) | 2D (rho,eta) chi2={c2_2d:.2f}/2 (p={p_2d:.4f}, {z_2d:.2f}s)")

    # --- 3.5 Five-Cluster Tension Decomposition ---
    print("\n[B5. Five-Cluster Sub-Sector Tension Decomposition]")
    # Cluster 1: First-row CAA (bounded 1D minimization on lambda)
    vus_kl3 = 0.21656 / 0.9698
    evus_kl3 = vus_kl3 * math.hypot(0.00035 / 0.21656, 0.0017 / 0.9698)
    R_km2 = 0.27599 / 1.1934
    eR_km2 = R_km2 * math.hypot(0.00041 / 0.27599, 0.0019 / 1.1934)
    for lbl, vud_v, vud_e, inc_npi, inc_tau in [
        ("1a. EFT26 Vud + n + pi + Kl3 + Kmu2 (4 dof)",       0.97390, 0.00060, True,  False),
        ("1b. PDG26 Vud + n + pi + Kl3 + Kmu2 (4 dof)",       0.97367, 0.00032, True,  False),
        ("1c. PDG26 Vud + n + pi + Kl3 + Kmu2 + tau (5 dof)", 0.97367, 0.00032, True,  True),
        ("1d. Classic 3-obs PDG26 Vud + Kl3 + Kmu2 (2 dof)",  0.97367, 0.00032, False, False),
        ("1e. Classic 3-obs EFT26 Vud + Kl3 + Kmu2 (2 dof)",  0.97390, 0.00060, False, False),
        ("1f. Wu26 EM Vud + n + pi + Kl3 + Kmu2 (4 dof)",     0.97305, 0.00080, True,  False),
    ]:
        def c2_r1(lam):
            vud = math.sqrt(1.0 - lam**2 - 0.00376**2)
            c = ((vud - vud_v) / vud_e)**2 + ((lam - vus_kl3) / evus_kl3)**2 + ((lam / vud - R_km2) / eR_km2)**2
            if inc_npi:
                c += ((vud - 0.97403) / 0.00042)**2 + ((vud - 0.97346) / 0.00283)**2
            if inc_tau:
                c += ((lam - 0.2208) / 0.0014)**2
            return c
        r1 = minimize_scalar(c2_r1, bounds=(0.18, 0.27), method='bounded')
        nd1 = (2 + (2 if inc_npi else 0) + (1 if inc_tau else 0))
        p1 = float(chi2_dist.sf(r1.fun, nd1))
        print(f"  Cluster {lbl:<50}: chi2={r1.fun:.2f}/{nd1} (p={p1:.4f}, {norm.isf(p1/2):.2f}s), lam={r1.x:.5f}")

    # Cluster 2: Second-row charm radiative-correction & lattice sensitivity
    # (Following FLAG 2024 arXiv:2411.04268 Eqs. 144 & 148 and Kitahara et al. arXiv:2511.22383 Table 1 & Fig. 12)
    vcs_besiii_pub = 0.7183 / 0.7452
    evcs_besiii_pub = vcs_besiii_pub * math.hypot(0.0016 / 0.7183, 0.0031 / 0.7452)
    vcd_besiii_pub = 0.1425 / 0.6300
    evcd_besiii_pub = vcd_besiii_pub * math.hypot(0.0006 / 0.1425, 0.0051 / 0.6300)
    assert abs(vcs_besiii_pub - 0.9639) < 0.0001 and abs(vcd_besiii_pub - 0.2262) < 0.0001

    vcs_sl_ew = 0.7183 / (1.009 * 0.7430)
    evcs_sl_noq = vcs_sl_ew * math.hypot(0.0016 / 0.7183, 0.0027 / 0.7430)
    evcs_sl_q = math.hypot(evcs_sl_noq, 0.010 * vcs_sl_ew)
    vcs_sl_raw = 0.7183 / 0.7430
    evcs_sl_raw = vcs_sl_raw * math.hypot(0.0016 / 0.7183, 0.0027 / 0.7430)
    t_noq = (0.991 - vcs_sl_ew) / math.hypot(0.007, evcs_sl_noq)
    t_q = (0.991 - vcs_sl_ew) / math.hypot(0.007, evcs_sl_q)
    t_old = (0.9764 - vcs_sl_raw) / math.hypot(0.0100, evcs_sl_raw)

    # Sensitivity with BESIII's FNAL/MILC 22 f_+^{DK}(0)=0.7452(31) and Kitahara's NDR eta_EW=1.0068
    vcs_fm_ew = 0.7183 / (1.009 * 0.7452)
    evcs_fm_noq = vcs_fm_ew * math.hypot(0.0016 / 0.7183, 0.0031 / 0.7452)
    evcs_fm_q = math.hypot(evcs_fm_noq, 0.010 * vcs_fm_ew)
    t_fm_noq = (0.991 - vcs_fm_ew) / math.hypot(0.007, evcs_fm_noq)
    t_fm_q = (0.991 - vcs_fm_ew) / math.hypot(0.007, evcs_fm_q)

    vcs_flag_ndr = 0.7183 / (1.0068 * 0.7430)
    t_flag_ndr_noq = (0.991 - vcs_flag_ndr) / math.hypot(0.007, evcs_sl_noq)
    t_flag_ndr_q = (0.991 - vcs_flag_ndr) / math.hypot(0.007, evcs_sl_q)
    vcs_fm_ndr = 0.7183 / (1.0068 * 0.7452)
    t_fm_ndr_noq = (0.991 - vcs_fm_ndr) / math.hypot(0.007, evcs_fm_noq)
    t_fm_ndr_q = (0.991 - vcs_fm_ndr) / math.hypot(0.007, evcs_fm_q)

    print(f"  Cluster 2 (Charm): BESIII published (FNAL/MILC22, no eta_EW): |Vcs|={vcs_besiii_pub:.4f}+/-{evcs_besiii_pub:.4f} (2601.21196: 0.9639), |Vcd|={vcd_besiii_pub:.4f}+/-{evcd_besiii_pub:.4f} (2607.23945: 0.2262)")
    print(f"    Our FLAG24 choice (0.7430) + eta_EW=1.009:  |Vcs|={vcs_sl_ew:.4f}+/-{evcs_sl_noq:.4f}(exp+lat)+/-{0.010*vcs_sl_ew:.4f}(1% QED) | vs Ds(0.991(7)): {t_noq:.2f}s (no LD-QED), {t_q:.2f}s (+1% LD-QED) [old Sirlin/raw: {t_old:.2f}s]")
    print(f"    FNAL/MILC22 choice (0.7452) + eta_EW=1.009: |Vcs|={vcs_fm_ew:.4f}+/-{evcs_fm_noq:.4f}(exp+lat)+/-{0.010*vcs_fm_ew:.4f}(1% QED) | vs Ds(0.991(7)): {t_fm_noq:.2f}s (no LD-QED), {t_fm_q:.2f}s (+1% LD-QED)")
    print(f"    NDR eta_EW=1.0068 (2511.22383): FLAG24 |Vcs|={vcs_flag_ndr:.4f} ({t_flag_ndr_noq:.2f}s / {t_flag_ndr_q:.2f}s) | FNAL/MILC22 |Vcs|={vcs_fm_ndr:.4f} ({t_fm_ndr_noq:.2f}s / {t_fm_ndr_q:.2f}s)")
    assert t_noq > 4.0 and 2.5 < t_q < 2.8 and t_fm_noq > 4.2 and 2.7 < t_fm_q < 3.0

    # Cluster 3: Indirect |Vcb| (without B->Xc/D*lnu) vs direct
    for lset in ('FLAG24', 'CKMfitterS25'):
        fn_nv, _, _, *_ = build_model(alpha_upd, lattice_set=lset, drop_obs='Vcb_B')
        r_nv = solve_fit(fn_nv, a1['x'])
        cov_nv = num_hess_cov(fn_nv, r_nv.x)
        vcb_ind = abs(ckm_matrix(*r_nv.x[:4])[1, 2])
        J_vcb = np.array([2.0 * r_nv.x[1] * r_nv.x[0], r_nv.x[0]**2])
        evcb_ind = float(math.sqrt(J_vcb @ cov_nv[:2, :2] @ J_vcb))
        z_inc = (vcb_ind * 1e3 - 42.32) / math.hypot(evcb_ind * 1e3, 0.30)
        z_exc = (vcb_ind * 1e3 - 39.50) / math.hypot(evcb_ind * 1e3, 0.50)
        z_cms = (vcb_ind * 1e3 - 45.9) / math.hypot(evcb_ind * 1e3, 9.0)
        print(f"  Cluster 3 Indirect |Vcb| ({lset:<12}): ({vcb_ind*1e3:.2f}+/-{evcb_ind*1e3:.2f})e-3 | vs Fael26 incl {z_inc:+.2f}s, vs PDG excl {z_exc:+.2f}s, vs CMS W->cb {z_cms:+.2f}s")

    # Cluster 5: B+ -> K+ nu nubar
    br_bkn = predict_B_Knunu(a1['V'])
    ebr_bkn = math.hypot(0.055 * br_bkn, 2.0 * (a1['errs'][1] / a1['x'][1]) * br_bkn)
    z_b2 = (2.3e-5 - br_bkn) / math.hypot(0.7e-5, ebr_bkn)
    z_wa = (1.3e-5 - br_bkn) / math.hypot(0.4e-5, ebr_bkn)
    print(f"  Cluster 5 B+->K+nunu SM(A1)=({br_bkn*1e6:.2f}+/-{ebr_bkn*1e6:.2f})e-6 | vs Belle II {z_b2:+.2f}s, vs World Avg {z_wa:+.2f}s")
    return {'loo_pulls': loo_pulls, 'rfit_a1': res_rf, 'rfit_sens': rfit_sens}


# =============================================================================
# SECTION 6: SUITE 4 & 5 — PILLARS D & C (DELTA F=2, MFV, SCALES, NON-UNITARITY, VLQ)
# =============================================================================
def run_suite_4_pillar_d(alpha_upd, a1):
    print("\n" + "=" * 78)
    print("SUITE 4 (PILLAR D): SIMULTANEOUS DELTA F=2, MFV, SCALES & RARE-FCNC NP BOUNDS")
    print("=" * 78)

    def run_df2_fit(vcb_mode='PDG_scaled', lattice_set='FLAG24'):
        _, nu_mean, nu_sig, _, _, rho_bb = get_nuisance_spec(lattice_set, True)
        kmu2_val = 0.27599 if lattice_set == 'FLAG24' else 0.27679
        kmu2_err = 0.00041 if lattice_set == 'FLAG24' else 0.00034

        def chi2_df2(x):
            lam, A, rhobar, etabar = x[:4]
            C_Bd, phi_Bd_d, C_Bs, phi_Bs_d, C_eps = x[4:9]
            nu = x[9:]
            if lam <= 0.15 or lam >= 0.30 or A <= 0.5 or A >= 1.2 or C_Bd <= 0.2 or C_Bs <= 0.2 or C_eps <= 0.2:
                return 1e10
            V = ckm_matrix(lam, A, rhobar, etabar)
            alpha_p, beta_p, gamma_p, beta_s_p = ckm_angles_deg(V)
            phi_Bd = math.radians(phi_Bd_d)
            phi_Bs = math.radians(phi_Bs_d)

            c2 = 0.0
            for i in range(len(nu)):
                if i in (6, 7):
                    continue
                c2 += ((nu[i] - nu_mean[i]) / nu_sig[i])**2
            d6 = (nu[6] - nu_mean[6]) / nu_sig[6]
            d7 = (nu[7] - nu_mean[7]) / nu_sig[7]
            c2 += (d6**2 + d7**2 - 2.0 * rho_bb * d6 * d7) / (1.0 - rho_bb**2)

            # Tree observables (unaffected by Delta F=2 NP)
            c2 += ((abs(V[0, 0]) - 0.9739) / 0.0006)**2
            c2 += ((abs(V[0, 0]) - 0.97403) / 0.00042)**2
            c2 += ((abs(V[0, 0]) - 0.97346) / 0.00283)**2
            c2 += ((abs(V[0, 1]) * nu[0] - 0.21656) / 0.00035)**2
            c2 += (((abs(V[0, 1]) / abs(V[0, 0])) * nu[1] - kmu2_val) / kmu2_err)**2
            c2 += ((nu[4] * nu[2] * abs(V[1, 1]) - 0.7183) / 0.0016)**2
            c2 += ((nu[5] * nu[3] * abs(V[1, 0]) - 0.1425) / 0.0006)**2
            c2 += ((abs(V[1, 1]) - 0.991) / 0.007)**2
            c2 += ((abs(V[1, 0]) - 0.2223) / 0.0030)**2
            c2 += ((abs(V[1, 0]) - 0.230) / 0.011)**2
            if vcb_mode == 'PDG_scaled':
                c2 += ((abs(V[1, 2]) - 0.0407) / 0.0013)**2
            elif vcb_mode == 'Incl2026':
                c2 += ((abs(V[1, 2]) - 0.04232) / 0.00030)**2
            elif vcb_mode == 'Excl2026':
                c2 += ((abs(V[1, 2]) - 0.03950) / 0.00050)**2
            c2 += asym_res(abs(V[1, 2]), 0.050, 0.011, 0.014)**2
            c2 += asym_res(abs(V[1, 2]), 0.0459, 0.0078, 0.0090)**2
            c2 += ((abs(V[0, 2]) - 0.00389) / 0.00016)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0790) / 0.0057)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0861) / 0.0068)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0779) / 0.0102)**2
            c2 += ((predict_B_taunu(V, nu[9]) - 1.09e-4) / 0.18e-4)**2
            c2 += ((abs(V[2, 2]) - 1.002) / 0.024)**2
            c2 += asym_res(gamma_p, 63.2, 2.3, 2.2)**2
            c2 += asym_res(gamma_p, 78.6, 7.2, 7.3)**2

            # Delta F=2 modified observables + A_SL^{d,s} (PDG 2026 Ch. 74 Eqs. 74.27-28)
            c2 += ((math.sin(2.0 * (math.radians(beta_p) + phi_Bd)) - 0.710) / 0.011)**2
            c2 += ((math.cos(2.0 * (math.radians(beta_p) + phi_Bd)) - 0.91) / 0.25)**2
            c2 += asym_res(alpha_p - phi_Bd_d, alpha_upd[0], alpha_upd[1], alpha_upd[2])**2
            c2 += ((-2.0 * beta_s_p + 2.0 * phi_Bs - (-0.053)) / 0.013)**2
            c2 += ((C_Bd * predict_dmq(V, 'd', nu[7], nu[15], nu[17]) - 0.5068) / 0.0019)**2
            c2 += ((C_Bs * predict_dmq(V, 's', nu[6], nu[15], nu[17]) - 17.766) / 0.006)**2
            c2 += ((C_eps * predict_epsK(V, nu[10], nu[11], nu[12], nu[15], nu[16], nu[13], nu[14]) - 2.228e-3) / 0.011e-3)**2
            asld_p = (0.004242 / C_Bd) * math.sin(-0.1227 + 2.0 * phi_Bd)
            asls_p = (0.004390 / C_Bs) * math.sin(+0.00517 + 2.0 * phi_Bs)
            dd = (asld_p - (-0.0021)) / 0.0017
            ds = (asls_p - (-0.0006)) / 0.0028
            c2 += (dd**2 + ds**2 - 2.0 * (-0.054) * dd * ds) / (1.0 - 0.054**2)

            # Delta F=1 loops (SM)
            br_bsmu = predict_Bs_mumu(V, nu[8] * 1e3)
            c2 += ((br_bsmu - 3.34e-9) / math.hypot(0.27e-9, 0.0172 * br_bsmu))**2
            c2 += asym_res(predict_K_pinunu(V, Xt=nu[19], Pc0=nu[18]), 9.6e-11, 1.9e-11, 1.8e-11)**2
            return c2

        x0 = np.concatenate([[0.2245, 0.835, 0.160, 0.350, 1.0, 0.0, 1.0, 0.0, 1.0], nu_mean])
        r = solve_fit(chi2_df2, x0)
        cov = num_hess_cov(chi2_df2, r.x)
        errs = np.sqrt(np.maximum(np.diag(cov), 0.0))
        r_sm = solve_fit(lambda y: chi2_df2(np.concatenate([y[:4], [1.0, 0.0, 1.0, 0.0, 1.0], y[4:]])),
                         np.concatenate([r.x[:4], r.x[9:]]))
        dsm = max(0.0, r_sm.fun - r.fun)
        psm = float(chi2_dist.sf(dsm, 5))
        return r, errs, cov, dsm, psm

    df2_summary = {}
    for key, lbl, kw in [
        ('D1', "D1. Generic Delta F=2 (Conservative, FLAG24)",       dict(vcb_mode='PDG_scaled', lattice_set='FLAG24')),
        ('D2', "D2. Generic Delta F=2 (Incl |Vcb|=42.32, FLAG24)",   dict(vcb_mode='Incl2026',   lattice_set='FLAG24')),
        ('D3', "D3. Generic Delta F=2 (Excl |Vcb|=39.50, FLAG24)",   dict(vcb_mode='Excl2026',   lattice_set='FLAG24')),
        ('D4', "D4. Generic Delta F=2 (Conservative, CKMfitter lat)", dict(vcb_mode='PDG_scaled', lattice_set='CKMfitterS25')),
    ]:
        r, errs, cov, dsm, psm = run_df2_fit(**kw)
        rng = np.random.default_rng(42)
        draws = rng.multivariate_normal(r.x[4:9], cov[4:9, 4:9], size=50000)
        Dd = draws[:, 0] * np.exp(2j * np.radians(draws[:, 1]))
        Ds = draws[:, 2] * np.exp(2j * np.radians(draws[:, 3]))
        hd95 = float(np.quantile(np.abs(Dd - 1.0), 0.95))
        hs95 = float(np.quantile(np.abs(Ds - 1.0), 0.95))
        hk95 = float(np.quantile(np.abs(draws[:, 4] - 1.0), 0.95))
        df2_summary[key] = {'x': r.x, 'errs': errs, 'dsm': dsm, 'psm': psm, 'hd95': hd95, 'hs95': hs95, 'hk95': hk95}
        print(f"  [{lbl}] dchi2(SM,5dof)={dsm:.2f} (p={psm:.4f}, {norm.isf(psm/2):.2f}s)")
        print(f"    C_Bd={r.x[4]:.3f}({errs[4]*1e3:.0f}), phi_Bd={r.x[5]:+.2f}({errs[5]*1e2:.0f})deg, "
              f"C_Bs={r.x[6]:.3f}({errs[6]*1e3:.0f}), phi_Bs={r.x[7]:+.2f}({errs[7]*1e2:.0f})deg, C_epsK={r.x[8]:.3f}({errs[8]*1e3:.0f})")
        print(f"    95% CL: |Delta_d-1|<{hd95:.3f}, |Delta_s-1|<{hs95:.3f}, |C_epsK-1|<{hk95:.3f} | "
              f"Re(Dd)={Dd.real.mean():.3f}({Dd.real.std():.3f}), Im(Dd)={Dd.imag.mean():+.3f}({Dd.imag.std():.3f}), "
              f"Re(Ds)={Ds.real.mean():.3f}({Ds.real.std():.3f}), Im(Ds)={Ds.imag.mean():+.3f}({Ds.imag.std():.3f})")
    assert df2_summary['D1']['psm'] > 0.50
    assert norm.isf(df2_summary['D3']['psm'] / 2.0) > 2.5

    # MFV Delta F=2 Fit
    print("\n[D-MFV. Minimal Flavour Violation Delta F=2 Fit: S_0(x_t) -> S_0(x_t)*(1 + delta_MFV)]")
    def run_mfv_fit(vcb_mode='PDG_scaled', lattice_set='FLAG24'):
        _, nu_mean, nu_sig, _, _, rho_bb = get_nuisance_spec(lattice_set, True)
        kmu2_val = 0.27599 if lattice_set == 'FLAG24' else 0.27679
        kmu2_err = 0.00041 if lattice_set == 'FLAG24' else 0.00034

        def chi2_mfv(x):
            lam, A, rhobar, etabar, dmfv = x[:5]
            nu = x[5:]
            if lam <= 0.15 or lam >= 0.30 or A <= 0.5 or A >= 1.2 or dmfv <= -0.8:
                return 1e10
            V = ckm_matrix(lam, A, rhobar, etabar)
            alpha_p, beta_p, gamma_p, beta_s_p = ckm_angles_deg(V)
            c2 = 0.0
            for i in range(len(nu)):
                if i in (6, 7):
                    continue
                c2 += ((nu[i] - nu_mean[i]) / nu_sig[i])**2
            d6 = (nu[6] - nu_mean[6]) / nu_sig[6]
            d7 = (nu[7] - nu_mean[7]) / nu_sig[7]
            c2 += (d6**2 + d7**2 - 2.0 * rho_bb * d6 * d7) / (1.0 - rho_bb**2)
            c2 += ((abs(V[0, 0]) - 0.9739) / 0.0006)**2 + ((abs(V[0, 0]) - 0.97403) / 0.00042)**2 + ((abs(V[0, 0]) - 0.97346) / 0.00283)**2
            c2 += ((abs(V[0, 1]) * nu[0] - 0.21656) / 0.00035)**2 + (((abs(V[0, 1]) / abs(V[0, 0])) * nu[1] - kmu2_val) / kmu2_err)**2
            c2 += ((nu[4] * nu[2] * abs(V[1, 1]) - 0.7183) / 0.0016)**2 + ((nu[5] * nu[3] * abs(V[1, 0]) - 0.1425) / 0.0006)**2
            c2 += ((abs(V[1, 1]) - 0.991) / 0.007)**2 + ((abs(V[1, 0]) - 0.2223) / 0.0030)**2 + ((abs(V[1, 0]) - 0.230) / 0.011)**2
            if vcb_mode == 'PDG_scaled':
                c2 += ((abs(V[1, 2]) - 0.0407) / 0.0013)**2
            elif vcb_mode == 'Incl2026':
                c2 += ((abs(V[1, 2]) - 0.04232) / 0.00030)**2
            elif vcb_mode == 'Excl2026':
                c2 += ((abs(V[1, 2]) - 0.03950) / 0.00050)**2
            c2 += asym_res(abs(V[1, 2]), 0.050, 0.011, 0.014)**2 + asym_res(abs(V[1, 2]), 0.0459, 0.0078, 0.0090)**2
            c2 += ((abs(V[0, 2]) - 0.00389) / 0.00016)**2 + ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0790) / 0.0057)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0861) / 0.0068)**2 + ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0779) / 0.0102)**2
            c2 += ((predict_B_taunu(V, nu[9]) - 1.09e-4) / 0.18e-4)**2 + ((abs(V[2, 2]) - 1.002) / 0.024)**2
            c2 += asym_res(gamma_p, 63.2, 2.3, 2.2)**2 + asym_res(gamma_p, 78.6, 7.2, 7.3)**2
            c2 += ((math.sin(2.0 * math.radians(beta_p)) - 0.710) / 0.011)**2 + ((math.cos(2.0 * math.radians(beta_p)) - 0.91) / 0.25)**2
            c2 += asym_res(alpha_p, alpha_upd[0], alpha_upd[1], alpha_upd[2])**2 + ((-2.0 * beta_s_p - (-0.053)) / 0.013)**2
            c2 += (((1.0 + dmfv) * predict_dmq(V, 'd', nu[7], nu[15], nu[17]) - 0.5068) / 0.0019)**2
            c2 += (((1.0 + dmfv) * predict_dmq(V, 's', nu[6], nu[15], nu[17]) - 17.766) / 0.006)**2
            c2 += ((predict_epsK(V, nu[10], nu[11], nu[12], nu[15], nu[16], nu[13], nu[14], delta_mfv=dmfv) - 2.228e-3) / 0.011e-3)**2
            br_bsmu = predict_Bs_mumu(V, nu[8] * 1e3)
            c2 += ((br_bsmu - 3.34e-9) / math.hypot(0.27e-9, 0.0172 * br_bsmu))**2
            c2 += asym_res(predict_K_pinunu(V, Xt=nu[19], Pc0=nu[18]), 9.6e-11, 1.9e-11, 1.8e-11)**2
            return c2

        x0 = np.concatenate([[0.2245, 0.835, 0.156, 0.353, 0.0], nu_mean])
        r = solve_fit(chi2_mfv, x0)
        cov = num_hess_cov(chi2_mfv, r.x)
        return float(r.x[4]), float(math.sqrt(cov[4, 4]))

    mfv_res = {}
    for key, lbl, kw in [
        ('Cons', "MFV Conservative (PDG Vcb, FLAG24)", dict(vcb_mode='PDG_scaled', lattice_set='FLAG24')),
        ('Incl', "MFV Inclusive Vcb (42.32, FLAG24)",  dict(vcb_mode='Incl2026',   lattice_set='FLAG24')),
        ('Excl', "MFV Exclusive Vcb (39.50, FLAG24)",  dict(vcb_mode='Excl2026',   lattice_set='FLAG24')),
        ('CKM',  "MFV Conservative (CKMfitter lat)",   dict(vcb_mode='PDG_scaled', lattice_set='CKMfitterS25')),
    ]:
        dm, edm = run_mfv_fit(**kw)
        mfv_res[key] = (dm, edm)
        print(f"  {lbl:<40}: delta_MFV = {dm:+.4f} +/- {edm:.4f} ({dm/edm:+.2f}s) | 95% CL: [{dm-1.96*edm:+.4f}, {dm+1.96*edm:+.4f}]")
    assert mfv_res['Excl'][0] / mfv_res['Excl'][1] > 3.0

    # Effective New Physics Scale Lower Bounds Lambda_NP (95% CL)
    # Convention: L_NP = (z_ij / Lambda^2) (qbar_Li gamma_mu q_Lj)^2, RGI RG factors eta_VLL matching UTfit/Altmannshofer-Stangl
    print("\n[D-Scales. Effective New Physics Scale Lower Bounds Lambda_NP (95% CL)]")
    V_a1 = a1['V']
    S0_t = S0((162.80 / MW)**2)
    C_SM_base = (GF**2 * MW**2 * S0_t) / (4.0 * math.pi**2)
    eta_VLL_B, eta_VLL_K, eta_VLL_D, eta_VLL_MFV = 0.79, 0.74, 0.78, 0.84
    Im_C_K_SM = (3.0 * math.sqrt(2.0) * DM_K * 2.228e-3) / (0.94 * (0.1557**2) * M_K0 * 0.7627)
    C_Bd_RGI_SM = 0.5510 * C_SM_base * (abs(V_a1[2, 0] * V_a1[2, 2])**2)
    C_Bs_RGI_SM = 0.5510 * C_SM_base * (abs(V_a1[2, 1] * V_a1[2, 2])**2)
    gamma_D = HBAR_GEV_PS / TAU_D0
    C_D_RGI_lim = (0.5 * 0.00407 * gamma_D) / ((1.0 / 3.0) * (0.2126**2) * M_D0 * 0.75)

    d1, d2 = df2_summary['D1'], df2_summary['D2']
    dmfv_95 = max(abs(mfv_res['Cons'][0] - 1.96 * mfv_res['Cons'][1]), abs(mfv_res['Cons'][0] + 1.96 * mfv_res['Cons'][1]))
    lam_K_d1 = math.sqrt(eta_VLL_K / (Im_C_K_SM * d1['hk95'])) / 1e3
    lam_K_d2 = math.sqrt(eta_VLL_K / (Im_C_K_SM * d2['hk95'])) / 1e3
    lam_Bd_d1 = math.sqrt(eta_VLL_B / (C_Bd_RGI_SM * d1['hd95'])) / 1e3
    lam_Bs_d1 = math.sqrt(eta_VLL_B / (C_Bs_RGI_SM * d1['hs95'])) / 1e3
    lam_D_1x = math.sqrt(eta_VLL_D / C_D_RGI_lim) / 1e3
    lam_D_2x = math.sqrt(eta_VLL_D / (2.0 * C_D_RGI_lim)) / 1e3
    lam_MFV_tree = math.sqrt(eta_VLL_MFV / (0.5510 * C_SM_base * dmfv_95)) / 1e3
    lam_MFV_loop = lam_MFV_tree / (4.0 * math.pi)
    print(f"  K0-K0bar CPV (|Im z_sd|=1): Lambda_NP > {lam_K_d1:,.0f} TeV (D1) / > {lam_K_d2:,.0f} TeV (D2 incl |Vcb|)")
    print(f"  D0-D0bar     (|z_uc|=1):    Lambda_NP > {lam_D_1x:,.0f} TeV (<= x_D) / > {lam_D_2x:,.0f} TeV (<= 2 x_D)")
    print(f"  Bd-Bdbar     (|z_bd|=1):    Lambda_NP > {lam_Bd_d1:,.0f} TeV (D1)")
    print(f"  Bs-Bsbar     (|z_bs|=1):    Lambda_NP > {lam_Bs_d1:,.0f} TeV (D1)")
    print(f"  MFV (tree / 1-loop 4pi):    Lambda_MFV > {lam_MFV_tree:.2f} TeV (tree) / > {lam_MFV_loop:.2f} TeV (1-loop)")
    assert lam_K_d1 > 3.0e4 and lam_Bd_d1 > 1.4e3 and lam_Bs_d1 > 300.0 and lam_MFV_tree > 12.0

    # Rare-FCNC Wilson coefficient shifts (Late-2026 Baseline A1)
    print("\n[D-Rare. Rare-FCNC Wilson Coefficient Shifts (Late-2026 Baseline A1)]")
    br_bsmu_sm = predict_Bs_mumu(V_a1, 230.3)
    C10_SM = -4.19
    r_bsmu = 3.34e-9 / br_bsmu_sm
    er_bsmu = math.hypot(0.27e-9, 0.035 * br_bsmu_sm) / br_bsmu_sm
    sq_bsmu = math.sqrt(r_bsmu)
    dC10 = (sq_bsmu - 1.0) * C10_SM
    edC10 = (0.5 * er_bsmu / sq_bsmu) * abs(C10_SM)
    print(f"  Bs->mumu (SM={br_bsmu_sm*1e9:.3f}e-9): dC_10 = {dC10:+.2f} +/- {edC10:.2f} (95% CL: [{dC10-1.96*edC10:+.2f}, {dC10+1.96*edC10:+.2f}])")

    dx_grid = np.linspace(-1.0, 1.0, 4001)
    c2_dx = np.array([asym_res(predict_K_pinunu(V_a1, Xt=1.481 + dx), 9.6e-11, 1.9e-11, 1.8e-11)**2 for dx in dx_grid])
    c2_dx -= c2_dx.min()
    dx_best = float(dx_grid[np.argmin(c2_dx)])
    in1_dx, in2_dx = dx_grid[c2_dx <= 1.0], dx_grid[c2_dx <= 3.841]
    print(f"  K+->pi+nunu (NA62 2026): dX_t = {dx_best:+.3f} +{in1_dx[-1]-dx_best:.3f}/-{dx_best-in1_dx[0]:.3f} (95% CL: [{in2_dx[0]:+.3f}, {in2_dx[-1]:+.3f}])")

    CLnu_SM = -6.35
    sd_sm = 4.97e-6 * (abs(V_a1[2, 2] * V_a1[2, 1]) / 0.04185)**2
    ld_sm = 0.609e-6 * (abs(V_a1[0, 2]) / 0.00370)**2
    dc_grid = np.linspace(-15.0, 6.0, 4201)
    for nm, br_obs, br_err in [("Belle II (2.3(7)e-5)", 2.3e-5, 0.7e-5), ("World Avg (1.3(4)e-5)", 1.3e-5, 0.4e-5)]:
        br_dc = sd_sm * (1.0 + dc_grid / CLnu_SM)**2 + ld_sm
        c2_dc = ((br_dc - br_obs) / np.hypot(br_err, 0.065 * br_dc))**2
        c2_dc -= c2_dc.min()
        dc_best = float(dc_grid[np.argmin(c2_dc)])
        i1, i2 = dc_grid[c2_dc <= 1.0], dc_grid[c2_dc <= 3.841]
        print(f"  B+->K+nunu [{nm:<21}]: dC_L^nu = {dc_best:+.2f} +{i1[-1]-dc_best:.2f}/-{dc_best-i1[0]:.2f} (95% CL: [{i2[0]:+.2f}, {i2[-1]:+.2f}])")

    return {'df2': df2_summary, 'mfv': mfv_res}


def run_suite_5_pillar_c(alpha_upd, a1, d_out):
    print("\n" + "=" * 78)
    print("SUITE 5 (PILLAR C): NON-UNITARITY, b-COLUMN RESCALING & VLQ SINGLET BOUNDS")
    print("=" * 78)
    V_a1 = a1['V']

    def delta_row(vals, errs):
        vals, errs = np.asarray(vals), np.asarray(errs)
        d = float(np.sum(vals**2) - 1.0)
        s = float(2.0 * np.sqrt(np.sum((vals * errs)**2)))
        return d, s, d / s

    # --- C1: Model-independent row & column unitarity deviations ---
    print("\n[C1. Model-Independent Row & Column Unitarity Deviations (Late-2026)]")
    vub, evub = 0.00389, 0.00016
    vcb_pdg, evcb_pdg = 0.0407, 0.0013
    vus_kl3 = 0.21656 / 0.9698
    evus_kl3 = vus_kl3 * math.hypot(0.00035 / 0.21656, 0.0017 / 0.9698)
    R_kmu2 = 0.27599 / 1.1934
    eR_kmu2 = R_kmu2 * math.hypot(0.00041 / 0.27599, 0.0019 / 1.1934)
    vus_pdg, evus_pdg = 0.22431, 0.00085

    for unm, uv, ue in [
        ("EFT26 (0.97390(60))",     0.97390, 0.00060),
        ("PDG26 (0.97367(32))",     0.97367, 0.00032),
        ("Wu26 EM (0.97305(80))",   0.97305, 0.00080),
        ("Neutron (0.97403(42))",   0.97403, 0.00042),
    ]:
        d_kl3, s_kl3, z_kl3 = delta_row([uv, vus_kl3, vub], [ue, evus_kl3, evub])
        d_km2 = uv**2 * (1.0 + R_kmu2**2) + vub**2 - 1.0
        s_km2 = math.hypot(2.0 * uv * (1.0 + R_kmu2**2) * ue, 2.0 * uv**2 * R_kmu2 * eR_kmu2)
        d_pdg, s_pdg, z_pdg = delta_row([uv, vus_pdg, vub], [ue, evus_pdg, evub])
        print(f"  Row 1 {unm:<24}: +Kl3 {d_kl3:+.5f}({s_kl3*1e5:.0f}) [{z_kl3:+.2f}s] | +Kmu2 {d_km2:+.5f}({s_km2*1e5:.0f}) [{d_km2/s_km2:+.2f}s] | +PDG {d_pdg:+.5f}({s_pdg*1e5:.0f}) [{z_pdg:+.2f}s]")

    vcs_sl_ew = 0.7183 / (1.009 * 0.7430)
    evcs_sl_noq = vcs_sl_ew * math.hypot(0.0016 / 0.7183, 0.0027 / 0.7430)
    evcs_sl_q = math.hypot(evcs_sl_noq, 0.010 * vcs_sl_ew)
    vcd_sl_ew = 0.1425 / (1.009 * 0.6296)
    evcd_sl_noq = vcd_sl_ew * math.hypot(0.0006 / 0.1425, 0.0050 / 0.6296)
    evcd_sl_q = math.hypot(evcd_sl_noq, 0.010 * vcd_sl_ew)
    vcs_lep, evcs_lep = 0.991, 0.007
    vcd_lep, evcd_lep = 0.2223, 0.0030
    w1, w2 = 1.0 / evcs_sl_q**2, 1.0 / evcs_lep**2
    vcs_comb = (vcs_sl_ew * w1 + vcs_lep * w2) / (w1 + w2)
    evcs_comb_raw = 1.0 / math.sqrt(w1 + w2)
    S_cs = math.sqrt(((vcs_sl_ew - vcs_comb) / evcs_sl_q)**2 + ((vcs_lep - vcs_comb) / evcs_lep)**2)
    evcs_comb_pdg = evcs_comb_raw * max(1.0, S_cs)
    wc1, wc2 = 1.0 / evcd_sl_q**2, 1.0 / evcd_lep**2
    vcd_comb = (vcd_sl_ew * wc1 + vcd_lep * wc2) / (wc1 + wc2)
    evcd_comb = 1.0 / math.sqrt(wc1 + wc2)

    for lbl, vcd_, evcd_, vcs_, evcs_ in [
        ("Row 2 SL (FLAG24 + eta_EW + 1% LD-QED)",   vcd_sl_ew, evcd_sl_q,   vcs_sl_ew, evcs_sl_q),
        ("Row 2 SL (FLAG24 + eta_EW, NO LD-QED)",    vcd_sl_ew, evcd_sl_noq, vcs_sl_ew, evcs_sl_noq),
        ("Row 2 SL (FNAL/MILC22 + eta_EW + 1% QED)", 0.1425/(1.009*0.6300), math.hypot((0.1425/(1.009*0.6300))*math.hypot(0.0006/0.1425, 0.0051/0.6300), 0.010*(0.1425/(1.009*0.6300))), 0.7183/(1.009*0.7452), math.hypot((0.7183/(1.009*0.7452))*math.hypot(0.0016/0.7183, 0.0031/0.7452), 0.010*(0.7183/(1.009*0.7452)))),
        ("Row 2 SL (FNAL/MILC22 + eta_EW, NO QED)",  0.1425/(1.009*0.6300), (0.1425/(1.009*0.6300))*math.hypot(0.0006/0.1425, 0.0051/0.6300), 0.7183/(1.009*0.7452), (0.7183/(1.009*0.7452))*math.hypot(0.0016/0.7183, 0.0031/0.7452)),
        ("Row 2 Leptonic (Kitahara QED Ds + D+)",    vcd_lep,   evcd_lep,    vcs_lep,   evcs_lep),
        (f"Row 2 Combined (PDG S={S_cs:.2f})",       vcd_comb,  evcd_comb,   vcs_comb,  evcs_comb_pdg),
    ]:
        d2, s2, z2 = delta_row([vcd_, vcs_, vcb_pdg], [evcd_, evcs_, evcb_pdg])
        print(f"  {lbl:<44}: Delta_2 = {d2:+.4f} +/- {s2:.4f} ({z2:+.2f}s)")

    vtd_fit, vts_fit = abs(V_a1[2, 0]), abs(V_a1[2, 1])
    for lbl, vals, errs in [
        ("Col 1 (d, EFT26 Vud + comb Vcd + Vtd)", [0.97390, vcd_comb, vtd_fit], [0.00060, evcd_comb, 0.00018]),
        ("Col 1 (d, PDG26 Vud + comb Vcd + Vtd)", [0.97367, vcd_comb, vtd_fit], [0.00032, evcd_comb, 0.00018]),
        ("Col 2 (s, PDG Vus + S-scaled Vcs)",     [vus_pdg, vcs_comb, vts_fit], [evus_pdg, evcs_comb_pdg, 0.00050]),
        ("Col 3 (b, single-top Vtb)",             [vub, vcb_pdg, 1.002],        [evub, evcb_pdg, 0.024]),
    ]:
        dc, sc, zc = delta_row(vals, errs)
        print(f"  {lbl:<40}: Delta_col = {dc:+.5f} +/- {sc:.5f} ({zc:+.2f}s)")

    # --- C2: Uniform b-column rescaling (V_ib -> a V_ib), sharpening Dery July 2026 (2607.13136) ---
    print("\n[C2. Uniform b-Column Rescaling (1 - a) — Sharpening Dery July 2026 (arXiv:2607.13136)]")
    def run_bcol(vcb_mode='PDG_scaled', lattice_set='FLAG24', include_Vtb=True):
        _, nu_mean, nu_sig, _, _, rho_bb = get_nuisance_spec(lattice_set, True)
        kmu2_val = 0.27599 if lattice_set == 'FLAG24' else 0.27679
        kmu2_err = 0.00041 if lattice_set == 'FLAG24' else 0.00034

        def chi2_bcol(x):
            lam, A, rhobar, etabar, oma = x[:5]
            a = 1.0 - oma
            nu = x[5:]
            if lam <= 0.15 or lam >= 0.30 or A <= 0.5 or A >= 1.2 or a <= 0.7 or a >= 1.3:
                return 1e10
            V = ckm_matrix(lam, A, rhobar, etabar)
            alpha_p, beta_p, gamma_p, beta_s_p = ckm_angles_deg(V)
            c2 = 0.0
            for i in range(len(nu)):
                if i in (6, 7):
                    continue
                c2 += ((nu[i] - nu_mean[i]) / nu_sig[i])**2
            d6 = (nu[6] - nu_mean[6]) / nu_sig[6]
            d7 = (nu[7] - nu_mean[7]) / nu_sig[7]
            c2 += (d6**2 + d7**2 - 2.0 * rho_bb * d6 * d7) / (1.0 - rho_bb**2)
            c2 += ((abs(V[0, 0]) - 0.9739) / 0.0006)**2 + ((abs(V[0, 0]) - 0.97403) / 0.00042)**2 + ((abs(V[0, 0]) - 0.97346) / 0.00283)**2
            c2 += ((abs(V[0, 1]) * nu[0] - 0.21656) / 0.00035)**2 + (((abs(V[0, 1]) / abs(V[0, 0])) * nu[1] - kmu2_val) / kmu2_err)**2
            c2 += ((nu[4] * nu[2] * abs(V[1, 1]) - 0.7183) / 0.0016)**2 + ((nu[5] * nu[3] * abs(V[1, 0]) - 0.1425) / 0.0006)**2
            c2 += ((abs(V[1, 1]) - 0.991) / 0.007)**2 + ((abs(V[1, 0]) - 0.2223) / 0.0030)**2 + ((abs(V[1, 0]) - 0.230) / 0.011)**2

            vcb_eff, vub_eff, vtb_eff = a * abs(V[1, 2]), a * abs(V[0, 2]), a * abs(V[2, 2])
            if vcb_mode == 'PDG_scaled':
                c2 += ((vcb_eff - 0.0407) / 0.0013)**2
            elif vcb_mode == 'Incl2026':
                c2 += ((vcb_eff - 0.04232) / 0.00030)**2
            elif vcb_mode == 'Excl2026':
                c2 += ((vcb_eff - 0.03950) / 0.00050)**2
            c2 += asym_res(vcb_eff, 0.050, 0.011, 0.014)**2 + asym_res(vcb_eff, 0.0459, 0.0078, 0.0090)**2
            c2 += ((vub_eff - 0.00389) / 0.00016)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0790) / 0.0057)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0861) / 0.0068)**2
            c2 += ((abs(V[0, 2]) / abs(V[1, 2]) - 0.0779) / 0.0102)**2
            c2 += ((a**2 * predict_B_taunu(V, nu[9]) - 1.09e-4) / 0.18e-4)**2
            if include_Vtb:
                c2 += ((vtb_eff - 1.002) / 0.024)**2
            c2 += asym_res(gamma_p, 63.2, 2.3, 2.2)**2 + asym_res(gamma_p, 78.6, 7.2, 7.3)**2
            c2 += ((math.sin(2.0 * math.radians(beta_p)) - 0.710) / 0.011)**2 + ((math.cos(2.0 * math.radians(beta_p)) - 0.91) / 0.25)**2
            c2 += asym_res(alpha_p, alpha_upd[0], alpha_upd[1], alpha_upd[2])**2 + ((-2.0 * beta_s_p - (-0.053)) / 0.013)**2
            c2 += ((a**2 * predict_dmq(V, 'd', nu[7], nu[15], nu[17]) - 0.5068) / 0.0019)**2
            c2 += ((a**2 * predict_dmq(V, 's', nu[6], nu[15], nu[17]) - 17.766) / 0.006)**2
            br_bsmu = a**2 * predict_Bs_mumu(V, nu[8] * 1e3)
            c2 += ((br_bsmu - 3.34e-9) / math.hypot(0.27e-9, 0.0172 * br_bsmu))**2
            # Kaon observables independent of b-column factor a break the blind spot!
            c2 += ((predict_epsK(V, nu[10], nu[11], nu[12], nu[15], nu[16], nu[13], nu[14]) - 2.228e-3) / 0.011e-3)**2
            c2 += asym_res(predict_K_pinunu(V, Xt=nu[19], Pc0=nu[18]), 9.6e-11, 1.9e-11, 1.8e-11)**2
            return c2

        x0 = np.concatenate([[0.2245, 0.838, 0.156, 0.353, 0.0], nu_mean])
        r = solve_fit(chi2_bcol, x0)
        cov = num_hess_cov(chi2_bcol, r.x)
        c2_sm = solve_fit(lambda y: chi2_bcol(np.insert(y, 4, 0.0)), np.delete(r.x, 4)).fun
        return float(r.x[4]), float(math.sqrt(cov[4, 4])), float(max(0.0, c2_sm - r.fun))

    bcol_base = None
    for lbl, kw in [
        ("Conservative Baseline (FLAG24, +Vtb)",   dict(vcb_mode='PDG_scaled', lattice_set='FLAG24', include_Vtb=True)),
        ("Conservative Baseline (FLAG24, no Vtb)", dict(vcb_mode='PDG_scaled', lattice_set='FLAG24', include_Vtb=False)),
        ("Inclusive |Vcb|=42.32 (FLAG24, +Vtb)",   dict(vcb_mode='Incl2026',   lattice_set='FLAG24', include_Vtb=True)),
        ("Exclusive |Vcb|=39.50 (FLAG24, +Vtb)",   dict(vcb_mode='Excl2026',   lattice_set='FLAG24', include_Vtb=True)),
        ("Conservative Baseline (CKM lat, +Vtb)",  dict(vcb_mode='PDG_scaled', lattice_set='CKMfitterS25', include_Vtb=True)),
    ]:
        oma, e_oma, dsm = run_bcol(**kw)
        if bcol_base is None:
            bcol_base = (oma, e_oma)
        lo, hi = oma - 1.96 * e_oma, oma + 1.96 * e_oma
        print(f"  {lbl:<40}: 1-a={oma:+.4f}+/-{e_oma:.4f} | 95% CL [{lo:+.4f}, {hi:+.4f}] (width {hi-lo:.4f}, pull {math.sqrt(dsm):.2f}s)")
    # Strictly sharper than Dery July 2026 arXiv:2607.13136 (width 0.084)
    assert 2.0 * 1.96 * bcol_base[1] < 0.062

    # --- C3: Explicit D- and U-Singlet Vector-Like Quark Bounds (CKM + FCNC + PDG 2026 EWPO) ---
    print("\n[C3. Simultaneous Late-2026 D- and U-Singlet VLQ Bounds (CKM + Z-FCNC + PDG 2026 EWPO)]")
    gLu_SM, gRu_SM = 0.5 - (2.0 / 3.0) * SW2_EFF, -(2.0 / 3.0) * SW2_EFF
    gLd_SM, gRd_SM = -0.5 + (1.0 / 3.0) * SW2_EFF, (1.0 / 3.0) * SW2_EFF
    gLb_SM, gRb_SM = -0.4208, (1.0 / 3.0) * SW2_EFF

    def ewpo_zpole_chi2(dgLu, dgLc, dgLd, dgLs, dgLb, dS=0.0, dT=0.0):
        """PDG 2026 Ch. 10 Tables 10.4, 10.5, 10.8 Z-pole + oblique (S,T) chi2."""
        r_u = ((gLu_SM + dgLu)**2 + gRu_SM**2) / (gLu_SM**2 + gRu_SM**2)
        r_c = ((gLu_SM + dgLc)**2 + gRu_SM**2) / (gLu_SM**2 + gRu_SM**2)
        r_d = ((gLd_SM + dgLd)**2 + gRd_SM**2) / (gLd_SM**2 + gRd_SM**2)
        r_s = ((gLd_SM + dgLs)**2 + gRd_SM**2) / (gLd_SM**2 + gRd_SM**2)
        r_b = ((gLb_SM + dgLb)**2 + gRb_SM**2) / (gLb_SM**2 + gRb_SM**2)
        G_u, G_c, G_d, G_s, G_b = 299.88 * r_u, 299.80 * r_c, 382.82 * r_d, 382.82 * r_s, 375.90 * r_b
        G_had = G_u + G_c + G_d + G_s + G_b
        Rb_p, Rc_p = G_b / G_had, G_c / G_had
        Rl_p = 20.749 * (G_had / 1741.21)
        GZ_p = 2494.5 + (G_had - 1741.21)
        Aq = lambda gL, gR: (gL**2 - gR**2) / (gL**2 + gR**2)
        Ab_p = 0.93475 * (Aq(gLb_SM + dgLb, gRb_SM) / Aq(gLb_SM, gRb_SM))
        Ac_p = 0.6679 * (Aq(gLu_SM + dgLc, gRu_SM) / Aq(gLu_SM, gRu_SM))
        AFBb_p = 0.1031 * (Ab_p / 0.93475)
        AFBc_p = 0.0737 * (Ac_p / 0.6679)
        db, dc = (Rb_p - 0.21629) / 0.00066, (Rc_p - 0.1721) / 0.0030
        c2 = (db**2 + dc**2 - 2.0 * (-0.18) * db * dc) / (1.0 - 0.18**2)
        c2 += ((Rl_p - 20.767) / math.hypot(0.025, 0.006))**2 + ((GZ_p - 2495.5) / math.hypot(2.3, 0.6))**2
        c2 += ((Ab_p - 0.923) / 0.020)**2 + ((AFBb_p - 0.0996) / math.hypot(0.0016, 0.0003))**2
        c2 += ((Ac_p - 0.670) / 0.027)**2 + ((AFBc_p - 0.0707) / math.hypot(0.0035, 0.0002))**2
        ds, dt = (dS - 0.008) / 0.071, (dT - 0.021) / 0.055
        c2 += (ds**2 + dt**2 - 2.0 * 0.92 * ds * dt) / (1.0 - 0.92**2)
        return c2

    def delta_T_U(sL, M_U, is_top=False):
        xU, xt = (M_U / MW)**2, (MT_POLE / MW)**2
        cL2 = 1.0 - sL**2
        pref = 3.0 / (16.0 * math.pi * SW2_MSBAR)
        if not is_top:
            return pref * (sL**4) * xU
        return pref * (sL**2) * (sL**2 * xU - (1.0 + cL2) * xt + 2.0 * cL2 * (xt * xU / (xU - xt)) * math.log(xU / xt))

    def delta_S_U(sL, M_U, is_top=False):
        """Exact 1-loop Lavoura-Silva (PRD 47, 2046 (1993)) Delta S for a top-partner U-singlet."""
        if not is_top:
            return 0.0
        xU, xt = (M_U / MW)**2, (MT_POLE / MW)**2
        cL2 = 1.0 - sL**2
        chi_plus = (
            (5.0 * (xU**2 + xt**2) - 22.0 * xU * xt) / (9.0 * (xU - xt)**2)
            + (3.0 * xU * xt * (xU + xt) - xU**3 - xt**3) / (3.0 * (xU - xt)**3) * math.log(xU / xt)
        )
        return (3.0 / (6.0 * math.pi)) * (sL**2) * (-(1.0 / 3.0) * math.log(xU / xt) - 3.0 * cL2 * chi_plus)

    def delta_T_D(sL, M_D, is_b=False):
        xD, xt = (M_D / MW)**2, (MT_POLE / MW)**2
        pref = 3.0 / (16.0 * math.pi * SW2_MSBAR)
        if not is_b:
            return pref * (sL**4) * xD
        return pref * (sL**2) * (sL**2 * xD - 2.0 * (xt * xD / (xD - xt)) * math.log(xD / xt))

    c2_ewpo_sm = ewpo_zpole_chi2(0, 0, 0, 0, 0, 0, 0)
    print(f"  PDG 2026 Z-pole + (S,T) SM baseline chi2 = {c2_ewpo_sm:.2f} (9 observables)")

    def bound_aligned_singlet(kind, M_VLQ=1500.0, vud_mode='EFT2026'):
        vud_v, vud_e = (0.97390, 0.00060) if vud_mode == 'EFT2026' else (0.97367, 0.00032)
        w_u = 1.0 / vud_e**2 + 1.0 / 0.00042**2 + 1.0 / 0.00283**2
        vud_c = (vud_v / vud_e**2 + 0.97403 / 0.00042**2 + 0.97346 / 0.00283**2) / w_u
        evud_c = 1.0 / math.sqrt(w_u)

        def chi2_of_s2(s2):
            s = math.sqrt(max(0.0, s2))
            c2 = 0.0
            if kind == 'D_d':
                def c2_lam(lam):
                    vud0 = math.sqrt(1.0 - lam**2 - 0.00376**2)
                    vud_eff = math.sqrt(1.0 - s2) * vud0
                    return (((vud_eff - vud_c) / evud_c)**2 + ((lam - vus_kl3) / evus_kl3)**2
                            + ((lam / vud_eff - R_kmu2) / eR_kmu2)**2 + ((math.sqrt(1.0 - s2) * lam - vcd_comb) / evcd_comb)**2)
                c2 += minimize_scalar(c2_lam, bounds=(0.18, 0.27), method='bounded').fun
                c2 += ewpo_zpole_chi2(0, 0, +0.5 * s2, 0, 0, 0.0, delta_T_D(s, M_VLQ, False)) - c2_ewpo_sm
                xD, xD_ref = (M_VLQ / MW)**2, (1150.0 / MW)**2
                xD_lim = 2.8e-4 * math.sqrt(S0(xD_ref) / S0(xD))
                c2 += 3.841 * ((0.974 * 0.2245 * s2) / xD_lim)**4
            elif kind == 'D_s':
                def c2_lam(lam):
                    vud0 = math.sqrt(1.0 - lam**2 - 0.00376**2)
                    vus_eff = math.sqrt(1.0 - s2) * lam
                    return (((vud0 - vud_c) / evud_c)**2 + ((vus_eff - vus_kl3) / evus_kl3)**2
                            + ((vus_eff / vud0 - R_kmu2) / eR_kmu2)**2 + ((math.sqrt(1.0 - s2) * vud0 - vcs_comb) / evcs_comb_pdg)**2)
                c2 += minimize_scalar(c2_lam, bounds=(0.18, 0.27), method='bounded').fun
                c2 += ewpo_zpole_chi2(0, 0, 0, +0.5 * s2, 0, 0.0, delta_T_D(s, M_VLQ, False)) - c2_ewpo_sm
                xD, xD_ref = (M_VLQ / MW)**2, (1150.0 / MW)**2
                xD_lim = 2.8e-4 * math.sqrt(S0(xD_ref) / S0(xD))
                c2 += 3.841 * ((0.2245 * 0.974 * s2) / xD_lim)**4
            elif kind == 'D_b':
                c2 += ewpo_zpole_chi2(0, 0, 0, 0, +0.5 * s2, 0.0, delta_T_D(s, M_VLQ, True)) - c2_ewpo_sm
                oma_s = 1.0 - math.sqrt(1.0 - s2)
                c2 += ((oma_s - bcol_base[0]) / bcol_base[1])**2
            elif kind == 'U_u':
                def c2_lam(lam):
                    vud0 = math.sqrt(1.0 - lam**2 - 0.00376**2)
                    vud_eff, vus_eff = math.sqrt(1.0 - s2) * vud0, math.sqrt(1.0 - s2) * lam
                    return (((vud_eff - vud_c) / evud_c)**2 + ((vus_eff - vus_kl3) / evus_kl3)**2
                            + ((vus_eff / vud_eff - R_kmu2) / eR_kmu2)**2 + ((lam - vcd_comb) / evcd_comb)**2)
                c2 += minimize_scalar(c2_lam, bounds=(0.18, 0.27), method='bounded').fun
                c2 += ewpo_zpole_chi2(-0.5 * s2, 0, 0, 0, 0, 0.0, delta_T_U(s, M_VLQ, False)) - c2_ewpo_sm
                xU = (M_VLQ / MW)**2
                dmk_U = (GF**2 * MW**2 / (6.0 * math.pi**2)) * 0.55 * S0(xU) * M_K0 * (0.1557**2) * 0.7627 * (s2 * 0.974 * 0.2245)**2
                c2 += 3.841 * (dmk_U / DM_K)**2
            elif kind == 'U_c':
                c2 += ((math.sqrt(1.0 - s2) * 0.9735 - vcs_comb) / evcs_comb_pdg)**2
                c2 += ((math.sqrt(1.0 - s2) * 0.2245 - vcd_comb) / evcd_comb)**2
                c2 += ewpo_zpole_chi2(0, -0.5 * s2, 0, 0, 0, 0.0, delta_T_U(s, M_VLQ, False)) - c2_ewpo_sm
                xU = (M_VLQ / MW)**2
                dmk_U = (GF**2 * MW**2 / (6.0 * math.pi**2)) * 0.55 * S0(xU) * M_K0 * (0.1557**2) * 0.7627 * (s2 * 0.974 * 0.2245)**2
                c2 += 3.841 * (dmk_U / DM_K)**2
            elif kind == 'U_t':
                xU, xt = (M_VLQ / MW)**2, (MT_POLE / MW)**2
                dgLb_tU = +(GF * MT_POLE**2 / (8.0 * math.sqrt(2.0) * math.pi**2)) * s2 * (s2 * (xU / xt) + (1.0 - s2) * (math.log(xU / xt) - 1.0))
                c2 += ewpo_zpole_chi2(0, 0, 0, 0, dgLb_tU, delta_S_U(s, M_VLQ, True), delta_T_U(s, M_VLQ, True)) - c2_ewpo_sm
                c2 += ((math.sqrt(1.0 - s2) * 0.9991 - 1.002) / 0.024)**2
                ratio_mix = ((1.0 - s2)**2 * S0(xt) + 2.0 * (1.0 - s2) * s2 * S0_xy(xt, xU) + s2**2 * S0(xU)) / S0(xt)
                # Use exact MFV Delta F=2 uncertainty from Pillar D
                c2 += ((ratio_mix - 1.0 - d_out['mfv']['Cons'][0]) / d_out['mfv']['Cons'][1])**2
            return c2

        grid_s2 = np.linspace(0.0, 0.04, 801)
        vals = np.array([chi2_of_s2(g) for g in grid_s2])
        idx_min = int(np.argmin(vals))
        s2_best, c2_min, c2_0 = float(grid_s2[idx_min]), float(vals[idx_min]), float(vals[0])
        s2_95 = float(grid_s2[-1])
        for k in range(idx_min, len(grid_s2) - 1):
            if vals[k] - c2_min <= 3.841 <= vals[k + 1] - c2_min:
                t = (3.841 - (vals[k] - c2_min)) / max(1e-12, vals[k + 1] - vals[k])
                s2_95 = float(grid_s2[k] + t * (grid_s2[k + 1] - grid_s2[k]))
                break
        return math.sqrt(s2_best), math.sqrt(s2_95), s2_95, c2_0 - c2_min

    print(f"  {'Singlet':<8} {'Vud':<7} {'M[TeV]':>6} {'Best |th|':>10} {'dchi2(SM)':>10} {'95%CL |th|':>11} {'95%CL |th|^2':>13}")
    for kind in ['D_d', 'D_s', 'D_b', 'U_u', 'U_c', 'U_t']:
        for vud_m in (['EFT2026', 'PDG2026'] if kind in ('D_d', 'U_u') else ['EFT2026']):
            for M in ([1500.0, 3000.0] if kind in ('U_u', 'U_t', 'D_b') else [1500.0]):
                sb, s95, s295, dsm = bound_aligned_singlet(kind, M_VLQ=M, vud_mode=vud_m)
                print(f"  {kind:<8} {vud_m:<7} {M/1e3:6.1f} {sb:10.4f} {dsm:10.2f} {s95:11.4f} {s295:13.6f}")

    # --- C3b: Off-diagonal tree-level Z-FCNC bounds & hyperbolic alignment ---
    print("\n[C3b. Off-Diagonal Tree-Level Z-FCNC Bounds & Hyperbolic Alignment (Late-2026)]")
    # Exact tree-level Z-exchange matching (g_Z^2 / M_Z^2 = 4*sqrt(2)*G_F; matching 2603.20047 & 1503.02693):
    K_Z = math.pi * SW2_MSBAR / ALPHA_MZ
    lam_t_a1 = np.conj(V_a1[2, 1]) * V_a1[2, 0]
    lam_c_a1 = np.conj(V_a1[1, 1]) * V_a1[1, 0]
    lam_a1 = abs(V_a1[0, 1])
    kappa_p = 5.173e-11 * (lam_a1 / 0.225)**8 * (1.0 - 0.003)
    Pc_a1 = 0.404 * (lam_a1 / 0.225)**(-4)

    def kpnn_Xsd(reX, imX):
        eff_re = lam_t_a1.real * 1.481 + K_Z * reX
        eff_im = lam_t_a1.imag * 1.481 + K_Z * imX
        return kappa_p * ((eff_im / lam_a1**5)**2 + ((lam_c_a1.real / lam_a1) * Pc_a1 + eff_re / lam_a1**5)**2)

    re_grid = np.linspace(-1.5e-5, 1.5e-5, 6001)
    c2_re = np.array([asym_res(kpnn_Xsd(rx, 0.0), 9.6e-11, 1.9e-11, 1.8e-11)**2 for rx in re_grid])
    ok_re = re_grid[(c2_re - c2_re.min() <= 3.841) & (np.abs(re_grid) < 7.5e-6)]
    im_grid = np.linspace(-1.5e-5, 1.5e-5, 6001)
    c2_im = np.array([asym_res(kpnn_Xsd(0.0, ix), 9.6e-11, 1.9e-11, 1.8e-11)**2 for ix in im_grid])
    ok_im = im_grid[c2_im - c2_im.min() <= 3.841]

    # Exact Pillar D1 95% CL bounds fed into tree-Z eps_K and Delta m_{d,s} bounds (matching 2603.20047)!
    d1 = d_out['df2']['D1']
    c_eps_Z = 0.94 * (GF / (6.0 * DM_K)) * 0.78 * (0.1557**2) * M_K0 * 0.7627
    im_xsd2_lim = d1['hk95'] * 2.228e-3 / c_eps_Z
    xsd_eps_maxph = math.sqrt(im_xsd2_lim)
    # Pure first-row/second-row D-singlet |V_u4| or |V_c4|: X^d_sd = V_ud*V_us * |V_u4|^2 => |V_u4| < sqrt(|X^d_sd|_max / (0.974*0.2245))
    vu4_pure_row = math.sqrt(max(abs(ok_re[0]), abs(ok_re[-1])) / (abs(V_a1[0, 0]) * abs(V_a1[0, 1])))

    br_bsmu_sm = predict_Bs_mumu(V_a1, 230.3)
    vtb_vts = abs(V_a1[2, 2] * V_a1[2, 1])
    vtd_vtb = abs(V_a1[2, 0] * V_a1[2, 2])
    R_smu = 3.34e-9 / br_bsmu_sm
    eR_smu = math.hypot(0.27e-9, 0.035 * br_bsmu_sm) / br_bsmu_sm
    r_lo, r_hi = math.sqrt(max(0.0, R_smu - 1.96 * eR_smu)), math.sqrt(R_smu + 1.96 * eR_smu)
    xsb_fac = (vtb_vts * 0.98) / K_Z
    xsb_lo, xsb_hi = (1.0 - r_hi) * xsb_fac, (1.0 - r_lo) * xsb_fac

    rat_fac_B = (4.0 * math.pi * SW2_MSBAR / (ALPHA_MZ * S0((162.8 / MW)**2))) * (0.80 / 0.5510)
    xdb_95 = vtd_vtb * math.sqrt(d1['hd95'] / rat_fac_B)
    xsb_mix_95 = vtb_vts * math.sqrt(d1['hs95'] / rat_fac_B)

    gamma_D = HBAR_GEV_PS / TAU_D0
    c_xD_Z = (2.0 * GF / (3.0 * math.sqrt(2.0))) * 0.78 * M_D0 * (0.2126**2) * 0.75 / gamma_D
    xuc_1x, xuc_2x = math.sqrt(0.00407 / c_xD_Z), math.sqrt(2.0 * 0.00407 / c_xD_Z)
    v4d_pure_col = math.sqrt(xuc_1x / (abs(V_a1[0, 0]) * abs(V_a1[1, 0])))

    print(f"  NA62 2026 K+->pi+nunu: Re(X^d_sd) in [{ok_re[0]:+.2e}, {ok_re[-1]:+.2e}], Im(X^d_sd) in [{ok_im[0]:+.2e}, {ok_im[-1]:+.2e}]")
    print(f"    -> Pure 1st/2nd-row D-singlet |V_u4|, |V_c4| < {vu4_pure_row:.5f} (vs aligned |th_d|<0.0323!)")
    print(f"  |eps_K| (|C_epsK-1|<{d1['hk95']:.3f}): |Im[(X^d_sd)^2]| < {im_xsd2_lim:.2e} -> max-phase |X^d_sd| < {xsd_eps_maxph:.2e}")
    print(f"  PDG 2026 Bs->mumu: Re(X^d_sb) in [{xsb_lo:+.2e}, {xsb_hi:+.2e}] (|X^d_sb| < {max(abs(xsb_lo), abs(xsb_hi)):.2e})")
    print(f"  Delta m_d (|Dd-1|<{d1['hd95']:.3f}): |X^d_db| < {xdb_95:.2e} | Delta m_s (|Ds-1|<{d1['hs95']:.3f}): |X^d_sb| < {xsb_mix_95:.2e}")
    print(f"  HFLAV 2024 x_D=0.407%: |X^u_uc| = |phi_u phi_c*| < {xuc_1x:.2e} (<=x_D) / < {xuc_2x:.2e} (<=2x_D)")
    print(f"    -> Pure 1st-col U-singlet |V_4d| < {v4d_pure_col:.4f}; if |phi_u|=0.031 -> |phi_c| < {xuc_1x/0.031:.2e} (|Delta_2| < {(xuc_1x/0.031)**2:.2e})")
    assert vu4_pure_row < 0.0035 and xuc_1x < 1.7e-4


# =============================================================================
# MAIN EXECUTION
# =============================================================================
if __name__ == '__main__':
    alpha_res = run_suite_1_benchmarks()
    a_results = run_suite_2_pillar_a(alpha_res['pdg_upd'])
    b_out = run_suite_3_pillar_b(alpha_res, a_results)
    d_out = run_suite_4_pillar_d(alpha_res['pdg_upd'], a_results['A1'])
    run_suite_5_pillar_c(alpha_res['pdg_upd'], a_results['A1'], d_out)
    print("\n" + "=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED (exit 0) in {time.time() - T_START:.2f}s")
    print("=" * 78)
