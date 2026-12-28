#!/usr/bin/env python3
"""
Verification script for PC-000119:
"Is the low inferred value of S_8 a persistent cosmological discrepancy?"

Reproduces all algebraic identities, 2D (ln Omega_m, ln sigma_8) covariance
reconstructions, MCMC benchmark validations, Omega_m-leverage decompositions,
ridge-intersection convergences, physically derived Stage-III weak-lensing
covariance and positive-definite correlation envelope, Pantos & Perivolaropoulos
(2026) audit, LCDM vs w0waCDM cross-diagnostics, multi-epoch/multi-scale
frequentist and exact numerical-quadrature Bayesian model comparisons (including
look-elsewhere mixture, 2D independent prior-width grid, Gaussian/Half-Normal
priors, and physical Omega_DE(z) evolution), and physical Eisenstein-Hu +
Takahashi Halofit + Limber kernel scale-dependent baryonic suppression vs
linear-growth separation bounds.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
import numpy as np
from scipy import stats, optimize, integrate

# ==============================================================================
# 1. EXACT LOG-GAUSSIAN 2D (ln Omega_m, ln sigma_8) ENGINE
# ==============================================================================

def sym_err(ep, em, mode="arith"):
    if mode == "arith":
        return 0.5 * (ep + em)
    if mode == "rms":
        return math.sqrt(0.5 * (ep**2 + em**2))
    raise ValueError(f"Unknown mode: {mode}")


def reconstruct_2d(name, om, om_p, om_m, s8, s8_p, s8_m, S8, S8_p, S8_m,
                   fom_pub=None, fom_type=None, alpha_pub=None, sig_opt_pub=None,
                   mode="arith"):
    """
    Reconstruct the 2D covariance in u = ln(Omega_m / 0.3), v = ln(sigma_8)
    from published 1D marginals (Omega_m, sigma_8, S_8 = sigma_8 * sqrt(Omega_m / 0.3)).

    Exact algebraic identity in log-space (within the bivariate Gaussian model):
      ln S_8 = v + 0.5 u
      => Var(ln S_8) = s_v^2 + 0.25 s_u^2 + Cov(u, v)
      => Cov(u, v)   = s_S^2 - s_v^2 - 0.25 s_u^2
      => alpha*      = -Cov(u, v) / s_u^2
      => Var(v | u)  = s_v^2 (1 - rho^2) = Var(ln Sigma_8*)
    """
    if mode == "lognorm":
        su = 0.5 * math.log((om + om_p) / (om - om_m))
        sv = 0.5 * math.log((s8 + s8_p) / (s8 - s8_m))
        sS = 0.5 * math.log((S8 + S8_p) / (S8 - S8_m))
    else:
        su = sym_err(om_p, om_m, mode) / om
        sv = sym_err(s8_p, s8_m, mode) / s8
        sS = sym_err(S8_p, S8_m, mode) / S8

    S8_calc = s8 * math.sqrt(om / 0.3)
    S8_diff = S8 - S8_calc
    u0 = math.log(om / 0.3)
    v0 = math.log(s8)

    # Marginal skewness diagnostic: max asymmetry ratio across (Om, s8, S8)
    asym = max(
        max(om_p, om_m) / max(min(om_p, om_m), 1e-12),
        max(s8_p, s8_m) / max(min(s8_p, s8_m), 1e-12),
        max(S8_p, S8_m) / max(min(S8_p, S8_m), 1e-12),
    )

    cov_uv = sS**2 - sv**2 - 0.25 * su**2
    rho_raw = cov_uv / (su * sv)
    rho = max(-0.9999, min(0.9999, rho_raw))
    cov_uv = rho * su * sv

    alpha = -cov_uv / (su**2)
    s_opt_log = sv * math.sqrt(max(1.0 - rho**2, 1e-12))
    Sigma_opt = s8 * (om / 0.3)**alpha
    sig_opt = Sigma_opt * s_opt_log

    # Tangent-plane Jacobian Figures of Merit
    det_uv = (su * sv)**2 * (1.0 - rho**2)
    fom_s8_om_tan = 1.0 / (om * s8 * math.sqrt(det_uv))
    fom_S8_om_tan = fom_s8_om_tan / math.sqrt(om / 0.3)

    # Closed-form bivariate log-normal Figures of Merit (includes banana curvature)
    EX = 0.3 * math.exp(u0 + 0.5 * su**2)
    EY = math.exp(v0 + 0.5 * sv**2)
    VX = EX**2 * (math.exp(su**2) - 1.0)
    VY = EY**2 * (math.exp(sv**2) - 1.0)
    CXY = EX * EY * (math.exp(cov_uv) - 1.0)
    fom_s8_om_ln = 1.0 / math.sqrt(max(VX * VY - CXY**2, 1e-30))

    cov_uS = cov_uv + 0.5 * su**2
    ES = math.exp(v0 + 0.5 * u0 + 0.5 * sS**2)
    VS = ES**2 * (math.exp(sS**2) - 1.0)
    CXS = EX * ES * (math.exp(cov_uS) - 1.0)
    fom_S8_om_ln = 1.0 / math.sqrt(max(VX * VS - CXS**2, 1e-30))

    C = np.array([[su**2, cov_uv], [cov_uv, sv**2]], dtype=float)
    mu = np.array([u0, v0], dtype=float)

    # Pre-specified log-Gaussian reconstruction quality gate
    passes_gate = (abs(S8_diff) < 0.010) and (su < 0.16) and (abs(rho_raw) < 0.985)

    return {
        "name": name, "om": om, "s8": s8, "S8": S8,
        "S8_calc": S8_calc, "S8_diff": S8_diff, "asym": asym,
        "su": su, "sv": sv, "sS": sS, "cov_uv": cov_uv,
        "rho": rho, "rho_raw": rho_raw, "alpha": alpha,
        "Sigma_opt": Sigma_opt, "sig_opt": sig_opt, "s_opt_log": s_opt_log,
        "fom_s8_om_tan": fom_s8_om_tan, "fom_S8_om_tan": fom_S8_om_tan,
        "fom_s8_om_ln": fom_s8_om_ln, "fom_S8_om_ln": fom_S8_om_ln,
        "fom_pub": fom_pub, "fom_type": fom_type,
        "alpha_pub": alpha_pub, "sig_opt_pub": sig_opt_pub,
        "mu": mu, "C": C, "passes_gate": passes_gate,
    }


def cond_v_given_u(p, u_ref):
    mu_v = p["mu"][1] - p["alpha"] * (u_ref - p["mu"][0])
    return mu_v, p["s_opt_log"]


def pair_analysis(A, B, om_anchor=0.2975):
    """Exact 2D tension, Schur complement, Omega_m-leverage decomposition, and ridge intersection."""
    dmu = A["mu"] - B["mu"]
    Csum = A["C"] + B["C"]
    chi2_2d = float(dmu @ np.linalg.inv(Csum) @ dmu)
    p_2d = float(stats.chi2.sf(chi2_2d, df=2))
    nsig_2d = float(stats.norm.isf(0.5 * p_2d))

    # Schur complement: chi2_2d = chi2_u + chi2_{v|u}
    du, dv = dmu[0], dmu[1]
    Cuu, Cuv, Cvv = Csum[0, 0], Csum[0, 1], Csum[1, 1]
    chi2_u = du**2 / Cuu
    chi2_v_given_u = (dv - (Cuv / Cuu) * du)**2 / (Cvv - Cuv**2 / Cuu)
    assert abs((chi2_u + chi2_v_given_u) - chi2_2d) < 1e-10

    # Exact algebraic Omega_m-leverage identity at u_ref = ln(om_anchor / 0.3)
    lnS_A = A["mu"][1] + 0.5 * A["mu"][0]
    lnS_B = B["mu"][1] + 0.5 * B["mu"][0]
    dlnS = lnS_A - lnS_B
    z_1d_log = dlnS / math.sqrt(A["sS"]**2 + B["sS"]**2)

    u_ref = math.log(om_anchor / 0.3)
    vA_ref, svA_ref = cond_v_given_u(A, u_ref)
    vB_ref, svB_ref = cond_v_given_u(B, u_ref)
    delta_growth = vA_ref - vB_ref
    lev_A = (0.5 - A["alpha"]) * (A["mu"][0] - u_ref)
    lev_B = -(0.5 - B["alpha"]) * (B["mu"][0] - u_ref)
    assert abs((delta_growth + lev_A + lev_B) - dlnS) < 1e-12
    z_cond_ref = delta_growth / math.sqrt(svA_ref**2 + svB_ref**2)

    # Conditional growth tension at A's own Omega_m mean
    u_A = A["mu"][0]
    vA_atA, svA_atA = cond_v_given_u(A, u_A)
    vB_atA, svB_atA = cond_v_given_u(B, u_A)
    z_cond_A = (vA_atA - vB_atA) / math.sqrt(svA_atA**2 + svB_atA**2)

    # Exact closed-form ridge intersection and uncertainty
    d_alpha = A["alpha"] - B["alpha"]
    lnSigA = A["mu"][1] + A["alpha"] * A["mu"][0]
    lnSigB = B["mu"][1] + B["alpha"] * B["mu"][0]
    u_int = (lnSigA - lnSigB) / d_alpha
    su_int = math.sqrt(A["s_opt_log"]**2 + B["s_opt_log"]**2) / abs(d_alpha)
    om_int = 0.3 * math.exp(u_int)
    sig_om_int = om_int * su_int
    s8_int = math.exp(lnSigA - A["alpha"] * u_int)

    # Joint 2D Gaussian product posterior
    P_j = np.linalg.inv(A["C"]) + np.linalg.inv(B["C"])
    C_j = np.linalg.inv(P_j)
    mu_j = C_j @ (np.linalg.inv(A["C"]) @ A["mu"] + np.linalg.inv(B["C"]) @ B["mu"])
    om_j = 0.3 * math.exp(mu_j[0])
    sig_om_j = om_j * math.sqrt(C_j[0, 0])
    s8_j = math.exp(mu_j[1])
    sig_s8_j = s8_j * math.sqrt(C_j[1, 1])
    S8_j = s8_j * math.sqrt(om_j / 0.3)
    sig_S8_j = S8_j * math.sqrt(C_j[1, 1] + 0.25 * C_j[0, 0] + C_j[0, 1])

    return {
        "chi2_2d": chi2_2d, "p_2d": p_2d, "nsig_2d": nsig_2d,
        "chi2_u": chi2_u, "chi2_v_given_u": chi2_v_given_u,
        "dlnS": dlnS, "z_1d_log": z_1d_log,
        "delta_growth": delta_growth, "lev_A": lev_A, "lev_B": lev_B,
        "z_cond_ref": z_cond_ref, "z_cond_A": z_cond_A,
        "om_int": om_int, "sig_om_int": sig_om_int, "s8_int": s8_int,
        "om_joint": om_j, "sig_om_joint": sig_om_j,
        "s8_joint": s8_j, "sig_s8_joint": sig_s8_j,
        "S8_joint": S8_j, "sig_S8_joint": sig_S8_j,
    }


# ==============================================================================
# 2. PHYSICAL MATTER POWER SPECTRUM (EH98 + TAKAHASHI HALOFIT + O(k^2) BARYONS)
# ==============================================================================

def eisenstein_hu_transfer(k_h, om_m=0.3014, om_b=0.04822, h=0.6832, T_cmb=2.7255):
    """Eisenstein & Hu (1998, ApJ 496, 605) full CDM+baryon transfer function T(k).
    Input k_h in h/Mpc. Returns T(k) normalized to T(0)=1."""
    k = np.asarray(k_h, dtype=float) * h
    om_m_h2 = om_m * h**2
    om_b_h2 = om_b * h**2
    fb = om_b / om_m
    fc = 1.0 - fb
    theta27 = T_cmb / 2.7

    z_eq = 2.50e4 * om_m_h2 * theta27**(-4)
    k_eq = 7.46e-2 * om_m_h2 * theta27**(-2)

    b1 = 0.313 * om_m_h2**(-0.419) * (1.0 + 0.607 * om_m_h2**0.674)
    b2 = 0.238 * om_m_h2**0.223
    z_d = 1291.0 * (om_m_h2**0.251 / (1.0 + 0.659 * om_m_h2**0.828)) * (1.0 + b1 * om_b_h2**b2)

    R_d = 31.5 * om_b_h2 * theta27**(-4) * (1000.0 / z_d)
    R_eq = 31.5 * om_b_h2 * theta27**(-4) * (1000.0 / z_eq)
    s = (2.0 / (3.0 * k_eq)) * math.sqrt(6.0 / R_eq) * math.log(
        (math.sqrt(1.0 + R_d) + math.sqrt(R_d + R_eq)) / (1.0 + math.sqrt(R_eq))
    )
    k_silk = 1.6 * om_b_h2**0.52 * om_m_h2**0.73 * (1.0 + (10.4 * om_m_h2)**(-0.95))
    q = k / (13.41 * k_eq)

    a1 = (46.9 * om_m_h2)**0.670 * (1.0 + (32.1 * om_m_h2)**(-0.532))
    a2 = (12.0 * om_m_h2)**0.424 * (1.0 + (45.0 * om_m_h2)**(-0.582))
    alpha_c = a1**(-fb) * a2**(-fb**3)

    bb1 = 0.944 / (1.0 + (458.0 * om_m_h2)**(-0.708))
    bb2 = (0.395 * om_m_h2)**(-0.0266)
    beta_c = 1.0 / (1.0 + bb1 * (fc**bb2 - 1.0))

    def T0_tilde(q_, ac, bc):
        C = 14.2 / ac + 386.0 / (1.0 + 69.9 * q_**1.08)
        return np.log(math.e + 1.8 * bc * q_) / (np.log(math.e + 1.8 * bc * q_) + C * q_**2)

    f_w = 1.0 / (1.0 + (k * s / 5.4)**4)
    T_c = f_w * T0_tilde(q, 1.0, beta_c) + (1.0 - f_w) * T0_tilde(q, alpha_c, beta_c)

    y = (1.0 + z_eq) / (1.0 + z_d)
    G_y = y * (-6.0 * math.sqrt(1.0 + y) + (2.0 + 3.0 * y) * math.log(
        (math.sqrt(1.0 + y) + 1.0) / (math.sqrt(1.0 + y) - 1.0)
    ))
    alpha_b = 2.07 * k_eq * s * (1.0 + R_d)**(-0.75) * G_y
    beta_node = 8.41 * om_m_h2**0.435
    beta_b = 0.5 + fb + (3.0 - 2.0 * fb) * math.sqrt((17.2 * om_m_h2)**2 + 1.0)
    ks = k * s
    s_tilde = s / (1.0 + (beta_node / np.maximum(ks, 1e-12))**3)**(1.0 / 3.0)
    j0 = np.sin(k * s_tilde) / np.maximum(k * s_tilde, 1e-12)
    T_b = (T0_tilde(q, 1.0, 1.0) / (1.0 + (ks / 5.2)**2)
           + alpha_b / (1.0 + (beta_b / np.maximum(ks, 1e-12))**3) * np.exp(-(k / k_silk)**1.4)) * j0
    return fb * T_b + fc * T_c


class FlatLCDMCosmology:
    """Flat LCDM background, Heath linear growth D(z), EH98 P_lin(k,z), and Takahashi+2012 Halofit P_NL(k,z)."""
    def __init__(self, om_m=0.3014, om_b=0.04822, h=0.6832, n_s=0.9742, sigma8=0.8117):
        self.om_m = om_m
        self.om_L = 1.0 - om_m
        self.om_b = om_b
        self.h = h
        self.n_s = n_s
        self.sigma8 = sigma8
        self.c_H0 = 2997.92458  # Mpc/h

        self.z_grid = np.linspace(0.0, 10.0, 2001)
        E_grid = self.E(self.z_grid)
        dz = self.z_grid[1] - self.z_grid[0]
        invE = 1.0 / E_grid
        self.chi_grid = self.c_H0 * np.concatenate([[0.0], np.cumsum(0.5 * (invE[:-1] + invE[1:]) * dz)])

        a_int = np.geomspace(1e-5, 1.0, 2000)
        E_a = np.sqrt(self.om_m * a_int**(-3) + self.om_L)
        integrand = 1.0 / (a_int * E_a)**3
        cum = np.concatenate([[0.0], np.cumsum(0.5 * (integrand[:-1] + integrand[1:]) * np.diff(a_int))])
        D_a = E_a * cum
        D_a /= D_a[-1]
        self.D_grid = np.interp(1.0 / (1.0 + self.z_grid), a_int, D_a)

        self.chi_star, _ = integrate.quad(lambda zp: self.c_H0 / self.E(zp), 0.0, 1089.9, epsrel=1e-7)

        self.k_norm = np.geomspace(1e-4, 50.0, 1800)
        T_k = eisenstein_hu_transfer(self.k_norm, self.om_m, self.om_b, self.h)
        P_unnorm = (self.k_norm**self.n_s) * (T_k**2)
        x = self.k_norm * 8.0
        W_th = 3.0 * (np.sin(x) - x * np.cos(x)) / (x**3)
        sig2_unnorm = float(np.trapezoid((self.k_norm**3 * P_unnorm / (2.0 * math.pi**2)) * W_th**2, np.log(self.k_norm)))
        self.A_norm = (self.sigma8**2) / sig2_unnorm
        # Verify sigma_8 normalization identity
        sig8_chk = math.sqrt(float(np.trapezoid(
            (self.k_norm**3 * self.P_lin(self.k_norm, 0.0) / (2.0 * math.pi**2)) * W_th**2, np.log(self.k_norm)
        )))
        assert abs(sig8_chk - self.sigma8) < 1e-6

    def E(self, z):
        return np.sqrt(self.om_m * (1.0 + z)**3 + self.om_L)

    def chi(self, z):
        return np.interp(z, self.z_grid, self.chi_grid)

    def D(self, z):
        return np.interp(z, self.z_grid, self.D_grid)

    def P_lin(self, k_h, z, sigma8_scale=1.0):
        T_k = eisenstein_hu_transfer(k_h, self.om_m, self.om_b, self.h)
        Dz = self.D(z)
        return self.A_norm * (sigma8_scale**2) * (Dz**2) * (k_h**self.n_s) * (T_k**2)

    def P_halofit(self, k_h, z, sigma8_scale=1.0):
        """Takahashi et al. (2012, ApJ 761, 152) Revised Halofit P_NL(k, z) in (Mpc/h)^3."""
        k_eval = np.asarray(k_h, dtype=float)
        lnk = np.log(self.k_norm)
        Plin_g = self.P_lin(self.k_norm, z, sigma8_scale=sigma8_scale)
        Delta2_g = self.k_norm**3 * Plin_g / (2.0 * math.pi**2)

        def sig2_gauss(R):
            return float(np.trapezoid(Delta2_g * np.exp(-(self.k_norm * R)**2), lnk))

        if sig2_gauss(1e-3) <= 1.0:
            return self.P_lin(k_eval, z, sigma8_scale=sigma8_scale)
        lnR = optimize.brentq(lambda lnr: sig2_gauss(math.exp(lnr)) - 1.0, math.log(1e-3), math.log(50.0))
        R_sig = math.exp(lnR)
        k_sig = 1.0 / R_sig

        y2 = (self.k_norm * R_sig)**2
        exp_y2 = np.exp(-y2)
        s2 = float(np.trapezoid(Delta2_g * exp_y2, lnk))
        d1 = -2.0 * float(np.trapezoid(Delta2_g * y2 * exp_y2, lnk)) / s2
        d2 = (4.0 * float(np.trapezoid(Delta2_g * (y2**2 - y2) * exp_y2, lnk)) / s2) - d1**2

        n_eff = -3.0 - d1
        C_curv = -d2
        om_mz = self.om_m * (1.0 + z)**3 / (self.E(z)**2)

        an = 10.0**(1.5222 + 2.8553*n_eff + 2.3706*n_eff**2 + 0.9903*n_eff**3 + 0.2250*n_eff**4 - 0.6038*C_curv)
        bn = 10.0**(-0.5642 + 0.5864*n_eff + 0.5716*n_eff**2 - 1.5474*C_curv)
        cn = 10.0**(0.3698 + 2.0404*n_eff + 0.8161*n_eff**2 + 0.5869*C_curv)
        gamman = 0.1971 - 0.0843*n_eff + 0.8460*C_curv
        alphan = abs(6.0835 + 1.3373*n_eff - 0.1959*n_eff**2 - 5.5274*C_curv)
        betan = 2.0379 - 0.7354*n_eff + 0.3157*n_eff**2 + 1.2490*n_eff**3 + 0.3980*n_eff**4 - 0.1682*C_curv
        nun = 10.0**(5.2105 + 3.6902*n_eff)

        f1 = om_mz**(-0.0307)
        f2 = om_mz**(-0.0585)
        f3 = om_mz**(0.0743)

        Plin_eval = self.P_lin(k_eval, z, sigma8_scale=sigma8_scale)
        Delta2_L = k_eval**3 * Plin_eval / (2.0 * math.pi**2)
        y = k_eval / k_sig
        fy = y / 4.0 + (y**2) / 8.0

        Delta2_Q = Delta2_L * ((1.0 + Delta2_L)**betan / (1.0 + alphan * Delta2_L)) * np.exp(-fy)
        Delta2_Hp = an * (y**(3.0 * f1)) / (1.0 + bn * (y**f2) + (cn * f3 * y)**(3.0 - gamman))
        Delta2_H = Delta2_Hp / (1.0 + nun / (y**2))
        return (Delta2_Q + Delta2_H) * (2.0 * math.pi**2) / (k_eval**3)


def baryonic_suppression_k2(k_h, z, k_0, A_depth, k_star=14.0, z_exp=0.45):
    """
    Mass-conserving spherical-halo baryonic suppression S(k, z) = P_hydro(k, z) / P_DMO(k, z).
    Enforces exact O(k^2) low-k asymptotic from mass conservation + spherical symmetry:
      Delta rho_tilde(k) = -(k^2/6) int 4 pi r^4 Delta rho(r) dr + O(k^4).
    Calibrated to McCarthy+ 2024 (2410.19905 Fig. 9) and Siegel+ 2025 (2512.02954 Fig. 5).
    """
    k = np.asarray(k_h, dtype=float)
    x2 = (k / k_0)**2
    spoon = x2 / (1.0 + x2)
    upturn = 1.0 / (1.0 + (k / k_star)**2.5)
    return np.clip(1.0 - A_depth * ((1.0 + z)**(-z_exp)) * spoon * upturn, 0.55, 1.05)


def smail_nz(z, z0, alpha=2.0, beta=1.5):
    nz = (z / z0)**alpha * np.exp(-(z / z0)**beta)
    return nz / np.trapezoid(nz, z)


def tomo_bins_des_y6(z):
    """Four DES Y6 tomographic source bins (mean redshifts 0.324, 0.512, 0.756, 0.926)."""
    means = [0.324, 0.512, 0.756, 0.926]
    widths = [0.13, 0.15, 0.18, 0.24]
    bins = []
    for zm, zw in zip(means, widths):
        nz = np.exp(-0.5 * ((z - zm) / zw)**2) * (z > 0.02)
        nz /= np.trapezoid(nz, z)
        bins.append(nz)
    return bins


def compute_lensing_kernel(cosmo, z, nz):
    chi = cosmo.chi(z)
    pref = 1.5 * cosmo.om_m / (cosmo.c_H0**2)
    W = np.zeros_like(z)
    for i, (zi, ci) in enumerate(zip(z, chi)):
        if ci <= 1e-6:
            continue
        mask = z > zi
        if np.any(mask):
            g = np.trapezoid(nz[mask] * (chi[mask] - ci) / chi[mask], z[mask])
            W[i] = pref * ci * (1.0 + zi) * g
    return W


def compute_cmbl_kernel(cosmo, z):
    chi = cosmo.chi(z)
    pref = 1.5 * cosmo.om_m / (cosmo.c_H0**2)
    return pref * chi * (1.0 + z) * (cosmo.chi_star - chi) / cosmo.chi_star


# ==============================================================================
# 3. GLS META-ANALYSIS & BAYESIAN / FREQUENTIST HYPOTHESIS TESTING
# ==============================================================================

def gls_meta(vals, errs, R_mat):
    """Covariance-aware GLS meta-analysis with Cochran Q, I^2, and profile-likelihood tau_sys."""
    vals = np.asarray(vals, dtype=float)
    errs = np.asarray(errs, dtype=float)
    n = len(vals)
    C = np.outer(errs, errs) * R_mat
    eigvals = np.linalg.eigvalsh(C)
    assert np.all(eigvals > 0), f"Covariance matrix not positive definite: {eigvals}"
    Cinv = np.linalg.inv(C)
    ones = np.ones(n)
    w = Cinv @ ones
    denom = float(ones @ w)
    mu = float((w @ vals) / denom)
    sig = math.sqrt(1.0 / denom)
    r = vals - mu
    Q = float(r @ Cinv @ r)
    df = n - 1
    pval = float(stats.chi2.sf(Q, df))
    I2 = max(0.0, (Q - df) / Q) * 100.0 if Q > 0 else 0.0

    def neg_loglik(tau):
        Ct = C + (tau**2) * np.eye(n)
        _, ld = np.linalg.slogdet(Ct)
        Ct_inv = np.linalg.inv(Ct)
        mu_t = float((ones @ Ct_inv @ vals) / (ones @ Ct_inv @ ones))
        rt = vals - mu_t
        return 0.5 * (ld + float(rt @ Ct_inv @ rt))

    res_opt = optimize.minimize_scalar(neg_loglik, bounds=(0.0, 0.15), method="bounded")
    tau_hat = float(res_opt.x)
    ll_min = float(res_opt.fun)
    tau_95_1s = optimize.brentq(lambda t: 2.0 * (neg_loglik(t) - ll_min) - 2.7055435, tau_hat, 0.25)
    tau_95_2s = optimize.brentq(lambda t: 2.0 * (neg_loglik(t) - ll_min) - 3.8414588, tau_hat, 0.25)

    return {
        "mu": mu, "sig": sig, "Q": Q, "df": df, "p": pval, "I2": I2,
        "tau_hat": tau_hat, "tau_95_1s": tau_95_1s, "tau_95_2s": tau_95_2s,
        "weights": w / denom, "C": C, "min_eig_R": float(np.min(np.linalg.eigvalsh(R_mat))),
    }


def bayesian_and_freq_models(y, C, z, is_nl, names, ero_idx=None,
                             W_S=0.40, W_tau=0.10, W_d=0.20, W_g=0.10, W_de=0.20, W_ero=0.30,
                             prior="uniform"):
    """
    Frequentist (chi2, LRT, LOO) and exact numerical-quadrature Bayesian model selection for:
      M0:     global constant S_8
      M1:     constant S_8 + diagonal systematic scatter tau_sys
      M2:     linear vs nonlinear WL step delta_nl
      M3_lnz: logarithmic redshift trend S_8(z) = S_{8,0} + gamma * ln(1+z)
      M3_DE:  physical dark-energy-era redshift shift S_8(z) = S_8^CMB + delta_DE * Omega_DE(z)
      M4:     targeted single-probe shift delta_ero on eROSITA eRASS1 cluster counts
      M4_any: equal-prior (1/N) single-outlier mixture across all N probes (exact look-elsewhere)
    Supports both 'uniform' and variance-matched 'gaussian' (Normal / Half-Normal) priors.
    """
    y = np.asarray(y, dtype=float)
    z = np.asarray(z, dtype=float)
    is_nl = np.asarray(is_nl, dtype=bool)
    n = len(y)
    ones = np.ones(n)
    Cinv = np.linalg.inv(C)
    _, logdetC = np.linalg.slogdet(C)
    log_norm = -0.5 * (n * math.log(2.0 * math.pi) + logdetC)

    def log_marg_S(y_adj, P, lnorm):
        Wt = float(ones @ P @ ones)
        mut = float((ones @ P @ y_adj) / Wt)
        r = y_adj - mut * ones
        chi2t = float(r @ P @ r)
        c_erf = 0.5 * (math.erf((1.0 - mut) * math.sqrt(Wt / 2.0))
                       - math.erf((0.6 - mut) * math.sqrt(Wt / 2.0)))
        lnZ = (lnorm - 0.5 * chi2t + 0.5 * math.log(2.0 * math.pi / Wt)
               + math.log(max(c_erf, 1e-300)) - math.log(W_S))
        return lnZ, mut, 1.0 / math.sqrt(Wt), chi2t

    def make_prior_sym(W):
        if prior == "uniform":
            return (-0.5 * W, 0.5 * W, lambda x: 1.0 / W)
        sig = W / math.sqrt(12.0)  # variance-matched Normal
        return (-6.0 * sig, 6.0 * sig, lambda x: math.exp(-0.5 * (x / sig)**2) / (math.sqrt(2.0 * math.pi) * sig))

    def make_prior_pos(W):
        if prior == "uniform":
            return (0.0, W, lambda x: 1.0 / W)
        sig = W / math.sqrt(3.0)   # second-moment-matched Half-Normal
        return (0.0, 6.0 * sig, lambda x: math.sqrt(2.0 / math.pi) / sig * math.exp(-0.5 * (x / sig)**2))

    def quad_1d(fn, lo, hi, pfn):
        xs = np.linspace(lo, hi, 120)
        m = max(fn(x) + math.log(max(pfn(x), 1e-300)) for x in xs)
        Z, _ = integrate.quad(lambda x: math.exp(fn(x) - m) * pfn(x), lo, hi, limit=100)
        return m + math.log(max(Z, 1e-300))

    # M0
    lnZ0, mu0, sig0, chi2_0 = log_marg_S(y, Cinv, log_norm)
    p0 = float(stats.chi2.sf(chi2_0, df=n - 1))

    # M1 (global scatter tau_sys)
    def nll1(tau):
        Ct = C + (tau**2) * np.eye(n)
        _, ld = np.linalg.slogdet(Ct)
        Pt = np.linalg.inv(Ct)
        mut = float((ones @ Pt @ y) / (ones @ Pt @ ones))
        rt = y - mut * ones
        return 0.5 * (n * math.log(2.0 * math.pi) + ld + float(rt @ Pt @ rt))

    r1 = optimize.minimize_scalar(nll1, bounds=(0.0, 0.15), method="bounded")
    tau1_hat = float(r1.x)
    d2ll_10 = 2.0 * (nll1(0.0) - float(r1.fun))

    def lm1(tau):
        Ct = C + (tau**2) * np.eye(n)
        _, ld = np.linalg.slogdet(Ct)
        ln = -0.5 * (n * math.log(2.0 * math.pi) + ld)
        return log_marg_S(y, np.linalg.inv(Ct), ln)[0]

    lo, hi, pf = make_prior_pos(W_tau)
    lnZ1 = quad_1d(lm1, lo, hi, pf)

    # M2 (linear vs nonlinear WL step)
    nl_vec = is_nl.astype(float)
    X2 = np.column_stack([ones, nl_vec])
    cov2 = np.linalg.inv(X2.T @ Cinv @ X2)
    b2 = cov2 @ (X2.T @ Cinv @ y)
    chi2_2 = float((y - X2 @ b2) @ Cinv @ (y - X2 @ b2))
    dchi2_20 = chi2_0 - chi2_2
    p_20 = float(stats.chi2.sf(dchi2_20, df=1))
    lo, hi, pf = make_prior_sym(W_d)
    lnZ2 = quad_1d(lambda d: log_marg_S(y - d * nl_vec, Cinv, log_norm)[0], lo, hi, pf)

    # M3_lnz (gamma * ln(1+z))
    x_lnz = np.log(1.0 + z)
    X3 = np.column_stack([ones, x_lnz])
    cov3 = np.linalg.inv(X3.T @ Cinv @ X3)
    b3 = cov3 @ (X3.T @ Cinv @ y)
    chi2_3 = float((y - X3 @ b3) @ Cinv @ (y - X3 @ b3))
    dchi2_30 = chi2_0 - chi2_3
    p_30 = float(stats.chi2.sf(dchi2_30, df=1))
    lo, hi, pf = make_prior_sym(W_g)
    lnZ3 = quad_1d(lambda g: log_marg_S(y - g * x_lnz, Cinv, log_norm)[0], lo, hi, pf)

    # M3_DE (physical dark-energy-era template delta_DE * Omega_DE(z))
    om_m0 = 0.3014
    x_de = (1.0 - om_m0) / ((1.0 - om_m0) + om_m0 * (1.0 + z)**3)
    X3d = np.column_stack([ones, x_de])
    cov3d = np.linalg.inv(X3d.T @ Cinv @ X3d)
    b3d = cov3d @ (X3d.T @ Cinv @ y)
    chi2_3d = float((y - X3d @ b3d) @ Cinv @ (y - X3d @ b3d))
    dchi2_3d0 = chi2_0 - chi2_3d
    p_3d0 = float(stats.chi2.sf(dchi2_3d0, df=1))
    lo, hi, pf = make_prior_sym(W_de)
    lnZ3_de = quad_1d(lambda d: log_marg_S(y - d * x_de, Cinv, log_norm)[0], lo, hi, pf)

    # M4 (targeted eROSITA) & M4_any (exact 1/N single-outlier mixture across all N probes)
    lo, hi, pf = make_prior_sym(W_ero)
    lnZ4_all = []
    for i in range(n):
        e_vec = np.zeros(n); e_vec[i] = 1.0
        lnZ4_all.append(quad_1d(lambda de: log_marg_S(y - de * e_vec, Cinv, log_norm)[0], lo, hi, pf))
    m4max = max(lnZ4_all)
    lnZ4_any = m4max + math.log(sum(math.exp(v - m4max) for v in lnZ4_all) / n)
    lnZ4 = lnZ4_all[ero_idx] if ero_idx is not None else float("nan")

    # Leave-one-out GLS scan
    loo = []
    for i in range(n):
        idx = [j for j in range(n) if j != i]
        ym = y[idx]
        Cm = C[np.ix_(idx, idx)]
        Cminv = np.linalg.inv(Cm)
        om = np.ones(n - 1)
        mu_m = float((om @ Cminv @ ym) / (om @ Cminv @ om))
        sig_m = 1.0 / math.sqrt(float(om @ Cminv @ om))
        chi2_m = float((ym - mu_m) @ Cminv @ (ym - mu_m))
        dchi2_i = chi2_0 - chi2_m
        e_i = np.zeros(n); e_i[i] = 1.0
        Xi = np.column_stack([ones, e_i])
        covi = np.linalg.inv(Xi.T @ Cinv @ Xi)
        bi = covi @ (Xi.T @ Cinv @ y)
        t_ext = float(bi[1] / math.sqrt(covi[1, 1]))
        loo.append((names[i], dchi2_i, t_ext, chi2_m, float(stats.chi2.sf(chi2_m, df=n - 2)), mu_m, sig_m))

    return {
        "mu0": mu0, "sig0": sig0, "chi2_0": chi2_0, "p0": p0,
        "tau1_hat": tau1_hat, "d2ll_10": d2ll_10,
        "S_lin": float(b2[0]), "sig_S_lin": math.sqrt(cov2[0, 0]),
        "delta_nl": float(b2[1]), "sig_delta_nl": math.sqrt(cov2[1, 1]),
        "dchi2_20": dchi2_20, "p_20": p_20,
        "gamma_z": float(b3[1]), "sig_gamma_z": math.sqrt(cov3[1, 1]),
        "dchi2_30": dchi2_30, "p_30": p_30,
        "delta_de": float(b3d[1]), "sig_delta_de": math.sqrt(cov3d[1, 1]),
        "dchi2_3d0": dchi2_3d0, "p_3d0": p_3d0,
        "lnB_10": lnZ1 - lnZ0, "lnB_20": lnZ2 - lnZ0,
        "lnB_30": lnZ3 - lnZ0, "lnB_3de_0": lnZ3_de - lnZ0,
        "lnB_40": lnZ4 - lnZ0, "lnB_41": lnZ4 - lnZ1,
        "lnB_4any_0": lnZ4_any - lnZ0, "lnB_4any_1": lnZ4_any - lnZ1,
        "loo": loo,
    }


def main():
    t0 = time.time()

    # ==========================================================================
    # PILLAR I: 2D RECONSTRUCTION, VALIDATION, LEVERAGE & RIDGE INTERSECTIONS
    # ==========================================================================
    print("=" * 88)
    print("PILLAR I: 2D (ln Omega_m, ln sigma_8) RECONSTRUCTION, VALIDATION & LEVERAGE")
    print("=" * 88)

    # All inputs verified verbatim from unpacked arXiv LaTeX sources:
    specs = [
        # CMB primaries
        ("CMB_SPA (fix mnu, Omori+26)",     0.3157, 0.0065, 0.0065, 0.8179, 0.0056, 0.0056, 0.838,  0.013, 0.013, None, None, None, None),
        ("P-ACT (fix mnu, Louis+25)",       0.312,  0.007,  0.007,  0.815,  0.006,  0.006,  0.830,  0.014, 0.014, None, None, None, None),
        ("Planck PR4 HiLLiPoP (Tristram24)",0.3092, 0.0070, 0.0070, 0.8070, 0.0065, 0.0065, 0.819,  0.014, 0.014, None, None, None, None),
        ("DES Y6 Comb. CMB (free mnu)",     0.324,  0.007,  0.012,  0.805,  0.014,  0.007,  0.836,  0.012, 0.013, 8994, "s8_om", None, None),
        # DESI + CMB (LCDM & w0waCDM, 2411.12022 Table II)
        ("DESI DR1 FS+BAO+BBN (2411.12022)",0.2962, 0.0095, 0.0095, 0.842,  0.034,  0.034,  0.836,  0.035, 0.035, None, None, None, None),
        ("DESI+CMB-nl LCDM (2411.12022)",   0.3045, 0.0053, 0.0053, 0.8086, 0.0071, 0.0071, 0.815,  0.012, 0.012, None, None, None, None),
        ("DESI+CMB LCDM (2411.12022)",      0.3056, 0.0049, 0.0049, 0.8121, 0.0053, 0.0053, 0.8196, 0.0090,0.0090,None, None, None, None),
        ("DESI+CMB+Pantheon+ w0wa",         0.3061, 0.0064, 0.0064, 0.8227, 0.0087, 0.0087, 0.8309, 0.0091,0.0091,None, None, None, None),
        ("DESI+CMB+DES-SN5YR w0wa",         0.3142, 0.0063, 0.0063, 0.8163, 0.0083, 0.0083, 0.8353, 0.0092,0.0092,None, None, None, None),
        ("DESI+CMB+Union3 w0wa",            0.3156, 0.0090, 0.0090, 0.8152, 0.0099, 0.0099, 0.8360, 0.0097,0.0097,None, None, None, None),
        # Stage-III Weak Lensing & 3x2pt
        ("DES Y6 3x2pt lin (2601.14559)",   0.333,  0.023,  0.028,  0.751,  0.034,  0.036,  0.789,  0.012, 0.012, 3907, "s8_om", 0.617, 0.0105),
        ("DES Y6 3x2pt NL (2601.14559)",    0.325,  0.021,  0.025,  0.759,  0.032,  0.034,  0.789,  0.011, 0.011, 4455, "s8_om", None, None),
        ("DES Y6 All Probes (Tab I)",       0.320,  0.011,  0.013,  0.771,  0.019,  0.020,  0.796,  0.010, 0.011, 8373, "s8_om", None, None),
        ("DES Y6 CS NLA (2602.10065)",      0.332,  0.035,  0.044,  0.763,  0.050,  0.057,  0.798,  0.014, 0.015, 2080, "S8_om", None, None),
        ("DES Y6 CS NLA fix-mnu",           0.318,  0.032,  0.041,  0.784,  0.049,  0.056,  0.803,  0.014, 0.014, None, None, None, None),
        ("DES Y6 CS TATT (2602.10065)",     0.321,  0.036,  0.047,  0.763,  0.053,  0.062,  0.783,  0.019, 0.015, 1532, "S8_om", None, None),
        ("DES Y6 CS TATT fix-mnu",          0.305,  0.032,  0.043,  0.788,  0.057,  0.061,  0.789,  0.020, 0.014, None, None, None, None),
        ("DECADE NGC (2509.03582)",         0.268,  0.033,  0.050,  0.845,  0.075,  0.092,  0.791,  0.026, 0.032,  861, "S8_om", None, None),
        ("DECADE SGC (2509.03582)",         0.335,  0.056,  0.099,  0.80,   0.11,   0.14,   0.824,  0.037, 0.037,  447, "S8_om", None, None),
        ("DECam 13k (2509.03582)",          0.262,  0.023,  0.036,  0.867,  0.063,  0.063,  0.805,  0.019, 0.019, 1872, "S8_om", None, None),
        ("DECam 13k + Ext (2509.03582)",    0.3078, 0.0072, 0.0072, 0.781,  0.019,  0.019,  0.791,  0.016, 0.016, 8739, "S8_om", None, None),
        ("KiDS-L + DES Y3 (2503.19442)",    0.277,  0.042,  0.028,  0.838,  0.059,  0.060,  0.818,  0.012, 0.014, None, None, None, None),
        ("KiDS-L+DESI+P+ (2503.19442)",     0.311,  0.011,  0.012,  0.803,  0.024,  0.021,  0.818,  0.015, 0.014, None, None, None, None),
        ("KiDS-L+DESY3+DESI+P+",            0.307,  0.011,  0.011,  0.802,  0.022,  0.018,  0.814,  0.011, 0.012, None, None, None, None),
        # Cross-correlations & clusters
        ("unWISE x ACT+PR4 (2309.05659)",   0.274,  0.019,  0.022,  0.849,  0.029,  0.029,  0.810,  0.015, 0.015, None, None, 0.45, 0.014),
        ("unWISE x ACT+PR4 + BAO",          0.3046, 0.0074, 0.0074, 0.813,  0.015,  0.015,  0.819,  0.014, 0.014, None, None, None, None),
        ("SPT Clusters+WL (2401.02075)",    0.286,  0.032,  0.032,  0.817,  0.026,  0.026,  0.795,  0.029, 0.029, None, None, 0.25, 0.016),
        ("eROSITA eRASS1 (2402.08458)",     0.29,   0.01,   0.02,   0.88,   0.02,   0.02,   0.86,   0.01,  0.01,  None, None, None, None),
    ]

    probes = {}
    print(f"{'Probe':<33} {'Gate':>4} {'asym':>4} {'rho':>7} {'alpha*':>7} {'0.5-a*':>7} {'Sig*':>6} {'sig*':>6} {'FoM_LN':>8} {'FoM_pub':>8} {'LN/pub':>7}")
    for sp in specs:
        p = reconstruct_2d(*sp, mode="arith")
        probes[sp[0]] = p
        fln = p["fom_S8_om_ln"] if p["fom_type"] == "S8_om" else p["fom_s8_om_ln"]
        fpub_s = f"{p['fom_pub']:.0f}" if p["fom_pub"] else "--"
        rat_s = f"{fln/p['fom_pub']:.3f}" if p["fom_pub"] else "--"
        g_s = "PASS" if p["passes_gate"] else "FLAG"
        print(f"{p['name']:<33} {g_s:>4} {p['asym']:4.2f} {p['rho']:+7.3f} {p['alpha']:+7.3f} {0.5-p['alpha']:+7.3f} "
              f"{p['Sigma_opt']:6.3f} {p['sig_opt']:6.4f} {fln:8.0f} {fpub_s:>8} {rat_s:>7}")

    # Assert FoM accuracy (< 8%) for all six symmetric/mildly-skewed LSS probes with su < 0.13
    # (Explicitly noting DES Y6 Comb. CMB free-mnu has asym=2.00 due to mnu >= 0.06 eV wall -> LN/pub=1.229)
    for k in ["DES Y6 3x2pt lin (2601.14559)", "DES Y6 3x2pt NL (2601.14559)",
              "DES Y6 All Probes (Tab I)", "DES Y6 CS NLA (2602.10065)",
              "DES Y6 CS TATT (2602.10065)", "DECam 13k + Ext (2509.03582)"]:
        p = probes[k]
        assert p["asym"] < 1.35
        fln = p["fom_S8_om_ln"] if p["fom_type"] == "S8_om" else p["fom_s8_om_ln"]
        assert abs(fln / p["fom_pub"] - 1.0) < 0.08, f"FoM mismatch for {k}: {fln} vs {p['fom_pub']}"
    assert probes["DES Y6 Comb. CMB (free mnu)"]["asym"] >= 1.99
    assert not probes["DECADE SGC (2509.03582)"]["passes_gate"]

    # Monte Carlo validation (500,000 draws per probe)
    print("\n--- Monte Carlo Validation (500,000 draws each) ---")
    rng_mc = np.random.default_rng(20261227)
    for key in ["CMB_SPA (fix mnu, Omori+26)", "DES Y6 3x2pt lin (2601.14559)",
                "DES Y6 CS NLA (2602.10065)", "DECADE NGC (2509.03582)",
                "SPT Clusters+WL (2401.02075)"]:
        p = probes[key]
        uv = rng_mc.multivariate_normal(p["mu"], p["C"], size=500_000)
        X = 0.3 * np.exp(uv[:, 0])
        Y = np.exp(uv[:, 1])
        S = Y * np.sqrt(X / 0.3)
        use_S8 = (p["fom_type"] == "S8_om")
        fom_mc = 1.0 / math.sqrt(np.linalg.det(np.cov(X, S if use_S8 else Y)))
        fom_ex = p["fom_S8_om_ln"] if use_S8 else p["fom_s8_om_ln"]
        ratio = fom_mc / fom_ex
        assert abs(ratio - 1.0) < 0.01
        print(f"  {key:<31}: FoM_LN={fom_ex:7.0f}, FoM_MC={fom_mc:7.0f}, ratio={ratio:.4f}")

    # Out-of-sample conditional predictions & derived-S8 propagation checks
    print("\n--- Out-of-Sample Conditional Predictions & Derived-S8 Propagation Checks ---")
    pcmb = probes["CMB_SPA (fix mnu, Omori+26)"]
    ppr4 = probes["Planck PR4 HiLLiPoP (Tristram24)"]
    pdes_cmb = probes["DES Y6 Comb. CMB (free mnu)"]

    # Derived S8 for CMB_SPA + kGPA + DESI DR2 (Omori+26: Om=0.3014+-0.0034, s8=0.8117+-0.0042)
    om_sd2, som_sd2 = 0.3014, 0.0034
    s8_sd2, ss8_sd2 = 0.8117, 0.0042
    S8_sd2 = s8_sd2 * math.sqrt(om_sd2 / 0.3)
    su_sd2, sv_sd2 = som_sd2 / om_sd2, ss8_sd2 / s8_sd2
    sig_sd2_r0  = S8_sd2 * math.sqrt(sv_sd2**2 + 0.25 * su_sd2**2)
    sig_sd2_r15 = S8_sd2 * math.sqrt(sv_sd2**2 + 0.25 * su_sd2**2 + 0.15 * su_sd2 * sv_sd2)
    sig_sd2_r30 = S8_sd2 * math.sqrt(sv_sd2**2 + 0.25 * su_sd2**2 + 0.30 * su_sd2 * sv_sd2)
    assert abs(S8_sd2 - 0.8136) < 0.0001 and abs(sig_sd2_r15 - 0.0067) < 0.0001
    print(f"  Derived CMB_SPA+kGPA+DESI DR2 S8: {S8_sd2:.4f} +- {sig_sd2_r15:.4f} (rho=0.15; [{sig_sd2_r0:.4f}, {sig_sd2_r30:.4f}] for rho in [0, 0.30]; 2411.12022 DESI+CMB rho=+0.131)")

    # 1) CMB_SPA conditioned on Om=0.3014+-0.0034
    u_act = math.log(om_sd2 / 0.3)
    v_pred_spa = pcmb["mu"][1] - pcmb["alpha"] * (u_act - pcmb["mu"][0])
    sv_pred_spa = math.sqrt(pcmb["s_opt_log"]**2 + (pcmb["alpha"] * su_sd2)**2)
    s8_pred_spa = math.exp(v_pred_spa)
    sig_s8_pred_spa = s8_pred_spa * sv_pred_spa
    S8_pred_spa = math.exp(v_pred_spa + 0.5 * u_act)
    sig_S8_pred_spa = S8_pred_spa * math.sqrt(pcmb["s_opt_log"]**2 + ((0.5 - pcmb["alpha"]) * su_sd2)**2)
    assert abs(s8_pred_spa - 0.8102) < 0.002
    print(f"  CMB_SPA | Om=0.3014+-0.0034: pred s8={s8_pred_spa:.4f}+-{sig_s8_pred_spa:.4f}, S8={S8_pred_spa:.4f}+-{sig_S8_pred_spa:.4f} | pub kGMV: s8=0.8102+-0.0045; kGPA: s8=0.8117+-0.0042")

    # 2) unWISE x ACT+PR4 + BAO
    puw = probes["unWISE x ACT+PR4 (2309.05659)"]
    u_uw = math.log(0.3046 / 0.3); su_uw = 0.0074 / 0.3046
    C_uw = np.linalg.inv(np.linalg.inv(puw["C"]) + np.array([[1.0 / su_uw**2, 0.0], [0.0, 0.0]]))
    mu_uw = C_uw @ (np.linalg.inv(puw["C"]) @ puw["mu"] + np.array([u_uw / su_uw**2, 0.0]))
    S8_uw = math.exp(mu_uw[1] + 0.5 * mu_uw[0])
    sig_S8_uw = S8_uw * math.sqrt(C_uw[1, 1] + 0.25 * C_uw[0, 0] + C_uw[0, 1])
    assert abs(S8_uw - 0.819) < 0.002
    print(f"  unWISE x ACT+PR4 + BAO:      pred S8={S8_uw:.3f}+-{sig_S8_uw:.3f} | pub: S8=0.819+-0.014")

    # 3) DECam 13k + Ext
    p13k = probes["DECam 13k (2509.03582)"]
    u_13 = math.log(0.3078 / 0.3); su_13 = 0.0072 / 0.3078
    C_13 = np.linalg.inv(np.linalg.inv(p13k["C"]) + np.array([[1.0 / su_13**2, 0.0], [0.0, 0.0]]))
    mu_13 = C_13 @ (np.linalg.inv(p13k["C"]) @ p13k["mu"] + np.array([u_13 / su_13**2, 0.0]))
    S8_13 = math.exp(mu_13[1] + 0.5 * mu_13[0])
    sig_S8_13 = S8_13 * math.sqrt(C_13[1, 1] + 0.25 * C_13[0, 0] + C_13[0, 1])
    assert abs(S8_13 - 0.791) < 0.006
    print(f"  DECam 13k + Ext:             pred S8={S8_13:.3f}+-{sig_S8_13:.3f} | pub: S8=0.791+-0.016")

    # 4) DES Y6 3x2pt + DES Comb CMB (free mnu)
    r_des_free = pair_analysis(pdes_cmb, probes["DES Y6 3x2pt lin (2601.14559)"], om_anchor=0.2975)
    assert abs(r_des_free["om_joint"] - 0.313) < 0.002 and abs(r_des_free["nsig_2d"] - 2.2) < 0.12
    print(f"  DES Y6 3x2pt + Comb CMB:     pred Om={r_des_free['om_joint']:.4f}+-{r_des_free['sig_om_joint']:.4f}, "
          f"s8={r_des_free['s8_joint']:.4f}+-{r_des_free['sig_s8_joint']:.4f}, S8={r_des_free['S8_joint']:.4f}+-{r_des_free['sig_S8_joint']:.4f}, "
          f"Z_2D={r_des_free['nsig_2d']:.2f}s (Om_int={r_des_free['om_int']:.4f}+-{r_des_free['sig_om_int']:.4f})")

    # Ridge intersections & leverage decomposition vs fixed-mnu CMB_SPA
    print("\n--- Ridge Intersections & Conditional Growth Tension vs CMB_SPA (Om=0.3157, alpha*=-0.207) ---")
    print(f"{'LSS Probe (Quality-Gated)':<31} {'Om_int +- sig':>16} {'s8_int':>6} {'Z_1D':>6} {'Z_2D':>6} {'Z@0.298':>8} {'Z@0.316':>8} {'dGrw':>7} {'levCMB':>7} {'levLSS':>7}")
    gated_lss = [
        "DES Y6 3x2pt lin (2601.14559)", "DES Y6 3x2pt NL (2601.14559)",
        "DES Y6 All Probes (Tab I)", "DES Y6 CS NLA (2602.10065)",
        "DES Y6 CS NLA fix-mnu", "DES Y6 CS TATT (2602.10065)",
        "DES Y6 CS TATT fix-mnu", "DECADE NGC (2509.03582)",
        "DECam 13k (2509.03582)", "KiDS-L+DESI+P+ (2503.19442)",
        "unWISE x ACT+PR4 (2309.05659)", "SPT Clusters+WL (2401.02075)",
        "eROSITA eRASS1 (2402.08458)",
    ]
    for name in gated_lss:
        assert probes[name]["passes_gate"]
        r = pair_analysis(pcmb, probes[name], om_anchor=0.2975)
        print(f"{name:<31} {r['om_int']:.4f}+-{r['sig_om_int']:.4f} {r['s8_int']:6.3f} {r['z_1d_log']:+6.2f} {r['nsig_2d']:6.2f} "
              f"{r['z_cond_ref']:+8.2f} {r['z_cond_A']:+8.2f} {r['delta_growth']:+7.4f} {r['lev_A']:+7.4f} {r['lev_B']:+7.4f}")
        if name == "DES Y6 3x2pt lin (2601.14559)":
            assert abs(r["dlnS"] - 0.0586) < 0.0002
            assert abs(r["lev_A"] / r["dlnS"] - 0.717) < 0.005
            assert abs(r["lev_B"] / r["dlnS"] - 0.155) < 0.005
        if name != "eROSITA eRASS1 (2402.08458)":
            assert 0.290 <= r["om_int"] <= 0.307 and abs(r["z_cond_ref"]) < 1.2
        else:
            assert r["om_int"] > 0.33 and r["z_cond_ref"] < -6.0
    assert abs(0.8122 * math.sqrt(0.3045 / 0.3) - 0.8183) < 0.0001

    r_ero_pr4 = pair_analysis(ppr4, probes["eROSITA eRASS1 (2402.08458)"], om_anchor=0.2975)
    assert abs(r_ero_pr4["om_int"] - 0.3434) < 0.0002 and abs(r_ero_pr4["nsig_2d"] - 3.66) < 0.02
    print(f"  eROSITA eRASS1 vs Planck PR4:   Om_int={r_ero_pr4['om_int']:.4f}+-{r_ero_pr4['sig_om_int']:.4f}, "
          f"Z_2D={r_ero_pr4['nsig_2d']:.2f}s, Z@0.298={r_ero_pr4['z_cond_ref']:+.2f}s")

    # Clean zero-overlap 2D WL combinations: DES Y6 + DECADE NGC
    print("\n--- Clean 2D Zero-Overlap WL Combinations (DES Y6 + DECADE NGC; 0 deg^2 overlap) ---")
    for des_key in ["DES Y6 CS NLA fix-mnu", "DES Y6 CS TATT fix-mnu", "DES Y6 3x2pt lin (2601.14559)"]:
        m1, m2 = probes[des_key], probes["DECADE NGC (2509.03582)"]
        Ctot = np.linalg.inv(np.linalg.inv(m1["C"]) + np.linalg.inv(m2["C"]))
        mutot = Ctot @ (np.linalg.inv(m1["C"]) @ m1["mu"] + np.linalg.inv(m2["C"]) @ m2["mu"])
        chi2_int = sum(float((m["mu"] - mutot) @ np.linalg.inv(m["C"]) @ (m["mu"] - mutot)) for m in (m1, m2))
        p_int = float(stats.chi2.sf(chi2_int, df=2))
        su_j, sv_j, cov_j = math.sqrt(Ctot[0, 0]), math.sqrt(Ctot[1, 1]), Ctot[0, 1]
        rho_j = cov_j / (su_j * sv_j)
        alpha_j = -cov_j / su_j**2
        sS_j = math.sqrt(sv_j**2 + 0.25 * su_j**2 + cov_j)
        s_opt_j = sv_j * math.sqrt(1.0 - rho_j**2)
        ens = {"name": f"{des_key}+NGC", "mu": mutot, "C": Ctot, "su": su_j, "sv": sv_j, "sS": sS_j,
               "alpha": alpha_j, "rho": rho_j, "s_opt_log": s_opt_j}
        rs = pair_analysis(pcmb, ens, om_anchor=0.2975)
        assert p_int > 0.30
        print(f"  {des_key:<29}+NGC: int chi2={chi2_int:.2f}/2 (p={p_int:.2f}) | vs CMB_SPA: Om_int={rs['om_int']:.4f}+-{rs['sig_om_int']:.4f}, "
              f"Z_2D={rs['nsig_2d']:.2f}s, Z@0.298={rs['z_cond_ref']:+.2f}s, Z@0.316={rs['z_cond_A']:+.2f}s")

    # Symmetrization check
    sp_cmb, sp_3x2, sp_csn = specs[0], [s for s in specs if s[0] == "DES Y6 3x2pt lin (2601.14559)"][0], [s for s in specs if s[0] == "DES Y6 CS NLA fix-mnu"][0]
    om_ints_3x2 = []
    for mode in ("arith", "rms", "lognorm"):
        r1 = pair_analysis(reconstruct_2d(*sp_cmb, mode=mode), reconstruct_2d(*sp_3x2, mode=mode), om_anchor=0.2975)
        om_ints_3x2.append(r1["om_int"])
    assert max(om_ints_3x2) - min(om_ints_3x2) < 0.0005

    # ==========================================================================
    # BUILD PHYSICAL COSMOLOGY ENGINE (SHARED BY PILLAR II & PILLAR IV)
    # ==========================================================================
    c0 = FlatLCDMCosmology(om_m=0.3014, om_b=0.04822, h=0.6832, n_s=0.9742, sigma8=0.8117)
    z_wl = np.linspace(0.015, 2.3, 65)
    chi_wl = c0.chi(z_wl)
    dchi_dz_wl = c0.c_H0 / c0.E(z_wl)
    ell_wl = np.geomspace(25.0, 3000.0, 42)
    P_wl_300 = np.array([c0.P_halofit(np.array([300.5 / cv]), zv)[0] for zv, cv in zip(z_wl, chi_wl)])

    # Survey redshift distributions -> Limber lensing-kernel overlap matrix eta_W(ell=300)
    nz_des = smail_nz(z_wl, z0=0.45, alpha=2.0, beta=1.5)
    nz_dec = smail_nz(z_wl, z0=0.42, alpha=2.0, beta=1.5)
    nz_kids = smail_nz(z_wl, z0=0.48, alpha=2.0, beta=1.5)
    nz_hsc = smail_nz(z_wl, z0=0.62, alpha=2.0, beta=1.5)
    W_surv = [compute_lensing_kernel(c0, z_wl, nz) for nz in (nz_des, nz_dec, nz_dec, nz_kids, nz_hsc)]
    eta_W = np.zeros((5, 5))
    for i in range(5):
        for j in range(5):
            num = float(np.trapezoid((W_surv[i] * W_surv[j] / chi_wl**2) * P_wl_300 * dchi_dz_wl, z_wl))
            di = float(np.trapezoid((W_surv[i]**2 / chi_wl**2) * P_wl_300 * dchi_dz_wl, z_wl))
            dj = float(np.trapezoid((W_surv[j]**2 / chi_wl**2) * P_wl_300 * dchi_dz_wl, z_wl))
            eta_W[i, j] = num / math.sqrt(di * dj)

    # ==========================================================================
    # PILLAR II: PHYSICALLY DERIVED STAGE-III WL COVARIANCE & PD ENVELOPE
    # ==========================================================================
    print("\n" + "=" * 88)
    print("PILLAR II: PHYSICALLY DERIVED STAGE-III WL COVARIANCE, PD ENVELOPE & AUDIT")
    print("=" * 88)

    # Measure-additivity-verified unmasked effective areas & overlaps (deg^2):
    #   DES Y6: 4031 (2602.10065 Tab 1), DECADE NGC: 5412, DECADE SGC: 3356 (2509.03582),
    #   KiDS-Legacy: 967 = 495 N + 472 S (2503.19442), HSC Y3: 416 (2107.00136: 433.48 - 17.5 GAMA09H cut).
    #   Disjoint trio: DES, DECADE NGC, DECADE SGC (0 deg^2 mutual overlap).
    #   DES n KiDS-S = 337 (2305.17173 App. A), SGC n KiDS-S = 135 (2509.03582 Fig. 1), NGC n KiDS-N = 495 (sum = 967).
    #   DES n HSC = 40 (XMM 33.2 + S82 edge), NGC n HSC = 244 (GAMA09H 81.4 + WIDE12H 121.3 + GAMA15H 40.9),
    #   SGC n HSC = 80 (VVDS inside SGC); HECTOMAP 43.1 outside all 3 -> sum = 364 <= 416 - 43.1 = 372.9.
    #   KiDS-N n HSC = 180 (equatorial overlap inside NGC, strictly <= 244).
    names_5 = ["DES Y6", "DECADE NGC", "DECADE SGC", "KiDS-Legacy", "HSC Y3"]
    areas_5 = np.array([4031.0, 5412.0, 3356.0, 967.0, 416.0])
    overlap_5 = np.array([
        [4031.0,    0.0,    0.0,  337.0,   40.0],
        [   0.0, 5412.0,    0.0,  495.0,  244.0],
        [   0.0,    0.0, 3356.0,  135.0,   80.0],
        [ 337.0,  495.0,  135.0,  967.0,  180.0],
        [  40.0,  244.0,   80.0,  180.0,  416.0],
    ])
    # Assert strict finite additivity on disjoint sets {DES, NGC, SGC}
    assert overlap_5[0, 3] + overlap_5[1, 3] + overlap_5[2, 3] <= areas_5[3] + 1e-9
    assert overlap_5[0, 4] + overlap_5[1, 4] + overlap_5[2, 4] <= areas_5[4] - 43.09 + 1e-6
    f_geo_5 = overlap_5 / np.sqrt(np.outer(areas_5, areas_5))
    np.fill_diagonal(f_geo_5, 1.0)

    # Variance-budget shares grounded in DES Y6 Sec. 6.3 (2602.10065):
    # [f_CV, f_SN, f_z, f_m, f_th] summing identically to 1.0 for every survey
    f_CV_vec = np.array([0.28, 0.35, 0.35, 0.30, 0.30])
    f_SN_vec = np.array([0.16, 0.27, 0.31, 0.22, 0.22])
    f_z_vec  = np.array([0.24, 0.16, 0.14, 0.22, 0.22])
    f_m_vec  = np.array([0.10, 0.08, 0.08, 0.08, 0.08])
    f_th_vec = np.array([0.22, 0.14, 0.12, 0.18, 0.18])
    assert np.allclose(f_CV_vec + f_SN_vec + f_z_vec + f_m_vec + f_th_vec, 1.0)

    n_eff_5 = np.array([8.29, 4.59, 4.50, 8.79, 15.0])
    eta_gal = np.minimum.outer(n_eff_5, n_eff_5) / np.sqrt(np.outer(n_eff_5, n_eff_5)) * 0.65
    np.fill_diagonal(eta_gal, 1.0)

    # Shared-systematics correlation blocks (all verified strictly positive definite):
    r_z = np.array([
        [1.00, 0.45, 0.45, 0.25, 0.25],
        [0.45, 1.00, 0.70, 0.25, 0.25],
        [0.45, 0.70, 1.00, 0.25, 0.25],
        [0.25, 0.25, 0.25, 1.00, 0.30],
        [0.25, 0.25, 0.25, 0.30, 1.00],
    ])
    r_m = np.array([
        [1.00, 0.30, 0.30, 0.05, 0.05],
        [0.30, 1.00, 0.75, 0.05, 0.05],
        [0.30, 0.75, 1.00, 0.05, 0.05],
        [0.05, 0.05, 0.05, 1.00, 0.05],
        [0.05, 0.05, 0.05, 0.05, 1.00],
    ])
    r_th = np.array([
        [1.00, 0.55, 0.55, 0.50, 0.50],
        [0.55, 1.00, 0.80, 0.50, 0.50],
        [0.55, 0.80, 1.00, 0.50, 0.50],
        [0.50, 0.50, 0.50, 1.00, 0.50],
        [0.50, 0.50, 0.50, 0.50, 1.00],
    ])
    for blk in (r_z, r_m, r_th):
        assert np.all(np.linalg.eigvalsh(blk) > 0)

    R_CV = np.sqrt(np.outer(f_CV_vec, f_CV_vec)) * f_geo_5 * eta_W
    R_SN = np.sqrt(np.outer(f_SN_vec, f_SN_vec)) * f_geo_5 * eta_gal
    R_Z  = np.sqrt(np.outer(f_z_vec,  f_z_vec))  * r_z
    R_M  = np.sqrt(np.outer(f_m_vec,  f_m_vec))  * r_m
    R_TH = np.sqrt(np.outer(f_th_vec, f_th_vec)) * r_th
    R_phys = R_CV + R_SN + R_Z + R_M + R_TH
    np.fill_diagonal(R_phys, 1.0)
    assert np.all(np.linalg.eigvalsh(R_phys) > 0.5)

    # Elevated photo-z correlation for Config F (unified DESI direct calibration, Fisher+26)
    r_z_F = np.maximum(r_z, 0.50); np.fill_diagonal(r_z_F, 1.0)
    R_phys_F = R_CV + R_SN + np.sqrt(np.outer(f_z_vec, f_z_vec)) * r_z_F + R_M + R_TH
    np.fill_diagonal(R_phys_F, 1.0)
    assert np.all(np.linalg.eigvalsh(R_phys_F) > 0.5)

    R_sky05 = np.eye(5) + 0.5 * (f_geo_5 - np.eye(5))

    print("Derived 5x5 Physical Cross-Survey Correlation Matrix R_phys (min eig = {:.4f}):".format(
        float(np.min(np.linalg.eigvalsh(R_phys)))
    ))
    for i in range(5):
        print(f"  {names_5[i]:<12}: " + " ".join(f"{R_phys[i,j]:.3f}" for j in range(5)))

    wl_configs = [
        ("A. CS Fiducial (DES Y6 NLA)",        [0.798, 0.791, 0.824, 0.813, 0.804], [0.0145, 0.029, 0.037, 0.018,  0.0185], R_phys),
        ("B. CS Fiducial (DES Y6 TATT)",       [0.783, 0.791, 0.824, 0.813, 0.804], [0.017,  0.029, 0.037, 0.018,  0.0185], R_phys),
        ("C. CS Fixed-mnu Harmonized",         [0.803, 0.791, 0.824, 0.813, 0.804], [0.014,  0.029, 0.037, 0.018,  0.0185], R_phys),
        ("D. CS Free-Baryons (DES AGN)",       [0.807, 0.791, 0.824, 0.813, 0.804], [0.018,  0.029, 0.037, 0.018,  0.0185], R_phys),
        ("E. DES Y6 3x2pt + 4 CS surveys",     [0.789, 0.791, 0.824, 0.813, 0.804], [0.012,  0.029, 0.037, 0.018,  0.0185], R_phys),
        ("F. Unified DESI Photo-z (Fisher26)", [0.803, 0.791, 0.824, 0.808, 0.815], [0.014,  0.029, 0.037, 0.0195, 0.018],  R_phys_F),
    ]

    cmb_refs = {
        "SPA":    (0.8380, 0.0130),
        "PR4":    (0.8190, 0.0140),
        "SPA_D2": (S8_sd2, sig_sd2_r15),
        "DESI_C": (0.8196, 0.0090),
        "Unl01":  (0.8220, 0.0180),
        "Unl06":  (0.7950, 0.0220),
    }

    print(f"\n{'Configuration':<35} {'Cov':>7} {'S8 +- sig':>15} {'Q/4':>5} {'p':>6} {'I2%':>5} {'tau95(1s)':>9} "
          f"{'vsSPA':>6} {'vsPR4':>6} {'vsSPAD2':>7} {'vsUnl01':>7} {'vsUnl06':>7}")
    meta = {}
    for cname, vs, es, Rm in wl_configs:
        res_p = gls_meta(vs, es, Rm)
        meta[cname] = res_p
        assert res_p["I2"] == 0.0 and res_p["p"] > 0.55
        rows_to_print = [("R_phys", res_p)]
        if cname.startswith("C.") or cname.startswith("E."):
            rows_to_print = [("Diag", gls_meta(vs, es, np.eye(5))),
                             ("Sky0.5", gls_meta(vs, es, R_sky05)),
                             ("R_phys", res_p)]
        for ctag, r_ in rows_to_print:
            z = {k: (m - r_["mu"]) / math.sqrt(s**2 + r_["sig"]**2) for k, (m, s) in cmb_refs.items()}
            print(f"{cname:<35} {ctag:>7} {r_['mu']:.4f}+-{r_['sig']:.4f} {r_['Q']:5.2f} {r_['p']:6.3f} "
                  f"{r_['I2']:5.1f} {r_['tau_95_1s']:9.4f} {z['SPA']:+6.2f} {z['PR4']:+6.2f} {z['SPA_D2']:+7.2f} "
                  f"{z['Unl01']:+7.2f} {z['Unl06']:+7.2f}")

    # Adversarial PD Correlation Envelope (uniform floor rho in [0, 0.50] + 5,000 random PD factor+sky matrices, rho_ij <= 0.55)
    print("\n--- Adversarial Positive-Definite Correlation Envelope (5,026 valid PD matrices, rho_ij <= 0.55) ---")
    for cname in ("C. CS Fixed-mnu Harmonized", "E. DES Y6 3x2pt + 4 CS surveys"):
        _, vs, es, _ = [c for c in wl_configs if c[0] == cname][0]
        vs_a, es_a = np.asarray(vs, dtype=float), np.asarray(es, dtype=float)
        ones5 = np.ones(5)
        rng_env = np.random.default_rng(1192026)
        mus, sigs, Qs, ps, z_spa, z_d2 = [], [], [], [], [], []
        # 1) Uniform correlation floor scan
        for rfl in np.linspace(0.0, 0.50, 26):
            R_t = np.maximum(R_phys, rfl); np.fill_diagonal(R_t, 1.0)
            if np.min(np.linalg.eigvalsh(R_t)) > 1e-4:
                Ci = np.linalg.inv(np.outer(es_a, es_a) * R_t)
                den = float(ones5 @ Ci @ ones5)
                m_ = float((ones5 @ Ci @ vs_a) / den); s_ = 1.0 / math.sqrt(den)
                q_ = float((vs_a - m_) @ Ci @ (vs_a - m_))
                mus.append(m_); sigs.append(s_); Qs.append(q_); ps.append(float(stats.chi2.sf(q_, 4)))
                z_spa.append((0.838 - m_) / math.sqrt(0.013**2 + s_**2))
                z_d2.append((S8_sd2 - m_) / math.sqrt(sig_sd2_r15**2 + s_**2))
        # 2) 5,000 random PD correlation matrices preserving exact sky-overlap lower bound
        R_sky_base = R_CV + R_SN
        np.fill_diagonal(R_sky_base, 1.0)
        n_acc = 0
        while n_acc < 5000:
            L = rng_env.uniform(0.0, 0.55, size=(5, 3))
            G = L @ L.T
            d = np.sqrt(np.diag(G))
            R_rand = G / np.outer(d, d)
            w_mix = float(rng_env.uniform(0.0, 0.65))
            R_t = (1.0 - w_mix) * R_sky_base + w_mix * R_rand
            np.fill_diagonal(R_t, 1.0)
            if np.min(np.linalg.eigvalsh(R_t)) > 0.05 and float(np.max(R_t - np.eye(5))) <= 0.55:
                Ci = np.linalg.inv(np.outer(es_a, es_a) * R_t)
                den = float(ones5 @ Ci @ ones5)
                m_ = float((ones5 @ Ci @ vs_a) / den); s_ = 1.0 / math.sqrt(den)
                q_ = float((vs_a - m_) @ Ci @ (vs_a - m_))
                mus.append(m_); sigs.append(s_); Qs.append(q_); ps.append(float(stats.chi2.sf(q_, 4)))
                z_spa.append((0.838 - m_) / math.sqrt(0.013**2 + s_**2))
                z_d2.append((S8_sd2 - m_) / math.sqrt(sig_sd2_r15**2 + s_**2))
                n_acc += 1
        assert min(ps) > 0.35
        print(f"  {cname:<31}: S8 in [{min(mus):.4f}, {max(mus):.4f}], sig in [{min(sigs):.4f}, {max(sigs):.4f}], "
              f"Q in [{min(Qs):.2f}, {max(Qs):.2f}], p in [{min(ps):.3f}, {max(ps):.3f}], "
              f"Z_SPA in [{min(z_spa):.2f}, {max(z_spa):.2f}], Z_SPAD2 in [{min(z_d2):.2f}, {max(z_d2):.2f}]")

    # Corrected 6-survey check (+UNIONS-3500: A_eff=2894 deg^2 at dec > +30 deg; A_NGCnUNIONS=0, A_HSCnUNIONS=43.1 HECTOMAP)
    areas_6 = np.append(areas_5, 2894.0)
    ov_6 = np.zeros((6, 6)); ov_6[:5, :5] = overlap_5; ov_6[5, 5] = 2894.0
    ov_6[4, 5] = ov_6[5, 4] = 43.1  # HECTOMAP only
    f_geo_6 = ov_6 / np.sqrt(np.outer(areas_6, areas_6)); np.fill_diagonal(f_geo_6, 1.0)
    f_CV_6, f_SN_6 = np.append(f_CV_vec, 0.25), np.append(f_SN_vec, 0.35)
    f_z_6, f_m_6, f_th_6 = np.append(f_z_vec, 0.15), np.append(f_m_vec, 0.05), np.append(f_th_vec, 0.20)
    eta_W_6 = np.ones((6, 6)); eta_W_6[:5, :5] = eta_W; eta_W_6[4, 5] = eta_W_6[5, 4] = 0.96
    n_eff_6 = np.append(n_eff_5, 4.96)
    eta_gal_6 = np.minimum.outer(n_eff_6, n_eff_6) / np.sqrt(np.outer(n_eff_6, n_eff_6)) * 0.65
    np.fill_diagonal(eta_gal_6, 1.0)
    r_z_6 = np.eye(6); r_z_6[:5, :5] = r_z; r_z_6[:5, 5] = r_z_6[5, :5] = 0.20
    r_m_6 = np.eye(6); r_m_6[:5, :5] = r_m; r_m_6[:5, 5] = r_m_6[5, :5] = 0.05
    r_th_6 = np.eye(6); r_th_6[:5, :5] = r_th; r_th_6[:5, 5] = r_th_6[5, :5] = 0.45
    R_phys_6 = (np.sqrt(np.outer(f_CV_6, f_CV_6)) * f_geo_6 * eta_W_6
              + np.sqrt(np.outer(f_SN_6, f_SN_6)) * f_geo_6 * eta_gal_6
              + np.sqrt(np.outer(f_z_6,  f_z_6))  * r_z_6
              + np.sqrt(np.outer(f_m_6,  f_m_6))  * r_m_6
              + np.sqrt(np.outer(f_th_6, f_th_6)) * r_th_6)
    np.fill_diagonal(R_phys_6, 1.0)
    for ulbl, uval, uerr in [("UNIONS-3500 Harmonic (2605.13543)", 0.891, 0.0705),
                             ("UNIONS-3500 Config   (2605.13547)", 0.831, 0.0725)]:
        r6 = gls_meta([0.803, 0.791, 0.824, 0.813, 0.804, uval],
                      [0.014, 0.029, 0.037, 0.018, 0.0185, uerr], R_phys_6)
        assert r6["I2"] == 0.0 and r6["p"] > 0.70
        print(f"  6-Survey (+{ulbl}): S8={r6['mu']:.4f}+-{r6['sig']:.4f}, Q={r6['Q']:.2f}/5 (p={r6['p']:.3f}, I2={r6['I2']:.1f}%)")

    # Audit of Pantos & Perivolaropoulos (2026) 2602.12238
    pp_vals = np.array([0.794, 0.789, 0.783, 0.781, 0.747])
    pp_errs = np.array([0.011, 0.012, 0.017, 0.021, 0.026])
    w_pp = 1.0 / pp_errs**2
    mu_pp = float(np.sum(w_pp * pp_vals) / np.sum(w_pp))
    sig_pp = 1.0 / math.sqrt(float(np.sum(w_pp)))
    z_pp = (0.836 - mu_pp) / math.sqrt(0.0125**2 + sig_pp**2)
    assert abs(mu_pp - 0.7865) < 0.0005 and abs(sig_pp - 0.0066) < 0.0003
    z_dk_raw = (0.813 - 0.789) / math.sqrt(0.018**2 + 0.012**2)
    z_dk_fix = (0.813 - 0.803) / math.sqrt(0.018**2 + 0.014**2)
    z_dk_agn = (0.813 - 0.807) / math.sqrt(0.018**2 + 0.018**2)
    print(f"\n--- Audit of Pantos & Perivolaropoulos (2026) 2602.12238 ---")
    print(f"  5-row naive DES IVW reproduced: S8={mu_pp:.4f}+-{sig_pp:.4f} (pub: 0.7865+-0.0066), Z={z_pp:.2f}s (pub: 3.4s)")
    print(f"  DES Y6 vs KiDS-Legacy: raw 3x2pt={z_dk_raw:.2f}s (p={2*stats.norm.sf(z_dk_raw):.3f}), "
          f"fix-mnu CS={z_dk_fix:.2f}s (p={2*stats.norm.sf(z_dk_fix):.3f}), free-AGN CS={z_dk_agn:.2f}s (p={2*stats.norm.sf(z_dk_agn):.3f})")

    # ==========================================================================
    # PILLAR II-B: SHARP LCDM vs w0waCDM CROSS-DIAGNOSTIC
    # ==========================================================================
    print("\n" + "=" * 88)
    print("PILLAR II-B: SHARP LCDM vs w0waCDM CROSS-DIAGNOSTIC (FULL R_phys WL COVARIANCE)")
    print("=" * 88)
    wl_cs_fix = meta["C. CS Fixed-mnu Harmonized"]
    wl_3x2_4cs = meta["E. DES Y6 3x2pt + 4 CS surveys"]
    wl_cs_agn = meta["D. CS Free-Baryons (DES AGN)"]

    bg_rows = [
        ("LCDM: CMB_SPA+kGPA+DESI DR2 (Omori+26)",   0.3014, S8_sd2, sig_sd2_r15),
        ("LCDM: DESI+CMB-nl (2411.12022 Tab II)",    0.3045, 0.8150, 0.0120),
        ("LCDM: DESI+CMB (2411.12022 Tab II)",       0.3056, 0.8196, 0.0090),
        ("w0waCDM: DESI+CMB+Pantheon+ (2411.12022)", 0.3061, 0.8309, 0.0091),
        ("w0waCDM: DESI+CMB+DES-SN5YR (2411.12022)", 0.3142, 0.8353, 0.0092),
        ("w0waCDM: DESI+CMB+Union3 (2411.12022)",    0.3156, 0.8360, 0.0097),
    ]
    print(f"{'Background Model + Data':<43} {'Om':>6} {'S8 +- sig':>15} {'vs CS(fix)':>11} {'vs 3x2+4CS':>11} {'vs CS(AGN)':>11}")
    for lbl, omv, m, s in bg_rows:
        z1 = (m - wl_cs_fix["mu"]) / math.sqrt(s**2 + wl_cs_fix["sig"]**2)
        z2 = (m - wl_3x2_4cs["mu"]) / math.sqrt(s**2 + wl_3x2_4cs["sig"]**2)
        z3 = (m - wl_cs_agn["mu"]) / math.sqrt(s**2 + wl_cs_agn["sig"]**2)
        print(f"{lbl:<43} {omv:6.4f} {m:.4f}+-{s:.4f} {z1:+10.2f}s {z2:+10.2f}s {z3:+10.2f}s")
        if lbl.startswith("LCDM:"):
            assert z1 < 1.1 and z2 < 1.8
        if "DES-SN5YR" in lbl or "Union3" in lbl:
            assert z1 > 2.0 and z2 > 2.7

    # ==========================================================================
    # PILLAR III: MULTI-EPOCH & MULTI-SCALE BAYESIAN + FREQUENTIST MODEL SELECTION
    # ==========================================================================
    print("\n" + "=" * 88)
    print("PILLAR III: MULTI-EPOCH & MULTI-SCALE BAYESIAN + FREQUENTIST MODEL SELECTION")
    print("=" * 88)

    # Propagated S8 error for APS+DESI DR2 (Qu+26: S8^lens=0.829+-0.009, s8=0.829+-0.009, Om=0.300+-0.007)
    sig_S8_aps = 0.829 * math.sqrt((0.009 / 0.829)**2 + 0.125 * (0.007 / 0.300)**2)
    # Rounding sensitivity envelope for 3-digit reporting (s_{S^lens}, s_v in [0.0085, 0.0095])
    sig_S8_aps_lo = 0.829 * math.sqrt(2.0 * (0.0085 / 0.829)**2 - (0.0095 / 0.829)**2 + 0.125 * (0.007 / 0.300)**2)
    sig_S8_aps_hi = 0.829 * math.sqrt(2.0 * (0.0095 / 0.829)**2 - (0.0085 / 0.829)**2 + 0.125 * (0.007 / 0.300)**2)
    print(f"Propagated APS+DESI DR2 S8: 0.829 +- {sig_S8_aps:.4f} (3-digit rounding envelope [{sig_S8_aps_lo:.4f}, {sig_S8_aps_hi:.4f}])")

    # Internal eRASS1 check: Ghirardini+24 cluster counts (0.86+-0.01) vs Lau+25 X-ray Cl (0.80+0.02-0.01)
    z_ero_int = (0.860 - 0.800) / math.sqrt(0.010**2 + 0.015**2)
    print(f"Internal eRASS1 check: Cluster counts (0.86+-0.01) vs X-ray Cl (0.80+0.02-0.01, Lau+25 2410.22397): {z_ero_int:+.2f}s")
    assert z_ero_int > 3.0

    names_8 = [
        "Unlensed CMB (mnu<0.1)", "CMBL + DESI DR2", "DESI DR1 FS+BAO+BBN",
        "unWISE x ACT+PR4", "DESI LRG x ACT+PR4", "Stage-III WL Ensemble",
        "SPT SZ+WL Clusters", "eROSITA eRASS1 Clusters",
    ]
    z_8 = np.array([1100.0, 2.0, 0.7, 0.6, 0.6, 0.5, 0.6, 0.3])
    nl_8 = np.array([False, False, False, False, False, True, False, False])

    y_prim = np.array([0.822, 0.811, 0.836, 0.810, 0.775, wl_cs_fix["mu"], 0.795, 0.860])
    s_prim = np.array([0.018, 0.013, 0.035, 0.015, 0.0205, wl_cs_fix["sig"], 0.029, 0.010])
    y_sens = np.array([0.822, 0.829, 0.836, 0.810, 0.775, wl_3x2_4cs["mu"], 0.795, 0.860])
    s_sens = np.array([0.018, sig_S8_aps, 0.035, 0.015, 0.0205, wl_3x2_4cs["sig"], 0.029, 0.010])

    R_diag = np.eye(8)
    R_cov = np.eye(8)
    R_cov[3, 4] = R_cov[4, 3] = 0.30
    R_cov[1, 3] = R_cov[3, 1] = 0.20
    R_cov[1, 4] = R_cov[4, 1] = 0.20

    for tag, yv, sv, Rmat in [
        ("Primary (kGMV + WL-CS R_phys), Diag",      y_prim, s_prim, R_diag),
        ("Primary (kGMV + WL-CS R_phys), Cov(0.30)", y_prim, s_prim, R_cov),
        ("Sensitivity (APS + 3x2+4CS), Diag",        y_sens, s_sens, R_diag),
        ("Sensitivity (APS + 3x2+4CS), Cov(0.30)",   y_sens, s_sens, R_cov),
    ]:
        C8 = np.outer(sv, sv) * Rmat
        res8 = bayesian_and_freq_models(yv, C8, z_8, nl_8, names_8, ero_idx=7, prior="uniform")
        res7 = bayesian_and_freq_models(yv[:7], C8[:7, :7], z_8[:7], nl_8[:7], names_8[:7], ero_idx=None, prior="uniform")
        top_ero = [row for row in res8["loo"] if "eROSITA" in row[0]][0]
        print(f"\n--- {tag} ---")
        print(f"  8-probe: S8={res8['mu0']:.4f}+-{res8['sig0']:.4f}, chi2={res8['chi2_0']:.2f}/7 (p={res8['p0']:.2e})")
        print(f"    lnB_10={res8['lnB_10']:+.2f} | lnB_20={res8['lnB_20']:+.2f} | lnB_30(lnz)={res8['lnB_30']:+.2f} | "
              f"lnB_3de_0={res8['lnB_3de_0']:+.2f} (d_DE={res8['delta_de']:+.4f}) | "
              f"lnB_40={res8['lnB_40']:+.2f}, lnB_41={res8['lnB_41']:+.2f} | "
              f"M4_any: lnB_4any_0={res8['lnB_4any_0']:+.2f}, lnB_4any_1={res8['lnB_4any_1']:+.2f}")
        print(f"    LOO eROSITA: dchi2={top_ero[1]:.2f} ({100*top_ero[1]/res8['chi2_0']:.1f}% of chi2), t_ext={top_ero[2]:+.2f}s")
        print(f"  7-probe (excl. eRO): S8={res7['mu0']:.4f}+-{res7['sig0']:.4f}, chi2={res7['chi2_0']:.2f}/6 (p={res7['p0']:.3f})")
        print(f"    lnB_10={res7['lnB_10']:+.2f} | lnB_20={res7['lnB_20']:+.2f} | lnB_30(lnz)={res7['lnB_30']:+.2f} | "
              f"lnB_3de_0={res7['lnB_3de_0']:+.2f} (d_DE={res7['delta_de']:+.4f}+-{res7['sig_delta_de']:.4f})")
        assert res8["lnB_40"] > 6.5 and res8["lnB_4any_0"] > 4.5
        assert res7["p0"] > 0.10 and res7["lnB_10"] < 0 and res7["lnB_20"] < 0 and res7["lnB_30"] < 0
        if tag.startswith("Primary"):
            assert res7["lnB_3de_0"] < 0 and res8["lnB_4any_1"] > 1.2

    # Prior-shape (Uniform vs Gaussian/Half-Normal) & Independent 2D (W_ero x W_tau) Prior-Width Grid
    print("\n--- Bayesian Prior-Shape & Independent 2D (W_ero x W_tau) Sensitivity (Primary Cov 0.30) ---")
    C8_pc = np.outer(s_prim, s_prim) * R_cov
    for pr in ("uniform", "gaussian"):
        b8 = bayesian_and_freq_models(y_prim, C8_pc, z_8, nl_8, names_8, ero_idx=7, prior=pr)
        b7 = bayesian_and_freq_models(y_prim[:7], C8_pc[:7, :7], z_8[:7], nl_8[:7], names_8[:7], ero_idx=None, prior=pr)
        print(f"  Prior={pr:<8}: 8p lnB_40={b8['lnB_40']:+.2f}, lnB_41={b8['lnB_41']:+.2f}, lnB_4any_0={b8['lnB_4any_0']:+.2f}, lnB_4any_1={b8['lnB_4any_1']:+.2f} | "
              f"7p lnB_10={b7['lnB_10']:+.2f}, lnB_20={b7['lnB_20']:+.2f}, lnB_30={b7['lnB_30']:+.2f}, lnB_3de_0={b7['lnB_3de_0']:+.2f}")
        assert b8["lnB_41"] > 3.2 and b8["lnB_4any_1"] > 1.2 and b7["lnB_10"] < -1.4 and b7["lnB_3de_0"] < -0.2

    print("  Independent 2D (W_ero x W_tau) Grid — lnB_41 (lnB_4any_1):")
    for w_ero in (0.15, 0.30, 0.60):
        cells = []
        for w_tau in (0.05, 0.10, 0.20):
            bg = bayesian_and_freq_models(y_prim, C8_pc, z_8, nl_8, names_8, ero_idx=7, W_tau=w_tau, W_ero=w_ero, prior="uniform")
            assert bg["lnB_41"] > 2.0
            cells.append(f"W_tau={w_tau:.2f}: {bg['lnB_41']:+.2f} ({bg['lnB_4any_1']:+.2f})")
        print(f"    W_ero={w_ero:.2f} | " + " | ".join(cells))

    # 7-probe prior-width scan (0.5x, 1.0x, 2.0x)
    print("  7-Probe (excl. eRO) Prior-Width Scan (0.5x, 1.0x, 2.0x):")
    for mult in (0.5, 1.0, 2.0):
        b7 = bayesian_and_freq_models(y_prim[:7], C8_pc[:7, :7], z_8[:7], nl_8[:7], names_8[:7], ero_idx=None,
                                      W_tau=0.10*mult, W_d=0.20*mult, W_g=0.10*mult, W_de=0.20*mult, prior="uniform")
        assert b7["lnB_10"] < -1.0 and b7["lnB_20"] < -0.9 and b7["lnB_30"] < -1.4 and b7["lnB_3de_0"] < 0.0
        print(f"    Width {mult:3.1f}x: lnB_10={b7['lnB_10']:+.2f}, lnB_20={b7['lnB_20']:+.2f}, lnB_30={b7['lnB_30']:+.2f}, lnB_3de_0={b7['lnB_3de_0']:+.2f}")

    # ==========================================================================
    # PILLAR IV: PHYSICAL P(k) BARYONIC FEEDBACK vs LINEAR-GROWTH SEPARATION
    # ==========================================================================
    print("\n" + "=" * 88)
    print("PILLAR IV: PHYSICAL P(k) LIMBER PROJECTION, BARYONIC FEEDBACK & LINEAR-GROWTH BOUNDS")
    print("=" * 88)

    bar_models = {
        "DMO (no baryons)":          None,
        "DES Y6 base (T_AGN=7.7)":   (2.45, 0.165, 14.0),
        "BAHAMAS-7.8":               (1.55, 0.180, 14.0),
        "FLAMINGO fgas-8sig":        (1.62, 0.232, 14.0),
        "Siegel+25 / BAHAMAS-8.0":   (1.22, 0.232, 14.0),
        "Illustris-1":               (1.18, 0.375, 13.0),
    }

    k_chk = np.array([0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 5.0])
    print("Mass-Conserving O(k^2) Baryonic Suppression S(k, z=0) = P_hydro / P_DMO:")
    print(f"  {'Model':<25} " + " ".join(f"k={k:<4.1f}" for k in k_chk))
    for nm, pars in bar_models.items():
        s = np.ones_like(k_chk) if pars is None else baryonic_suppression_k2(k_chk, 0.0, *pars)
        print(f"  {nm:<25} " + " ".join(f"{v:6.3f}" for v in s))

    # Build Om-perturbed cosmologies for 3-parameter (ln Om, ln s8, A_IA) Limber Fisher bias
    cp = FlatLCDMCosmology(om_m=0.3014 * 1.015, om_b=0.04822, h=0.6832, n_s=0.9742, sigma8=0.8117)
    cm = FlatLCDMCosmology(om_m=0.3014 / 1.015, om_b=0.04822, h=0.6832, n_s=0.9742, sigma8=0.8117)
    bins_y6 = tomo_bins_des_y6(z_wl)

    def cs_spectra_nla(cosmo, s8_scale=1.0, A_ia=0.5, pars_bar=None):
        chi = cosmo.chi(z_wl)
        dchi_dz = cosmo.c_H0 / cosmo.E(z_wl)
        D_z = cosmo.D(z_wl)
        W_g = [compute_lensing_kernel(cosmo, z_wl, b) for b in bins_y6]
        W_i = [-A_ia * 0.0134 * cosmo.om_m / D_z * b / dchi_dz for b in bins_y6]
        P_grid = np.zeros((len(z_wl), len(ell_wl)))
        for iz, (zv, cv) in enumerate(zip(z_wl, chi)):
            k_arr = (ell_wl + 0.5) / cv
            p = cosmo.P_halofit(k_arr, zv, sigma8_scale=s8_scale)
            if pars_bar is not None:
                p = p * baryonic_suppression_k2(k_arr, zv, *pars_bar)
            P_grid[iz, :] = p
        nb = len(bins_y6)
        C = np.zeros((nb, nb, len(ell_wl)))
        for i in range(nb):
            for j in range(i, nb):
                W_ij = (W_g[i] + W_i[i]) * (W_g[j] + W_i[j])
                C[i, j] = C[j, i] = np.trapezoid(((W_ij / chi**2) * dchi_dz)[:, None] * P_grid, z_wl, axis=0)
        return C

    def fisher_3param_cs(pars_base, true_items, ell_max_bins, n_eff_tot=8.29, sig_e=0.289, f_sky=4031.0/41253.0):
        nb = len(bins_y6)
        N_noise = (sig_e**2) / ((n_eff_tot / nb) * (180.0 * 60.0 / math.pi)**2)
        C0 = cs_spectra_nla(c0, 1.0, 0.5, pars_base)
        dC_s8 = (cs_spectra_nla(c0, 1.01, 0.5, pars_base) - cs_spectra_nla(c0, 0.99, 0.5, pars_base)) / (2.0 * math.log(1.01))
        dC_Om = (cs_spectra_nla(cp, 1.0, 0.5, pars_base) - cs_spectra_nla(cm, 1.0, 0.5, pars_base)) / (2.0 * math.log(1.015))
        dC_IA = (cs_spectra_nla(c0, 1.0, 0.6, pars_base) - cs_spectra_nla(c0, 1.0, 0.4, pars_base)) / 0.2
        C_trues = {nm: cs_spectra_nla(c0, 1.0, 0.5, pt) for nm, pt in true_items}

        dlnl = np.gradient(np.log(ell_wl))
        F = np.zeros((3, 3))
        B = {nm: np.zeros(3) for nm, _ in true_items}
        w_l = np.zeros_like(ell_wl)
        for il, ell in enumerate(ell_wl):
            n_modes = (2.0 * ell + 1.0) * f_sky * ell * dlnl[il]
            pairs = [(i, j) for i in range(nb) for j in range(i, nb) if ell <= math.sqrt(ell_max_bins[i] * ell_max_bins[j])]
            if not pairs:
                continue
            Cobs = C0[:, :, il] + N_noise * np.eye(nb)
            Cov = np.zeros((len(pairs), len(pairs)))
            J = np.zeros((len(pairs), 3))
            for a, (i, j) in enumerate(pairs):
                J[a, 0], J[a, 1], J[a, 2] = dC_Om[i, j, il], dC_s8[i, j, il], dC_IA[i, j, il]
                for b, (m, n) in enumerate(pairs):
                    Cov[a, b] = (Cobs[i, m] * Cobs[j, n] + Cobs[i, n] * Cobs[j, m]) / n_modes
            Cinv = np.linalg.inv(Cov)
            F += J.T @ Cinv @ J
            w_l[il] = float(J[:, 1] @ Cinv @ J[:, 1])
            for nm, _ in true_items:
                diff = np.array([C_trues[nm][i, j, il] - C0[i, j, il] for i, j in pairs])
                B[nm] += J.T @ Cinv @ diff

        Finv = np.linalg.inv(F + np.diag([1.0 / 0.14**2, 0.0, 1.0 / 1.5**2]))
        g_S8 = np.array([0.5, 1.0, 0.0])
        sig_S8_fish = 0.805 * math.sqrt(float(g_S8 @ Finv @ g_S8))
        l_eff = float(np.exp(np.sum(w_l * np.log(ell_wl)) / np.sum(w_l)))
        k_eff = (l_eff + 0.5) / float(c0.chi(0.35))
        return {nm: float(g_S8 @ (Finv @ B[nm])) * 0.805 for nm, _ in true_items}, l_eff, k_eff, sig_S8_fish

    true_items = [
        ("BAHAMAS-7.8",             bar_models["BAHAMAS-7.8"]),
        ("FLAMINGO fgas-8sig",      bar_models["FLAMINGO fgas-8sig"]),
        ("Siegel+25 / BAHAMAS-8.0", bar_models["Siegel+25 / BAHAMAS-8.0"]),
        ("Illustris-1",             bar_models["Illustris-1"]),
    ]
    res_y6, l_y6, k_y6, s_y6 = fisher_3param_cs(bar_models["DES Y6 base (T_AGN=7.7)"], true_items, [350, 520, 750, 950])
    res_dmo_cut, _, _, _     = fisher_3param_cs(None, true_items, [350, 520, 750, 950])
    res_all, l_all, k_all, s_all = fisher_3param_cs(None, true_items, [3000, 3000, 3000, 3000])
    assert 0.005 < s_all < 0.007  # matches DES Y6 limiting stat floor 0.006 (2602.10065 Sec 6.3)

    # CMB Lensing (L in [40, 1000]) & DESI RSD (k in [0.02, 0.20], z=0.7) Fisher bias
    z_cmbl = np.concatenate([np.linspace(0.02, 2.5, 45), np.linspace(2.6, 8.0, 25)])
    chi_cmbl = c0.chi(z_cmbl); dchi_dz_cmbl = c0.c_H0 / c0.E(z_cmbl)
    W_kap = compute_cmbl_kernel(c0, z_cmbl)
    ell_cmbl = np.geomspace(40.0, 1000.0, 35)
    P_c0 = np.array([c0.P_halofit((ell_cmbl + 0.5) / cv, zv) for zv, cv in zip(z_cmbl, chi_cmbl)])
    P_cp = np.array([c0.P_halofit((ell_cmbl + 0.5) / cv, zv, 1.01) for zv, cv in zip(z_cmbl, chi_cmbl)])
    P_cm = np.array([c0.P_halofit((ell_cmbl + 0.5) / cv, zv, 0.99) for zv, cv in zip(z_cmbl, chi_cmbl)])
    kern_k = ((W_kap**2 / chi_cmbl**2) * dchi_dz_cmbl)[:, None]
    Cb = np.trapezoid(kern_k * P_c0, z_cmbl, axis=0)
    dCk = np.trapezoid(kern_k * (P_cp - P_cm) / (2.0 * math.log(1.01)), z_cmbl, axis=0)
    N_L = 1.8e-8 * (1.0 + (ell_cmbl / 350.0)**2.2)
    var_Ck = 2.0 * (Cb + N_L)**2 / ((2.0 * ell_cmbl + 1.0) * 0.40 * ell_cmbl * np.gradient(np.log(ell_cmbl)))
    w_k = (dCk**2) / var_Ck
    L_eff_k = float(np.exp(np.sum(w_k * np.log(ell_cmbl)) / np.sum(w_k)))
    k_eff_k = (L_eff_k + 0.5) / float(c0.chi(1.8))

    k_rsd = np.geomspace(0.02, 0.20, 50)
    Pr0 = c0.P_halofit(k_rsd, 0.7)
    dPr = (c0.P_halofit(k_rsd, 0.7, 1.01) - c0.P_halofit(k_rsd, 0.7, 0.99)) / (2.0 * math.log(1.01))
    wr = (k_rsd**3 * np.gradient(np.log(k_rsd))) / (Pr0 + 2000.0)**2
    k_eff_rsd = float(np.exp(np.sum(wr * (dPr**2) * np.log(k_rsd)) / np.sum(wr * (dPr**2))))

    res_cmbl, res_rsd = {}, {}
    for nm, pars in true_items:
        S_c = np.array([baryonic_suppression_k2((ell_cmbl + 0.5) / cv, zv, *pars) for zv, cv in zip(z_cmbl, chi_cmbl)])
        Ct = np.trapezoid(kern_k * P_c0 * S_c, z_cmbl, axis=0)
        res_cmbl[nm] = 0.814 * float(np.sum(dCk * (Ct - Cb) / var_Ck) / np.sum(w_k))
        Sr = baryonic_suppression_k2(k_rsd, 0.7, *pars)
        res_rsd[nm] = 0.814 * float(np.sum(wr * dPr * Pr0 * (Sr - 1.0)) / np.sum(wr * dPr**2))

    print(f"\nEffective Scales: CS(Y6 cuts) l_eff={l_y6:.0f} (k_eff={k_y6:.2f}, stat+IA sig={s_y6:.4f}), "
          f"CS(all-scales) l_eff={l_all:.0f} (k_eff={k_all:.2f}, stat+IA sig={s_all:.4f}), "
          f"CMBL L_eff={L_eff_k:.0f} (k_eff={k_eff_k:.2f}), RSD k_eff={k_eff_rsd:.2f} h/Mpc")
    print(f"{'Feedback Scenario':<25} {'CS(Y6 vs T7.7)':>15} {'CS(Y6 vs DMO)':>14} {'CS(all vs DMO)':>15} {'CMBL':>9} {'RSD':>9}")
    for nm, _ in true_items:
        print(f"  {nm:<23} {res_y6[nm]:+15.4f} {res_dmo_cut[nm]:+14.4f} {res_all[nm]:+15.4f} {res_cmbl[nm]:+9.5f} {res_rsd[nm]:+9.5f}")

    # Sensitivity slopes alpha_p = |dS8 / d(s1)| evaluated at Siegel+25 / BAHAMAS-8.0 (s1 = 1 - S(1,0) = 0.093 -> scaled to 0.10)
    s1_base = 1.0 - float(baryonic_suppression_k2(1.0, 0.0, *bar_models["DES Y6 base (T_AGN=7.7)"]))
    s1_b80  = 1.0 - float(baryonic_suppression_k2(1.0, 0.0, *bar_models["Siegel+25 / BAHAMAS-8.0"]))
    alpha_WL_cut = -res_y6["Siegel+25 / BAHAMAS-8.0"] / (s1_b80 - s1_base)
    alpha_WL_dmo = -res_dmo_cut["Siegel+25 / BAHAMAS-8.0"] / s1_b80
    alpha_WL_all = -res_all["Siegel+25 / BAHAMAS-8.0"] / s1_b80
    alpha_CMBL   = -res_cmbl["Siegel+25 / BAHAMAS-8.0"] / s1_b80
    alpha_RSD    = -res_rsd["Siegel+25 / BAHAMAS-8.0"] / s1_b80
    alpha_3x2    = 0.50 * alpha_WL_cut + 0.50 * alpha_RSD
    assert alpha_WL_cut / alpha_CMBL > 10.0 and alpha_WL_cut / alpha_RSD > 12.0

    # Exact survey-weighted baryonic response of the 5-survey Stage-III WL CS ensemble:
    #   DES Y6 (fixed T_AGN=7.7, s1_base=0.024), DECADE NGC/SGC (fixed DMO, s1_base=0),
    #   KiDS-Legacy & HSC Y3 (free baryons -> residual sensitivity ~0).
    w_cs = wl_cs_fix["weights"]
    dS8_bar_5cs = (w_cs[0] * (-alpha_WL_cut * (0.100 - s1_base))
                 + (w_cs[1] + w_cs[2]) * (-alpha_WL_dmo * 0.100))
    alpha_5cs_eff = w_cs[0] * alpha_WL_cut + (w_cs[1] + w_cs[2]) * alpha_WL_dmo
    s1_base_5cs   = (w_cs[0] * alpha_WL_cut * s1_base) / alpha_5cs_eff
    w_3x2 = wl_3x2_4cs["weights"]
    alpha_5_3x2_eff = w_3x2[0] * alpha_3x2 + (w_3x2[1] + w_3x2[2]) * alpha_WL_dmo
    s1_base_5_3x2   = (w_3x2[0] * alpha_3x2 * s1_base) / alpha_5_3x2_eff
    dS8_bar_5_3x2   = -alpha_5_3x2_eff * (0.100 - s1_base_5_3x2)

    print(f"\nComputed Baryonic Sensitivity Slopes |dS8 / d(s1)| (s1 = 1 - S(k=1 h/Mpc, z=0)):")
    print(f"  DES Y6 CS (cuts): {alpha_WL_cut:.4f} (at s1=0.10 vs T7.7: {-alpha_WL_cut*(0.10-s1_base):+.4f}; Y6 pub free-AGN shift: +0.009 to +0.010)")
    print(f"  All-scales (DMO): {alpha_WL_all:.4f} (at s1=0.10: {-alpha_WL_all*0.10:+.4f}; DECam 13k Bacco/HMx shift: -0.016 to -0.019)")
    print(f"  3x2pt (cuts+2x2): {alpha_3x2:.4f} (at s1=0.10 vs T7.7: {-alpha_3x2*(0.10-s1_base):+.4f}; Y6 pub 3x2pt free-AGN shift: +0.004)")
    print(f"  CMB lensing:      {alpha_CMBL:.4f} (at s1=0.10: {-alpha_CMBL*0.10:+.4f}; scale-lever ratio CS/CMBL = {alpha_WL_cut/alpha_CMBL:.1f}x)")
    print(f"  DESI RSD:         {alpha_RSD:.4f} (at s1=0.10: {-alpha_RSD*0.10:+.4f}; scale-lever ratio CS/RSD  = {alpha_WL_cut/alpha_RSD:.1f}x)")
    print(f"  5-Survey WL CS weighted residual bias at s1=0.10+-0.02:   {dS8_bar_5cs:+.4f} +- {alpha_5cs_eff*0.020:.4f} (w_DES={w_cs[0]:.2f}, w_DEC={w_cs[1]+w_cs[2]:.2f}, w_KiDS+HSC={w_cs[3]+w_cs[4]:.2f})")
    print(f"  5-Survey (Y6 3x2+4CS) weighted residual bias at s1=0.10:  {dS8_bar_5_3x2:+.4f} +- {alpha_5_3x2_eff*0.020:.4f}")

    # Low-z linear ensembles A & B
    R_A = np.eye(4); R_A[1, 2] = R_A[2, 1] = 0.30
    linA = gls_meta([0.836, 0.810, 0.775, 0.795], [0.035, 0.015, 0.0205, 0.029], R_A)
    R_B = np.eye(3); R_B[0, 1] = R_B[1, 0] = 0.25
    linB = gls_meta([0.834, 0.810, 0.795], [0.018, 0.015, 0.029], R_B)
    print(f"\nLow-z Linear Ensemble A: S8={linA['mu']:.4f}+-{linA['sig']:.4f}, Q={linA['Q']:.2f}/3 (p={linA['p']:.3f})")
    print(f"Low-z Linear Ensemble B: S8={linB['mu']:.4f}+-{linB['sig']:.4f}, Q={linB['Q']:.2f}/2 (p={linB['p']:.3f})")

    # Direct linear vs early-time & WL - Linear comparisons
    for elbl, eres in [("Lin-A", linA), ("Lin-B", linB)]:
        d = eres["mu"] - S8_sd2
        sd = math.sqrt(eres["sig"]**2 + sig_sd2_r15**2)
        frac, sfrac = 100.0 * d / S8_sd2, 100.0 * sd / S8_sd2
        print(f"  {elbl} vs CMB_SPA+kGPA+DESI DR2: dS8={d:+.4f}+-{sd:.4f} ({d/sd:+.2f}s) | {frac:+.2f}%+-{sfrac:.2f}% | 95%CI [{frac-1.96*sfrac:+.1f}%, {frac+1.96*sfrac:+.1f}%]")

    print("  Nonlinear (Stage-III WL R_phys) minus Low-z Linear-Scale Offset:")
    for wlbl, wres in [("WL-CS(fix-mnu)", wl_cs_fix), ("WL(Y6 3x2+4CS)", wl_3x2_4cs), ("WL-CS(free-AGN)", wl_cs_agn)]:
        for llbl, lres in [("Lin-A", linA), ("Lin-B", linB)]:
            d = wres["mu"] - lres["mu"]
            sd = math.sqrt(wres["sig"]**2 + lres["sig"]**2)
            print(f"    {wlbl:<15} - {llbl}: dS8={d:+.4f}+-{sd:.4f} ({d/sd:+.2f}s, {100*d/lres['mu']:+.2f}%+-{100*sd/lres['mu']:.2f}%)")
            assert abs(d / sd) < 1.30

    # Joint 2-parameter physical separation fit in (delta_lin, s1 = 1 - S(k=1, z=0)):
    # Strictly non-overlapping data combinations:
    #   (a) Primary-only CMB refs (Planck PR4, Unlensed CMB): combine CMBL+DESI + Lin-A/B + WL-CS + kSZ/eRO
    #   (b) DESI+CMB anchored refs (LCDM CMB_SPA+kGPA+DESI, w0waCDM DESI+CMB+DES-SN5YR):
    #       use strictly non-CMBL-auto low-z probes (Lin-A/B + WL-CS + kSZ/eRO) to avoid double-counting CMBL+DESI!
    print("\n--- Joint 2-Parameter Physical Fit: Scale-Independent Linear Shift delta_lin vs Baryonic Suppression s1 ---")
    for bg_lbl, S8_ref, sig_ref, include_cmbl in [
        ("LCDM: Planck PR4 HiLLiPoP (primary only)", 0.8190, 0.0140, True),
        ("LCDM: Unlensed CMB mnu<0.1 (primary only)",0.8220, 0.0180, True),
        ("LCDM: CMB_SPA+kGPA+DESI DR2 (no-dup LSS)", S8_sd2, sig_sd2_r15, False),
        ("w0waCDM: DESI+CMB+DES-SN5YR (no-dup LSS)", 0.8353, 0.0092, False),
    ]:
        # Residual of 5-survey WL-CS & (Y6 3x2+4CS) after subtracting kSZ+eROSITA baryonic bias (s1=0.10+-0.02)
        res_cs = (wl_cs_fix["mu"] - S8_ref) - dS8_bar_5cs
        sres_cs = math.sqrt(wl_cs_fix["sig"]**2 + sig_ref**2 + (alpha_5cs_eff * 0.020)**2)
        res_E = (wl_3x2_4cs["mu"] - S8_ref) - dS8_bar_5_3x2
        sres_E = math.sqrt(wl_3x2_4cs["sig"]**2 + sig_ref**2 + (alpha_5_3x2_eff * 0.020)**2)
        # Required s1 for DES Y6 CS (fixed T_AGN=7.7, 0.803+-0.014) alone if delta_lin=0:
        s1_req_y6 = s1_base - (0.803 - S8_ref) / alpha_WL_cut
        ss1_req_y6 = math.sqrt(0.014**2 + sig_ref**2) / alpha_WL_cut
        print(f"  {bg_lbl}:")
        print(f"    Baryon-corrected WL residual (s1=0.10+-0.02): CS={res_cs:+.4f}+-{sres_cs:.4f} ({res_cs/sres_cs:+.2f}s) | "
              f"3x2+4CS={res_E:+.4f}+-{sres_E:.4f} ({res_E/sres_E:+.2f}s) | req s1(Y6 CS, dlin=0)={100*s1_req_y6:.1f}+-{100*ss1_req_y6:.1f}%")
        for ltag, lres in [("Lin-A", linA), ("Lin-B", linB)]:
            rows_y, rows_H, diag_v = [], [], []
            if include_cmbl:
                rows_y.append(0.811 - S8_ref); rows_H.append([S8_ref, -alpha_CMBL]); diag_v.append(0.013**2)
            rows_y.append(lres["mu"] - S8_ref); rows_H.append([S8_ref, -alpha_RSD]); diag_v.append(lres["sig"]**2)
            rows_y.append((wl_cs_fix["mu"] - S8_ref) - alpha_5cs_eff * s1_base_5cs)
            rows_H.append([S8_ref, -alpha_5cs_eff]); diag_v.append(wl_cs_fix["sig"]**2)
            rows_y.append(0.100); rows_H.append([0.0, 1.0]); diag_v.append(0.020**2)
            yv = np.array(rows_y); H = np.array(rows_H); m_lss = len(rows_y) - 1
            Cj = np.diag(diag_v)
            Cj[:m_lss, :m_lss] += sig_ref**2  # shared reference uncertainty across LSS-ref differences
            Cj_inv = np.linalg.inv(Cj)
            Cth = np.linalg.inv(H.T @ Cj_inv @ H)
            th = Cth @ (H.T @ Cj_inv @ yv)
            chi2_j = float((yv - H @ th) @ Cj_inv @ (yv - H @ th))
            df_j = len(rows_y) - 2
            dlin_p, sdlin_p = 100.0 * th[0], 100.0 * math.sqrt(Cth[0, 0])
            print(f"    Joint 2p ({ltag}+WL-CS+kSZ): delta_lin={dlin_p:+.2f}%+-{sdlin_p:.2f}% ({th[0]/math.sqrt(Cth[0,0]):+.2f}s, "
                  f"95%CL sup < {max(0.0, -(dlin_p - 1.96*sdlin_p)):.1f}%), s1={100*th[1]:.1f}%+-{100*math.sqrt(Cth[1,1]):.1f}%, chi2={chi2_j:.2f}/{df_j}")
            if "CMB_SPA+kGPA+DESI" in bg_lbl:
                assert abs(th[0] / math.sqrt(Cth[0, 0])) < 0.70
            if "w0waCDM" in bg_lbl:
                assert th[0] / math.sqrt(Cth[0, 0]) < -1.50

    elapsed = time.time() - t0
    print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
