#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-004630:
Reconciling holographic-QCD and GPD extractions of the proton gluon gravitational
form factors with lattice QCD in MSbar(mu = 2 GeV).

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network access.
Data: Verbatim primary published tables embedded directly in-memory (zero file/network reads):
  - world_jpsi_diff_145.csv: 97 J/psi-007 (2207.05212) + 27 GlueX (2304.03845) + 21 CLAS12 (2602.22128)
  - world_jpsi_tot_28.csv:   18 GlueX (2304.03845) + 10 CLAS12 (2602.22128)
  - hackett_2310_08484_34bin.npz: 34-bin Hackett-Pefkou-Shanahan (2310.08484) means & 67x67 covariances

Reproduces EVERY numerical result and asserts EVERY key claim in SOLUTION.md.
"""
import base64
import csv
import io
import time
import zlib
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize
from scipy.special import gamma as sp_gamma, loggamma

# ---------------------------------------------------------------------------
# Physical constants & published external benchmarks
# ---------------------------------------------------------------------------
M_N = 0.938272088
M_JPSI = 3.096900
ALPHA_EM_0 = 1.0 / 137.035999
ALPHA_EM_GUO = 1.0 / 133.0
GEV2_TO_NB = 389379.3721
HBAR_C_FM = 0.1973269804
ZETA3 = 1.2020569031595942
PSI_NR2 = 1.0952 / (4.0 * np.pi)

# Per-experiment correlated normalization systematics:
#   J/psi-007 (2207.05212): 4.0%
#   GlueX (2304.03845): 19.5%
#   CLAS12 (2602.22128v2 Table 1): sqrt(4.00^2 + 10.39^2 + 1.20^2)% = 11.198%
SCALE_SYST = {
    "jpsi007": 0.040,
    "gluex": 0.195,
    "clas12": float(np.sqrt(4.00**2 + 10.39**2 + 1.20**2) / 100.0),
}
CT18_AG0 = (0.414, 0.008)

# ETMC 2026 (arXiv:2607.20337), 4-spacing continuum physical-m_pi Q^2=0, Nf=2+1+1, MSbar(2 GeV)
ETMC = {
    "Ag0": 0.372, "Ag0_err": float(np.sqrt(0.030**2 + 0.008**2 + 0.016**2)),
    "Aq0": 0.623, "Aq0_err": float(np.sqrt(0.046**2 + 0.021**2 + 0.001**2)),
    "Ac0": 0.025, "Ac0_err": float(np.sqrt(0.010**2 + 0.006**2 + 0.003**2)),
    "Bg0": 0.047, "Bg0_err": float(np.sqrt(0.044**2 + 0.108**2 + 0.064**2 + 0.015**2)),
    "Bq0": -0.028, "Bq0_err": float(np.sqrt(0.037**2 + 0.016**2 + 0.031**2)),
}

# Cao, Guo, Li, Yao (arXiv:2411.13398, 2507.05375) physical-m_pi dispersive RG-invariant benchmarks
CGL = {"Dtot0": -3.38, "Dtot0_err": 0.345, "r_Theta": 0.97, "r_Theta_err": 0.03,
       "r_mass": 0.70, "r_mass_err": 0.035, "r_mech": 0.72, "r_mech_err": 0.085}

# Embedded verbatim primary published tables (zlib + base64; zero external file reads):
#   - 145 diff pts: J/psi-007 (2207.05212, 97) + GlueX (2304.03845, 27) + CLAS12 (2602.22128, 21)
#   - 28 total pts: GlueX (2304.03845, 18) + CLAS12 (2602.22128, 10)
#   - 34-bin Hackett-Pefkou-Shanahan (2310.08484) lattice means & 67x67 covariances
_EMBED_DIFF_145_B64 = (
    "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"
    "8vEp6n82+GHX"
)
_EMBED_TOT_28_B64 = (
    "eNpdk2uO2zAMhP8vsDcxBFMvkgfoOQK3WKQLJG1Rp+j29iWHdqTWQBg4/DQSR5O3jx/Lp8t1u983+759t/L1fdnfr/ft8u3zsj+2"
    "x7L/2R+Xn9vv15fr7dfbxyIpqxf7FFnWtNbilbLXzAOrHIik1q1HpYMIrg+ut0AkcbVergriqIOTEogkdY2SoVdxBnrqqb0Eoolc"
    "bgXWINcmjBSEpuwKOBVIksEUXqfngDVVB6tAUhiLdCxqLRBN3edhwvAVG9SBcQlCk/jmbYWQ/K+mFATZ79br4m5DcszsPQ3CCrmG"
    "wD8i/Xdba2c+IKu4EoGFlEv4NKG1HZDVVhcyz7GzAu08oT3r/JwrbHwfTmWYQOt8GmsEZNVWJWog4VajCQxNK+QmGQiGIgRlSFqH"
    "T4iStSk1Ra7gLdUZLe2EKFUfkNW3L7WeIf1y23byrNd2hN7i6kPgtkpUmjiWM9K4gBrpo6AnThmIxdX1kMGVAcuTsnyWIBQBLQzj"
    "YebKE1Y6CMueBxN/N4SZaII6+hY8T1v4xnIG6UlJBnLEjSV2ROhaeXKEqJ6Js/cYg2JXoRnMejB2NANzCTG3p1CeyXZClicnMXN3"
    "vK7t9eUvI/QDeQ=="
)
_EMBED_HACKETT_NPZ_B64 = (
    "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"
    "dwzA"
)


# ---------------------------------------------------------------------------
# Data loading & kinematics (100% self-contained in-memory)
# ---------------------------------------------------------------------------
def load_all_data():
    diff_txt = zlib.decompress(base64.b64decode(_EMBED_DIFF_145_B64)).decode("utf-8")
    diff = []
    for r in csv.DictReader(io.StringIO(diff_txt)):
        exp = r["exp"]
        E = float(r["E_gamma"]); mt = float(r["minus_t"]); y = float(r["dsdt_nb"])
        st = float(r["stat"]); sy = float(r["syst_raw"])
        tot = float(np.hypot(st, sy))
        if exp == "clas12":
            sy_u = float(np.sqrt(max(0.0, sy**2 - (SCALE_SYST["clas12"] * y)**2)))
            pt_err = float(np.hypot(st, sy_u))
        else:
            pt_err = tot
        s = M_N**2 + 2.0 * M_N * E
        t = -mt
        xi = (M_JPSI**2 - t) / (2.0 * (s - M_N**2) - M_JPSI**2 + t)
        eta = M_JPSI**2 / (2.0 * (s - M_N**2) - M_JPSI**2 + t)
        diff.append({"exp": exp, "E": E, "mt": mt, "y": y, "stat": st, "syst_raw": sy,
                     "tot_raw": tot, "pt_err": pt_err, "s": s, "xi": xi, "eta": eta})
    assert len(diff) == 145

    tot_txt = zlib.decompress(base64.b64decode(_EMBED_TOT_28_B64)).decode("utf-8")
    tot_cs = []
    for r in csv.DictReader(io.StringIO(tot_txt)):
        exp = r["exp"]; E = float(r["E_gamma"]); y = float(r["sigma_nb"])
        st = float(r["stat"]); sy = float(r["syst_raw"])
        if exp == "clas12":
            sy_u = float(np.sqrt(max(0.0, sy**2 - (SCALE_SYST["clas12"] * y)**2)))
            pt_err = float(np.hypot(st, sy_u))
        else:
            pt_err = float(np.hypot(st, sy))
        tot_cs.append({"exp": exp, "E": E, "y": y, "pt_err": pt_err})
    assert len(tot_cs) == 28

    z = np.load(io.BytesIO(zlib.decompress(base64.b64decode(_EMBED_HACKETT_NPZ_B64))))
    lat = {
        "mt": z["minus_t"], "mt_D": z["minus_t"][1:],
        "Ag": z["AgDg_mean"][:34], "Dg": z["AgDg_mean"][34:],
        "AgDg": z["AgDg_mean"], "AgDg_cov": z["AgDg_cov"],
        "Aq": z["AqDq_mean"][:34], "Dq": z["AqDq_mean"][34:],
        "AqDq": z["AqDq_mean"], "AqDq_cov": z["AqDq_cov"],
    }
    return diff, tot_cs, lat


def t_bounds(E):
    s = M_N**2 + 2.0 * M_N * E
    lamK = s**2 + M_JPSI**4 + M_N**4 - 2*s*M_JPSI**2 - 2*s*M_N**2 - 2*M_JPSI**2*M_N**2
    qcm = (s - M_N**2) / (2.0 * np.sqrt(s))
    qp = np.sqrt(lamK) / (2.0 * np.sqrt(s))
    Ep = (s + M_JPSI**2 - M_N**2) / (2.0 * np.sqrt(s))
    return M_JPSI**2 - 2*qcm*Ep + 2*qcm*qp, M_JPSI**2 - 2*qcm*Ep - 2*qcm*qp


# ---------------------------------------------------------------------------
# 1-, 2-, 3-Loop MSbar Singlet Evolution (ETMC 2607.20337 App. C) & NLO WCs
# ---------------------------------------------------------------------------
def beta_coeffs(nf):
    b0 = 11.0 - (2.0 / 3.0) * nf
    b1 = 102.0 - (38.0 / 3.0) * nf
    b2 = 2857.0 / 2.0 - (5033.0 / 18.0) * nf + (325.0 / 54.0) * nf**2
    return b0, b1, b2


def alpha_s_run(mu, mu_ref=2.0, alpha_ref=0.305, nf=4, nloop=3):
    if abs(mu - mu_ref) < 1e-14:
        return float(alpha_ref)
    bs = beta_coeffs(nf)[:nloop]
    a0 = alpha_ref / (4.0 * np.pi)
    t_end = np.log((mu / mu_ref) ** 2)
    sol = solve_ivp(lambda t, y: [-(y[0]**2) * sum(b * y[0]**k for k, b in enumerate(bs))],
                    [0.0, t_end], [a0], rtol=1e-12, atol=1e-14)
    return float(sol.y[0, -1] * 4.0 * np.pi)


def gamma_singlet_msbar(nf, nloop=3):
    g0_qq = 64.0 / 9.0; g0_gg = (4.0 / 3.0) * nf
    g1_qq = 23488.0 / 243.0 - (832.0 / 81.0) * nf; g1_gg = (1222.0 / 81.0) * nf
    g2_qq = (11028416.0 / 6561.0 + (2560.0 / 81.0) * ZETA3
             + (-269776.0 / 2187.0 - (5120.0 / 27.0) * ZETA3) * nf - (2272.0 / 243.0) * nf**2)
    g2_gg = (670871.0 / 2187.0 - (5200.0 / 27.0) * ZETA3) * nf - (17660.0 / 729.0) * nf**2
    return [np.array([[g0_qq, -g0_gg], [-g0_qq, g0_gg]]),
            np.array([[g1_qq, -g1_gg], [-g1_qq, g1_gg]]),
            np.array([[g2_qq, -g2_gg], [-g2_qq, g2_gg]])][:nloop]


def evolution_matrix(mu, mu0=2.0, nf=4, nloop=3, alpha_ref=0.305, mu_ref=2.0):
    if abs(mu - mu0) < 1e-14:
        return np.eye(2)
    bs = beta_coeffs(nf)[:nloop]
    Gs = gamma_singlet_msbar(nf, nloop=nloop)
    a0 = alpha_s_run(mu0, mu_ref=mu_ref, alpha_ref=alpha_ref, nf=nf, nloop=nloop) / (4.0 * np.pi)
    t_end = np.log((mu / mu0) ** 2)

    def rhs(t, y):
        a = y[0]; E = y[1:].reshape(2, 2)
        da = -(a**2) * sum(b * a**k for k, b in enumerate(bs))
        G = sum((a**(k + 1)) * Gk for k, Gk in enumerate(Gs))
        return np.concatenate(([da], (-0.5 * (G @ E)).ravel()))

    sol = solve_ivp(rhs, [0.0, t_end], np.concatenate(([a0], np.eye(2).ravel())), rtol=1e-12, atol=1e-14)
    return sol.y[1:, -1].reshape(2, 2)


def effective_wilson_at_mu0(mu_F, mu0=2.0, m_c=1.54845, nf=4, nloop=3, alpha_ref=0.305, order="NLO"):
    als = alpha_s_run(mu_F, mu_ref=mu0, alpha_ref=alpha_ref, nf=nf, nloop=nloop)
    if order == "LO":
        cq, cg = 0.0, als * 1.25
    else:
        L = np.log((m_c / mu_F) ** 2)
        cg = als * (1.25 + als * (-0.369 - (55.0 / (16.0 * np.pi)) * L))
        cq = als * (als * (-0.891 + (10.0 / (9.0 * np.pi)) * L))
    E = evolution_matrix(mu_F, mu0=mu0, nf=nf, nloop=nloop, alpha_ref=alpha_ref, mu_ref=mu0)
    C_eff = E.T @ np.array([cq, cg])
    return float(C_eff[0]), float(C_eff[1]), als, E


# ---------------------------------------------------------------------------
# Holographic QCD: Soft-wall, mz19, mz22, and All-Spin Mellin-Barnes (2607.25099)
# ---------------------------------------------------------------------------
def _hyp2f1_vec(a, b, c, z, nmax=140):
    term = np.ones(np.broadcast_shapes(np.shape(a), np.shape(b), np.shape(c), np.shape(z)), dtype=np.complex128)
    total = term.copy()
    for k in range(1, nmax):
        term = term * (a + k - 1.0) * (b + k - 1.0) / (k * (c + k - 1.0)) * z
        total += term
        if k > 15 and np.max(np.abs(term) / np.maximum(np.abs(total), 1e-30)) < 1e-13:
            break
    return total


def softwall_Ag_j2(minus_t, Ag0, kN, tau=3.0):
    mt = np.asarray(minus_t, dtype=float)
    aK = mt / (8.0 * kN**2)
    j = 2.0; Delta = 4.0
    c0 = aK + 1.0 + tau; c1 = c0 + 1.0
    a0 = aK; b0 = tau - 1.0; b1 = tau
    H0 = np.real((2.0**(-a0)) * _hyp2f1_vec(a0, c0 - b0, c0, 0.5))
    H1 = np.real((2.0**(-a0)) * _hyp2f1_vec(a0, c1 - b1, c1, 0.5))
    log_T0 = np.log(tau - 1.0) - loggamma(tau) - loggamma(c0) + (1.0 - Delta)*np.log(2.0) + loggamma(b0) + loggamma(tau + 1.0)
    log_T1 = -loggamma(tau) - loggamma(c1) + (1.0 - Delta)*np.log(2.0) + loggamma(b1) + loggamma(tau + 2.0)
    log_pre = (-2.0 + Delta)*np.log(2.0) + loggamma(aK + 2.0)
    return Ag0 * np.real(np.exp(log_pre + log_T0) * H0 + np.exp(log_pre + log_T1) * H1)


def _make_sinh_nodes(n_pts=112, alpha=0.40, u_max=4.6):
    us, ws = np.polynomial.legendre.leggauss(n_pts)
    us = u_max * us; ws = u_max * ws
    return alpha * np.sinh(us), alpha * np.cosh(us) * ws


_NUS, _DNUS = _make_sinh_nodes(n_pts=112, alpha=0.40, u_max=4.6)


def dsdt_mb_vec(E_arr, mt_arr, lam=8.13, NV2=5.27e-5, Ag0=0.414, kN=0.388, mS=0.630,
                alpha_D=1.0, kV=1.038, tau=3.0, c_B=1.65):
    E = np.asarray(E_arr, dtype=float)[:, None]
    mt = np.asarray(mt_arr, dtype=float)[:, None]
    s = M_N**2 + 2.0 * M_N * E
    t = -mt
    eta = M_JPSI**2 / (2.0 * (s - M_N**2) - M_JPSI**2 + t)
    zS = alpha_D * 4.0 * M_N**2 * (eta**2) / (mt + mS**2)
    if np.any(zS >= 0.98) or np.any(zS < -0.98):
        return np.full(len(E_arr), 1e12)
    j0 = 2.0 - 2.0 / np.sqrt(lam)
    c_use = max(c_B, max(j0, 1.5) + 0.12)
    if c_use >= 1.92:
        c_use = 0.5 * (max(j0, 1.5) + 2.0)
    j = (c_use + 1j * _NUS)[None, :]
    Delta = 2.0 + np.sqrt(2.0 * np.sqrt(lam) * (j - j0))
    sig = ((s / (kN**2)) ** j) * (np.cos(0.5 * np.pi * j) / np.sin(0.5 * np.pi * j) + 1j)
    jpD2 = 0.5 * (j + Delta)
    log_IV = np.log(np.sqrt(NV2) / (2.0 * Delta)) + loggamma(jpD2) + (j + 10.0 - 3.0 * Delta) * np.log(kV / kN)
    aK = mt / (8.0 * kN**2)
    c0 = aK + 0.5 * j + tau; c1 = c0 + 1.0
    a0 = 2.0 + aK - 0.5 * Delta; b0 = 0.5 * j + tau - 0.5 * Delta; b1 = b0 + 1.0
    H0 = (2.0 ** (-a0)) * _hyp2f1_vec(a0, c0 - b0, c0, 0.5)
    H1 = (2.0 ** (-a0)) * _hyp2f1_vec(a0, c1 - b1, c1, 0.5)
    log_T0 = np.log(tau - 1.0) - loggamma(tau) - loggamma(c0) + (1.0 - Delta)*np.log(2.0) + loggamma(b0) + loggamma(0.5*j + tau + 0.5*Delta - 2.0)
    log_T1 = -loggamma(tau) - loggamma(c1) + (1.0 - Delta)*np.log(2.0) + loggamma(b1) + loggamma(0.5*j + tau + 0.5*Delta - 1.0)
    log_Ag_pre = np.log(Ag0) + (-2.0 + Delta)*np.log(2.0) + loggamma(aK + 0.5*Delta)
    IV_Ag = np.exp(log_IV + log_Ag_pre + log_T0) * H0 + np.exp(log_IV + log_Ag_pre + log_T1) * H1
    dh = _hyp2f1_vec(-0.5 * j, 0.5 * (1.0 - j), 0.5 - j, zS)
    M_val = ((-0.25) * sig * IV_Ag * dh) @ _DNUS
    s1 = s[:, 0]
    return (np.abs(M_val) ** 2) / (16.0 * np.pi * (s1 - M_N**2) ** 2) * GEV2_TO_NB


def sigma_mb_vec(E_arr, n_t=6, **kw):
    xs, ws = np.polynomial.legendre.leggauss(n_t)
    all_E, all_mt, dts = [], [], []
    for E in E_arr:
        tmin, tmax = t_bounds(E)
        ts = 0.5 * (tmin + tmax) + 0.5 * (tmin - tmax) * xs
        all_E.append(np.full(n_t, E)); all_mt.append(-ts); dts.append(0.5 * (tmin - tmax) * ws)
    ds = dsdt_mb_vec(np.concatenate(all_E), np.concatenate(all_mt), **kw).reshape(len(E_arr), n_t)
    return np.sum(ds * np.array(dts), axis=1)


def _F_mz19(s, t):
    M = M_JPSI; m = M_N
    return (1.0 / (4096.0 * M**2)) * (
        -9.0*M**10 + M**8*(-32.0 + 68.0*m**2 + 28.0*s + 37.0*t)
        + 2.0*M**6*(256.0*m**4 + 8.0*m**2*(32.0*s - 3.0*t) + t*(56.0 - 40.0*s - 29.0*t))
        + 2.0*M**4*(-136.0*m**6 + 64.0*s**2 - 56.0*s**3 + 8.0*m**4*(8.0 + 27.0*s - 64.0*t)
                    + 3.0*t**2*(-24.0 + 7.0*t) + 4.0*s*t*(-4.0 + 9.0*t)
                    - 4.0*m**2*(6.0*s**2 + 32.0*s*(1.0 + 4.0*t) + t*(-4.0 + 25.0*t)))
        + M**2*(144.0*m**8 + 144.0*s**4 - 192.0*s**2*t + 96.0*s**3*t - 16.0*s*(-4.0 + t)*t**2
                + (80.0 - 13.0*t)*t**3 + 96.0*m**6*(-6.0*s + 7.0*t)
                + 32.0*m**4*(27.0*s**2 - 6.0*t - 39.0*s*t + 8.0*t**2)
                + 16.0*m**2*(-36.0*s**3 + 30.0*s**2*t + 24.0*s*t*(1.0 + 2.0*t) + t**2*(-4.0 + 17.0*t)))
        - t*(2.0*m**2 - 2.0*s - t)*(64.0*m**4 + 8.0*m**6 - 8.0*s**3 + 76.0*m**4*t - 16.0*t**2
                                    - 90.0*m**2*t**2 + t**3 + 4.0*s**2*(16.0 + 6.0*m**2 + 3.0*t)
                                    - 2.0*s*(12.0*m**4 + 3.0*t**2 + m**2*(64.0 + 44.0*t)))
    )


def dsdt_mz19(E, mt, mA, C0, mC, Ag0=0.414, Ne=7.768):
    s = M_N**2 + 2.0*M_N*E; t = -mt
    eta = M_JPSI**2 / (2.0*(s - M_N**2) - M_JPSI**2 + t)
    A = Ag0 / (1.0 + mt / mA**2)**3; D = 4.0*C0 / (1.0 + mt / mC**2)**3
    return (Ne**2) / (64.0*np.pi*(s - M_N**2)**2) * ((A + eta**2 * D)**2 / (4.0*M_N**2*Ag0**2)) * _F_mz19(s, t) * (2.0*mt + 8.0*M_N**2)


def dsdt_mz22(E, mt, mA, C0, mC, Ag0=0.414, Ne=2.311):
    s = M_N**2 + 2.0*M_N*E; t = -mt
    eta = M_JPSI**2 / (2.0*(s - M_N**2) - M_JPSI**2 + t)
    A = Ag0 / (1.0 + mt / mA**2)**3; D = 4.0*C0 / (1.0 + mt / mC**2)**3
    return (Ne**2) / (64.0*np.pi*(s - M_N**2)**2) * ((A + eta**2 * D)**2 / Ag0**2) * ((s - M_N**2)**4 / 16.0) * 8.0


def dsdt_sw_j2(E, mt, kN, mS, norm_sq, Ag0=0.414, alpha_D=1.0):
    s = M_N**2 + 2.0*M_N*E; t = -mt
    eta = M_JPSI**2 / (2.0*(s - M_N**2) - M_JPSI**2 + t)
    Ag = softwall_Ag_j2(mt, Ag0, kN)
    Dg = -alpha_D * (4.0*M_N**2 / 3.0) * Ag / (mt + mS**2)
    M2 = (s / (kN**2))**2 * (Ag + eta**2 * Dg)
    return norm_sq * (M2**2) / (16.0*np.pi*(s - M_N**2)**2)


def chi2_nuis(yp, yo, err, exps, use_nuis=True):
    if not use_nuis:
        return float(np.sum(((yo - yp) / err)**2)), {}
    tot = 0.0; sc = {}
    for e in ("jpsi007", "gluex", "clas12"):
        m = (exps == e)
        if not np.any(m): continue
        w = 1.0 / (err[m]**2); is2 = 1.0 / (SCALE_SYST[e]**2)
        sh = (np.sum(w * yo[m] * yp[m]) + is2) / (np.sum(w * yp[m]**2) + is2)
        sc[e] = float(sh)
        tot += float(np.sum(w * (yo[m] - sh * yp[m])**2) + ((sh - 1.0) / SCALE_SYST[e])**2)
    return tot, sc


def fit_hess(obj, p0, bounds, n_obs):
    res = minimize(obj, p0, method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-11, "gtol": 1e-7})
    p = res.x; f0 = obj(p); n_p = len(p)
    H = np.zeros((n_p, n_p)); eps = np.maximum(1e-3 * np.abs(p), 5e-4)
    for i in range(n_p):
        ei = np.zeros(n_p); ei[i] = eps[i]
        H[i, i] = (obj(p + ei) - 2*f0 + obj(p - ei)) / eps[i]**2
        for j in range(i + 1, n_p):
            ej = np.zeros(n_p); ej[j] = eps[j]
            H[i, j] = H[j, i] = (obj(p+ei+ej) - obj(p+ei-ej) - obj(p-ei+ej) + obj(p-ei-ej)) / (4*eps[i]*eps[j])
    cov = 2.0 * np.linalg.inv(H)
    return p, np.sqrt(np.maximum(0.0, np.diag(cov))), cov, float(f0), n_obs - n_p


# ---------------------------------------------------------------------------
# NLO GPD + Radyushkin DD Imaginary Part + Analytic CFF Covariance
# ---------------------------------------------------------------------------
def radyushkin_im_re_ratio(xi_arr, alpha_p, beta_p, b_prof):
    xi = np.asarray(xi_arr, dtype=float)
    p = 1.0 - alpha_p; q = beta_p
    norm_f = sp_gamma(p + q + 2.0) / (sp_gamma(p + 1.0) * sp_gamma(q + 1.0))
    c_prof = sp_gamma(2*b_prof + 2.0) / ((2.0**(2*b_prof + 1.0)) * (sp_gamma(b_prof + 1.0)**2))
    us, ws = np.polynomial.legendre.leggauss(48)
    us = 0.5*(us + 1.0); ws = 0.5*ws
    bmax = 2.0*xi[:, None] / (1.0 + xi[:, None])
    beta = bmax * us[None, :]
    alpha = 1.0 - beta / xi[:, None]
    arg = np.maximum(0.0, (1.0 - beta)**2 - alpha**2)
    H_xx = (bmax[:, 0] / xi) * np.sum(norm_f * (beta**p) * ((1.0 - beta)**q) * c_prof * (arg**b_prof) / ((1.0 - beta)**(2*b_prof + 1.0)) * ws[None, :], axis=1)
    return ((np.pi / xi) * H_xx) / (2.0 / xi**2)


def gpd_pref(E_arr, alpha_em=ALPHA_EM_GUO):
    s = M_N**2 + 2.0*M_N*np.asarray(E_arr, dtype=float)
    return GEV2_TO_NB * alpha_em * (4.0/9.0) / (4.0*(s - M_N**2)**2) * ((16.0*np.pi)**2 / (3.0*M_JPSI**3)) * PSI_NR2


def gpd_Q(mt, xi, Ag, Cg, Aq, Cq, Cq_eff, Cg_eff, img=None, imq=None, Bg=None):
    if Bg is None: Bg = np.zeros_like(Ag)
    fac = 2.0 / (xi**2)
    Sg = Cg_eff * fac * ((Ag + Bg) + 1j*(0.0 if img is None else img*Ag))
    Sq = Cq_eff * fac * (Aq + 1j*(0.0 if imq is None else imq*Aq))
    Eg = Cg_eff * fac * (Bg - 4.0*xi**2 * Cg)
    Eq = Cq_eff * fac * (-4.0*xi**2 * Cq)
    c1 = 1.0 - xi**2; c2 = 1.0 + mt / (4.0*M_N**2)
    Qgg = c1*np.abs(Sg)**2 - 2.0*np.real(np.conj(Eg)*Sg) + c2*np.abs(Eg)**2
    Qqq = c1*np.abs(Sq)**2 - 2.0*np.real(np.conj(Eq)*Sq) + c2*np.abs(Eq)**2
    Qgq = c1*np.real(np.conj(Sg)*Sq) - np.real(np.conj(Eg)*Sq + np.conj(Eq)*Sg) + c2*np.real(np.conj(Eg)*Eq)
    return Qgg, Qgq, Qqq, Qgg + 2.0*Qgq + Qqq, Sg + Sq


def cff_mean_var(pref, Qgg, Qgq, Qqq, d=0.40):
    d2 = d**2
    yp = pref * (Qgg + 2.0*Qgq + Qqq)
    v = (pref**2) * (4*d2*(Qgg + Qgq)**2 + 4*d2*(Qqq + Qgq)**2 + 2*d2**2*Qgg**2 + 2*d2**2*Qqq**2 + 4*d2**2*Qgq**2)
    return yp, v


# ---------------------------------------------------------------------------
# Vectorized 3D NLO GPD Likelihoods & Unrestricted Global-Search Profiles
# ---------------------------------------------------------------------------
def gpd_chi2_grid_3d(dsub, cqv, cgv, mA_arr, C0_arr, mC_arr, mode="cff_nodet",
                     d_cff=0.40, use_cx=True, hcut=False, aem=ALPHA_EM_GUO,
                     Ag0=0.414, Aq0=0.586, mAq=1.477, Cq0=-0.325, mCq=0.81):
    """Evaluate exact chi2 (with profiled experimental scale nuisances) on 3D grid (nA, nC0, nmC)."""
    E = dsub["E"]; mt = dsub["mt"]; xi = dsub["xi"]; yo = dsub["y"]; pe = dsub["pt_err"]; ex = dsub["exp"]
    pref = gpd_pref(E, aem)
    img = radyushkin_im_re_ratio(xi, 1.15, 5.5, 2) if use_cx else np.zeros_like(xi)
    imq = radyushkin_im_re_ratio(xi, 0.50, 3.2, 1) if use_cx else np.zeros_like(xi)
    Aq = Aq0 / (1.0 + mt / mAq**2)**2
    Cq = Cq0 / (1.0 + mt / mCq**2)**2
    fac = 2.0 / (xi**2)
    Sq = cqv * fac * (Aq + 1j * imq * Aq)
    Eq = cqv * fac * (-4.0 * xi**2 * Cq)
    c1 = 1.0 - xi**2; c2 = 1.0 + mt / (4.0 * M_N**2)
    Qqq = c1 * np.abs(Sq)**2 - 2.0 * np.real(np.conj(Eq) * Sq) + c2 * np.abs(Eq)**2

    nA, nC0, nmC = len(mA_arr), len(C0_arr), len(mC_arr)
    out_chi2 = np.empty((nA, nC0, nmC), dtype=float)
    out_snet_min = np.empty((nA,), dtype=float)
    exp_masks = [(e, (ex == e), 1.0 / (SCALE_SYST[e]**2))
                 for e in ("jpsi007", "gluex", "clas12") if np.any(ex == e)]

    mC_shape = 1.0 / (1.0 + mt[None, :] / (mC_arr[:, None]**2))**3
    Cg_grid = C0_arr[:, None, None] * mC_shape[None, :, :]
    Eg_grid = cgv * fac[None, None, :] * (-4.0 * (xi**2)[None, None, :] * Cg_grid)
    abs_Eg2 = Eg_grid**2
    Re_Eg_Sq = Eg_grid * np.real(Sq)[None, None, :]
    Re_Eg_Eq = Eg_grid * np.real(Eq)[None, None, :]
    d2 = d_cff**2

    for iA, mA in enumerate(mA_arr):
        Ag = Ag0 / (1.0 + mt / mA**2)**2
        Sg = cgv * fac * (Ag + 1j * img * Ag)
        smin = float(np.min(np.real(Sg + Sq)))
        out_snet_min[iA] = smin
        if hcut and smin <= 0.0:
            out_chi2[iA] = 1e12
            continue
        Qgg = (c1 * np.abs(Sg)**2)[None, None, :] - 2.0 * Eg_grid * np.real(Sg)[None, None, :] + c2[None, None, :] * abs_Eg2
        Qgq = (c1 * np.real(np.conj(Sg) * Sq))[None, None, :] - (Re_Eg_Sq + np.real(np.conj(Eq) * Sg)[None, None, :]) + c2[None, None, :] * Re_Eg_Eq
        yp = pref[None, None, :] * (Qgg + 2.0 * Qgq + Qqq[None, None, :])

        if mode == "exp_only":
            s2 = np.broadcast_to((pe**2)[None, None, :], yp.shape)
        elif mode == "flat30":
            s2 = np.broadcast_to((pe**2 + (0.30 * yo)**2)[None, None, :], yp.shape)
        else:
            vth = (pref[None, None, :]**2) * (
                4*d2*(Qgg + Qgq)**2 + 4*d2*(Qqq[None, None, :] + Qgq)**2
                + 2*(d2**2)*Qgg**2 + 2*(d2**2)*(Qqq[None, None, :]**2) + 4*(d2**2)*Qgq**2
            )
            s2 = (pe**2)[None, None, :] + vth

        tot = np.zeros((nC0, nmC), dtype=float)
        for _, m, is2 in exp_masks:
            w = 1.0 / s2[:, :, m]
            ym = yo[m][None, None, :]
            ypm = yp[:, :, m]
            sh = (np.sum(w * ym * ypm, axis=2) + is2) / (np.sum(w * ypm**2, axis=2) + is2)
            tot += np.sum(w * (ym - sh[:, :, None] * ypm)**2, axis=2) + ((sh - 1.0)**2) * is2
        if mode == "cff_det":
            tot += np.sum(np.log(s2), axis=2)
        out_chi2[iA] = tot
    return out_chi2, out_snet_min


def gpd_unrestricted_profile(dsub, cqv, cgv, mA_grid, mode="cff_nodet", d_cff=0.40,
                             use_cx=True, hcut=False, aem=ALPHA_EM_GUO,
                             Ag0=0.414, Aq0=0.586, mAq=1.477, Cq0=-0.325, mCq=0.81):
    """Unrestricted global-search profile chi2(m_Ag) over the full mA_grid:
    vectorized 36x36 (C0, mC) scan + multi-start Nelder-Mead continuous polish (no local-min trapping!).
    """
    C0_scan = np.concatenate([np.linspace(-3.5, -0.3, 25), np.linspace(-0.25, 0.0, 11)])
    mC_scan = np.linspace(0.30, 3.50, 33)
    chi2_3d, smin_arr = gpd_chi2_grid_3d(
        dsub, cqv, cgv, mA_grid, C0_scan, mC_scan, mode=mode, d_cff=d_cff,
        use_cx=use_cx, hcut=hcut, aem=aem, Ag0=Ag0, Aq0=Aq0, mAq=mAq, Cq0=Cq0, mCq=mCq
    )

    pref = gpd_pref(dsub["E"], aem)
    img = radyushkin_im_re_ratio(dsub["xi"], 1.15, 5.5, 2) if use_cx else None
    imq = radyushkin_im_re_ratio(dsub["xi"], 0.50, 3.2, 1) if use_cx else None
    Aq = Aq0 / (1.0 + dsub["mt"] / mAq**2)**2
    Cq = Cq0 / (1.0 + dsub["mt"] / mCq**2)**2
    E_m = [(e, (dsub["exp"] == e), 1.0 / (SCALE_SYST[e]**2))
           for e in ("jpsi007", "gluex", "clas12") if np.any(dsub["exp"] == e)]

    vals = np.empty(len(mA_grid), dtype=float)
    best_C0 = np.empty(len(mA_grid), dtype=float)
    best_mC = np.empty(len(mA_grid), dtype=float)

    for iA, mA in enumerate(mA_grid):
        if hcut and smin_arr[iA] <= 0.0:
            vals[iA] = 1e12; best_C0[iA] = np.nan; best_mC[iA] = np.nan
            continue
        Ag = Ag0 / (1.0 + dsub["mt"] / mA**2)**2
        grid2d = chi2_3d[iA]
        # Pick top-3 separated seeds from the exact 2D scan + a corner seed near C0 -> 0
        flat_ord = np.argsort(grid2d.ravel())
        seeds = []
        for fi in flat_ord:
            iC, im = np.unravel_index(int(fi), grid2d.shape)
            cand = (float(C0_scan[iC]), float(mC_scan[im]))
            if all(abs(cand[0] - s[0]) > 0.20 or abs(cand[1] - s[1]) > 0.25 for s in seeds):
                seeds.append(cand)
            if len(seeds) >= 3:
                break

        def f2(p2):
            C0, mC = p2
            if C0 < -3.5 or C0 > 0.0 or mC < 0.25 or mC > 3.5:
                return 1e12
            Cg = C0 / (1.0 + dsub["mt"] / mC**2)**3
            Qgg, Qgq, Qqq, G2, _ = gpd_Q(dsub["mt"], dsub["xi"], Ag, Cg, Aq, Cq, cqv, cgv, img, imq)
            if mode == "exp_only":
                yp = pref * G2; s2 = dsub["pt_err"]**2
            elif mode == "flat30":
                yp = pref * G2; s2 = dsub["pt_err"]**2 + (0.30 * dsub["y"])**2
            else:
                yp, vth = cff_mean_var(pref, Qgg, Qgq, Qqq, d_cff)
                s2 = dsub["pt_err"]**2 + vth
            tot = 0.0
            for _, m, is2 in E_m:
                w = 1.0 / s2[m]; ym = dsub["y"][m]; ypm = yp[m]
                sh = (np.sum(w * ym * ypm) + is2) / (np.sum(w * ypm**2) + is2)
                tot += float(np.sum(w * (ym - sh * ypm)**2) + ((sh - 1.0)**2) * is2)
            if mode == "cff_det":
                tot += float(np.sum(np.log(s2)))
            return tot

        best_val = 1e18; best_p = seeds[0]
        for st in seeds:
            r = minimize(f2, st, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4, "maxiter": 600})
            if r.fun < best_val:
                best_val = float(r.fun); best_p = (float(r.x[0]), float(r.x[1]))
        vals[iA] = best_val; best_C0[iA] = best_p[0]; best_mC[iA] = best_p[1]
    return vals, best_C0, best_mC, smin_arr


def gpd_corr_lognorm_3d(dsub, cqv, cgv, mA_arr, C0_arr, mC_arr, d_cff=0.40,
                        n_v=65, n_u=95, u_range=4.5, v_range=4.5,
                        Ag0=0.414, Aq0=0.586, mAq=1.477, Cq0=-0.325, mCq=0.81):
    """Exact 2D marginalization of -2*log(L) over strictly positive correlated
    multiplicative CFF factors (exp(eps_g), exp(eps_q)) with eps_g, eps_q ~ N(0, d_cff^2).

    Uses the orthogonal 45-degree rotation:
      u = (eps_g + eps_q)/sqrt(2) ~ N(0, d_cff^2)  [overall scale s0 = exp(sqrt(2)*u)]
      v = (eps_q - eps_g)/sqrt(2) ~ N(0, d_cff^2)  [relative q/g ratio r = exp(sqrt(2)*v)]
    Because s0 scales all data points uniformly, per-experiment sufficient statistics
    (S_yy, S_yP, S_PP) yield the exact scale-profiled chi2(s0) in closed form for all n_u
    quadrature nodes simultaneously, resolving the narrow experimental ridge to <1e-4
    (avoiding the severe quadrature aliasing of low-order Gauss-Hermite grids).
    """
    E = dsub["E"]; mt = dsub["mt"]; xi = dsub["xi"]; yo = dsub["y"]; pe = dsub["pt_err"]; ex = dsub["exp"]
    pref = gpd_pref(E, ALPHA_EM_GUO)
    img = radyushkin_im_re_ratio(xi, 1.15, 5.5, 2)
    imq = radyushkin_im_re_ratio(xi, 0.50, 3.2, 1)
    Aq = Aq0 / (1.0 + mt / mAq**2)**2; Cq = Cq0 / (1.0 + mt / mCq**2)**2
    fac = 2.0 / (xi**2)
    Sq = cqv * fac * (Aq + 1j * imq * Aq); Eq = cqv * fac * (-4.0 * xi**2 * Cq)
    c1 = 1.0 - xi**2; c2 = 1.0 + mt / (4.0 * M_N**2)
    Qqq = c1 * np.abs(Sq)**2 - 2.0 * np.real(np.conj(Eq) * Sq) + c2 * np.abs(Eq)**2

    dv = 2.0 * v_range * d_cff / n_v
    v_grid = -v_range * d_cff + (np.arange(n_v) + 0.5) * dv
    lw_v = -0.5 * (v_grid / d_cff)**2 - 0.5 * np.log(2.0 * np.pi * d_cff**2) + np.log(dv)
    du = 2.0 * u_range * d_cff / n_u
    u_grid = -u_range * d_cff + (np.arange(n_u) + 0.5) * du
    lw_u = -0.5 * (u_grid / d_cff)**2 - 0.5 * np.log(2.0 * np.pi * d_cff**2) + np.log(du)
    s0_grid = np.exp(np.sqrt(2.0) * u_grid)

    exp_masks = [(e, (ex == e), 1.0 / (SCALE_SYST[e]**2))
                 for e in ("jpsi007", "gluex", "clas12") if np.any(ex == e)]
    inv_pe2 = 1.0 / (pe**2)
    Syy_e = [float(np.sum(inv_pe2[m] * yo[m]**2)) for _, m, _ in exp_masks]

    nA, nC0, nmC = len(mA_arr), len(C0_arr), len(mC_arr)
    M = nC0 * nmC
    marg_nll2 = np.empty((nA, nC0, nmC), dtype=float)

    mC_shape = 1.0 / (1.0 + mt[None, :] / (mC_arr[:, None]**2))**3
    Cg_grid = C0_arr[:, None, None] * mC_shape[None, :, :]
    Eg_grid = cgv * fac[None, None, :] * (-4.0 * (xi**2)[None, None, :] * Cg_grid)
    abs_Eg2 = Eg_grid**2
    Re_Eg_Sq = Eg_grid * np.real(Sq)[None, None, :]
    Re_Eg_Eq = Eg_grid * np.real(Eq)[None, None, :]
    Pqq = (pref * Qqq)[None, :]
    emv = np.exp(-np.sqrt(2.0) * v_grid)
    epv = np.exp(+np.sqrt(2.0) * v_grid)
    emv2 = emv**2; epv2 = epv**2
    s0 = s0_grid[:, None]; s0_2 = s0**2

    for iA, mA in enumerate(mA_arr):
        Ag = Ag0 / (1.0 + mt / mA**2)**2
        Sg = cgv * fac * (Ag + 1j * img * Ag)
        Qgg = (c1 * np.abs(Sg)**2)[None, None, :] - 2.0 * Eg_grid * np.real(Sg)[None, None, :] + c2[None, None, :] * abs_Eg2
        Qgq = (c1 * np.real(np.conj(Sg) * Sq))[None, None, :] - (Re_Eg_Sq + np.real(np.conj(Eq) * Sg)[None, None, :]) + c2[None, None, :] * Re_Eg_Eq
        Pgg = (pref[None, None, :] * Qgg).reshape(M, -1)
        Pgq = (pref[None, None, :] * Qgq).reshape(M, -1)

        # Precompute the 8 sufficient-statistic polynomials per experiment ONCE (exact algebraic expansion
        # of P(v) = emv*Pgg + 2*Pgq + epv*Pqq, since emv*epv = 1) -> 15x faster, exact to 1e-15!
        poly_stats = []
        for idx_e, (_, m, is2) in enumerate(exp_masks):
            wm = inv_pe2[m][None, :]; ym = yo[m][None, :]
            g = Pgg[:, m]; q = Pgq[:, m]; qq = Pqq[:, m]
            wy = wm * ym
            Sy_gg = np.sum(wy * g, axis=1)
            Sy_gq = np.sum(wy * q, axis=1)
            Sy_qq = float(np.sum(wy * qq))
            S_gggg = np.sum(wm * g * g, axis=1)
            S_gggq = np.sum(wm * g * q, axis=1)
            S_mid  = np.sum(wm * (2.0 * g * qq + 4.0 * q * q), axis=1)
            S_gqqq = np.sum(wm * q * qq, axis=1)
            S_qqqq = float(np.sum(wm * qq * qq))
            poly_stats.append((Syy_e[idx_e] + is2, is2, Sy_gg, Sy_gq, Sy_qq, S_gggg, S_gggq, S_mid, S_gqqq, S_qqqq))

        log_sum_v = np.full(M, -np.inf, dtype=float)
        for kv in range(n_v):
            a = emv[kv]; b = epv[kv]; a2 = emv2[kv]; b2 = epv2[kv]
            chi2_u = np.zeros((n_u, M), dtype=float)
            for c0e, is2, Sy_gg, Sy_gq, Sy_qq, S_gggg, S_gggq, S_mid, S_gqqq, S_qqqq in poly_stats:
                SyP = a * Sy_gg + 2.0 * Sy_gq + b * Sy_qq
                SPP = a2 * S_gggg + 4.0 * a * S_gggq + S_mid + 4.0 * b * S_gqqq + b2 * S_qqqq
                num = s0 * SyP[None, :] + is2
                den = s0_2 * SPP[None, :] + is2
                chi2_u += np.maximum(0.0, c0e - (num * num) / den)
            lt_u = lw_u[:, None] - 0.5 * chi2_u
            mu_max = np.max(lt_u, axis=0)
            l_v = lw_v[kv] + mu_max + np.log(np.sum(np.exp(lt_u - mu_max[None, :]), axis=0))
            log_sum_v = np.logaddexp(log_sum_v, l_v)
        marg_nll2[iA] = (-2.0 * log_sum_v).reshape(nC0, nmC)
    return marg_nll2


def gpd_corr_profile_mA(dsub, cqv, cgv, mA_arr, d_cff=0.40, lognorm=False):
    """Profile chi2(m_Ag) over (C0, mC) in [-3.5, 0] x [0.25, 3.5] and 2 global correlated
    CFF nuisances (eps_g, eps_q) using a wide 4D seed scan + Nelder-Mead continuous polish."""
    E = dsub["E"]; mt = dsub["mt"]; xi = dsub["xi"]; yo = dsub["y"]; pe = dsub["pt_err"]; ex = dsub["exp"]
    pref = gpd_pref(E, ALPHA_EM_GUO)
    img = radyushkin_im_re_ratio(xi, 1.15, 5.5, 2)
    imq = radyushkin_im_re_ratio(xi, 0.50, 3.2, 1)
    Aq = 0.586 / (1.0 + mt / 1.477**2)**2; Cq = -0.325 / (1.0 + mt / 0.81**2)**2
    fac = 2.0 / (xi**2)
    Sq = cqv * fac * (Aq + 1j * imq * Aq); Eq = cqv * fac * (-4.0 * xi**2 * Cq)
    c1 = 1.0 - xi**2; c2 = 1.0 + mt / (4.0 * M_N**2)
    Qqq = c1 * np.abs(Sq)**2 - 2.0 * np.real(np.conj(Eq) * Sq) + c2 * np.abs(Eq)**2

    e1 = np.linspace(-1.6, 1.6, 17) if lognorm else np.linspace(-0.8, 1.6, 17)
    eg, eq = np.meshgrid(e1, e1, indexing="ij")
    eg_f, eq_f = eg.ravel(), eq.ravel()
    fg = np.exp(eg_f) if lognorm else (1.0 + eg_f)
    fq = np.exp(eq_f) if lognorm else (1.0 + eq_f)
    pen = (eg_f**2 + eq_f**2) / (d_cff**2)

    exp_masks = [(e, (ex == e), 1.0 / (SCALE_SYST[e]**2))
                 for e in ("jpsi007", "gluex", "clas12") if np.any(ex == e)]
    inv_pe2 = 1.0 / (pe**2)
    C0_a = np.linspace(-3.5, 0.0, 22); mC_a = np.linspace(0.30, 3.50, 22)
    mC_sh = 1.0 / (1.0 + mt[None, :] / (mC_a[:, None]**2))**3
    Cg_g = C0_a[:, None, None] * mC_sh[None, :, :]
    Eg_g = cgv * fac[None, None, :] * (-4.0 * (xi**2)[None, None, :] * Cg_g)
    abs_Eg2 = Eg_g**2; Re_Eg_Sq = Eg_g * np.real(Sq)[None, None, :]; Re_Eg_Eq = Eg_g * np.real(Eq)[None, None, :]

    prof = np.empty(len(mA_arr), dtype=float)
    best_eps = []
    M = len(C0_a) * len(mC_a)
    Pqq = (pref * Qqq)[None, :]
    for iA, mA in enumerate(mA_arr):
        Ag = 0.414 / (1.0 + mt / mA**2)**2; Sg = cgv * fac * (Ag + 1j * img * Ag)
        Qgg = (c1 * np.abs(Sg)**2)[None, None, :] - 2.0 * Eg_g * np.real(Sg)[None, None, :] + c2[None, None, :] * abs_Eg2
        Qgq = (c1 * np.real(np.conj(Sg) * Sq))[None, None, :] - (Re_Eg_Sq + np.real(np.conj(Eq) * Sg)[None, None, :]) + c2[None, None, :] * Re_Eg_Eq
        Pgg = (pref[None, None, :] * Qgg).reshape(M, -1)
        Pgq = (pref[None, None, :] * Qgq).reshape(M, -1)
        bval = 1e18; bseed = [0.0, 1.0, 0.0, 0.0]
        for k in range(len(eg_f)):
            yp = (fg[k]**2) * Pgg + 2.0 * fg[k] * fq[k] * Pgq + (fq[k]**2) * Pqq
            tot = np.full(M, pen[k])
            for _, m, is2 in exp_masks:
                w = inv_pe2[m][None, :]; ym = yo[m][None, :]; ypm = yp[:, m]
                sh = (np.sum(w * ym * ypm, axis=1) + is2) / (np.sum(w * ypm**2, axis=1) + is2)
                tot += np.sum(w * (ym - sh[:, None] * ypm)**2, axis=1) + ((sh - 1.0)**2) * is2
            im = int(np.argmin(tot))
            if tot[im] < bval:
                bval = float(tot[im])
                iC, imC = np.unravel_index(im, (len(C0_a), len(mC_a)))
                bseed = [float(C0_a[iC]), float(mC_a[imC]), float(eg_f[k]), float(eq_f[k])]

        def f4(p):
            C0, mC, egv, eqv = p
            if C0 < -3.5 or C0 > 0.0 or mC < 0.25 or mC > 3.5:
                return 1e12
            if not lognorm and (egv <= -0.95 or eqv <= -0.95):
                return 1e12
            fgv = np.exp(egv) if lognorm else (1.0 + egv)
            fqv = np.exp(eqv) if lognorm else (1.0 + eqv)
            Cg = C0 / (1.0 + mt / mC**2)**3
            qgg, qgq, qqq, _, _ = gpd_Q(mt, xi, Ag, Cg, Aq, Cq, cqv, cgv, img, imq)
            yp = pref * (fgv**2 * qgg + 2.0 * fgv * fqv * qgq + fqv**2 * qqq)
            tot = (egv**2 + eqv**2) / (d_cff**2)
            for _, m, is2 in exp_masks:
                w = inv_pe2[m]; ym = yo[m]; ypm = yp[m]
                sh = (np.sum(w * ym * ypm) + is2) / (np.sum(w * ypm**2) + is2)
                tot += float(np.sum(w * (ym - sh * ypm)**2) + ((sh - 1.0)**2) * is2)
            return tot

        r = minimize(f4, bseed, method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4, "maxiter": 1200})
        prof[iA] = float(r.fun); best_eps.append((float(r.x[2]), float(r.x[3])))
    return prof, best_eps


# ---------------------------------------------------------------------------
# Syamtomov (2609.33908v3) Exact Gottfried-Jackson SDMEs (Eq. 6 & App. D.4)
# ---------------------------------------------------------------------------
def gamma_phi_v3(mt, Ag, Aq, Bg, Bq, Dg, Dq, M=M_N):
    """Exact dilaton-nucleon scalar trace coupling Gamma_phi^R(t) [GeV] from 2609.33908v3 Eq. (6):
      Theta_N(t) = M*(Ag+Aq) + (t/(4M))*[(Bg+Bq) - 3*(Dg+Dq)]
      Gamma_phi^R(t) = (g / (2*beta_QCD)) * [Theta_N(t) - (1 + gamma_m) * sigma_N(t)]
    with g/(2*beta_QCD) = -1.9080, gamma_m = 0.2842 (2609.33908v3 App. D.4), and dipole sigma_N(t)
    using sigma_l(0)=43.7 MeV, sigma_s(0)=28.6 MeV (Sec. 5.1) and <r_l^2>=1.415, <r_s^2>=0.55 fm^2 (App. D.4).
    """
    t = -mt
    ThetaN = M * (Ag + Aq) + (t / (4.0 * M)) * ((Bg + Bq) - 3.0 * (Dg + Dq))
    sig_l = 0.0437 / (1.0 + mt * 1.415 / (12.0 * HBAR_C_FM**2))**2
    sig_s = 0.0286 / (1.0 + mt * 0.550 / (12.0 * HBAR_C_FM**2))**2
    return -1.9080 * (ThetaN - (1.0 + 0.2842) * (sig_l + sig_s))


def syamtomov_gj_v3(W, mt, Ag, Bg, Gamma_phi, X=1.0, Y=-11.0/80.0, M=M_N, Mv=M_JPSI):
    """Exact Gottfried-Jackson Dirac-spinor SDMEs from 2609.33908v3 App. D.4 (p_x <= 0 convention)."""
    I2 = np.eye(2, dtype=np.complex128); Z2 = np.zeros((2, 2), dtype=np.complex128)
    sx = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    sy = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    sz = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    gam = [np.block([[I2, Z2], [Z2, -I2]]), np.block([[Z2, sx], [-sx, Z2]]),
           np.block([[Z2, sy], [-sy, Z2]]), np.block([[Z2, sz], [-sz, Z2]])]
    eta = np.diag([1.0, -1.0, -1.0, -1.0])
    s = W**2; t = -mt
    q0 = (Mv**2 - t) / (2.0 * Mv)
    q = np.array([q0, 0.0, 0.0, q0]); k = np.array([Mv, 0.0, 0.0, 0.0]); Delta = q - k
    Ep = (s + t - M**2) / (2.0 * Mv); pz = Ep - (s - M**2) / (2.0 * q0)
    px = -np.sqrt(max(0.0, Ep**2 - M**2 - pz**2))
    p = np.array([Ep, px, 0.0, pz]); pp = p + Delta; Pbar = 0.5 * (p + pp)

    def u_spin(p4):
        return np.sqrt(p4[0] + M) * np.vstack([I2, (p4[1]*sx + p4[2]*sy + p4[3]*sz) / (p4[0] + M)])

    u1 = u_spin(p); u2 = u_spin(pp); ubar2 = u2.conj().T @ gam[0]
    Smat = ubar2 @ u1; Pbc = eta @ Pbar; Dc = eta @ Delta
    Gc = [eta[mu, mu] * (ubar2 @ gam[mu] @ u1) for mu in range(4)]
    V = np.zeros((4, 4, 2, 2), dtype=np.complex128)
    for mu in range(4):
        for nu in range(4):
            V[mu, nu] = 0.5*(Ag + Bg)*(Gc[mu]*Pbc[nu] + Gc[nu]*Pbc[mu]) - (Bg/M)*Pbc[mu]*Pbc[nu]*Smat
    Vtr = sum(eta[mu, mu] * V[mu, mu] for mu in range(4))
    VTT = np.zeros_like(V)
    for mu in range(4):
        for nu in range(4):
            VTT[mu, nu] = V[mu, nu] - (1.0/3.0)*(eta[mu, nu] - Dc[mu]*Dc[nu]/t)*Vtr
    eps = {+1: np.array([0, -1, -1j, 0])/np.sqrt(2), -1: np.array([0, 1, -1j, 0])/np.sqrt(2)}
    xiv = {+1: eps[+1], 0: np.array([0, 0, 0, 1.0]), -1: eps[-1]}
    mdot = lambda a, b: a[0]*b[0] - a[1]*b[1] - a[2]*b[2] - a[3]*b[3]
    qk = mdot(q, k); T = {}
    for m in (+1, 0, -1):
        xs = xiv[m].conj()
        for lam in (+1, -1):
            ep = eps[lam]; ex = mdot(ep, xs); ke = mdot(k, ep); qx = mdot(q, xs)
            Pi = (0.5*(np.outer(q, k) + np.outer(k, q))*ex + 0.5*(np.outer(ep, xs) + np.outer(xs, ep))*qk
                  - 0.5*(np.outer(q, xs) + np.outer(xs, q))*ke - 0.5*(np.outer(k, ep) + np.outer(ep, k))*qx)
            Pitr = 2.0*(qk*ex - qx*ke)
            assert abs(Pitr - (-2.0*qk*(1.0 if lam == m else 0.0))) < 1e-9
            T[(m, lam)] = X*np.tensordot(Pi, VTT, axes=([0, 1], [0, 1])) + Y*Pitr*Gamma_phi*Smat
    ip = lambda A, B: 0.5 * np.trace(A @ B.conj().T)
    Dcal = float(np.real(sum(ip(T[(m, l)], T[(m, l)]) for m in (+1, 0, -1) for l in (+1, -1))))
    rho0_00 = float(np.real(ip(T[(0, +1)], T[(0, +1)]) + ip(T[(0, -1)], T[(0, -1)])) / Dcal)
    rho0_1m1 = float(np.real(ip(T[(+1, +1)], T[(-1, +1)]) + ip(T[(+1, -1)], T[(-1, -1)])) / Dcal)
    rho1_00 = float(np.real(ip(T[(0, +1)], T[(0, -1)]) + ip(T[(0, -1)], T[(0, +1)])) / Dcal)
    sens = float(2.0 * np.real(ip(T[(+1, +1)], T[(0, -1)])) / Dcal)
    ctrl = float(2.0 * np.real(ip(T[(+1, -1)], T[(0, +1)])) / Dcal)
    # Exact Syamtomov 2609.33908v3 Eq. (14)-(15) affine relation & kinematic bound a_L^max
    aL = rho1_00 / rho0_00
    RFL = ctrl / rho0_00
    h = Pbar[1] / Pbar[0]
    pi00 = 1.0 - (q0 - Mv)**2 / t
    RFL_pred = (q0 * h / (np.sqrt(2.0) * Mv)) * (aL - 0.5 * h**2 * pi00 * (1.0 + aL))
    xh = h**2 * pi00
    umin = 1.0 - xh + 4.0 * xh / (1.0 - xh)
    aL_max = (1.0 - umin) / (1.0 + umin)
    assert abs(RFL - RFL_pred) < 1e-10
    return rho0_00, rho0_1m1, sens, ctrl, float(aL_max), float(RFL)


# ---------------------------------------------------------------------------
# Main Verification Suite
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    diff, tot_cs, lat = load_all_data()
    t_grid = np.array([0.0, 0.25, 0.50, 1.00, 1.50, 2.00])

    print("=" * 94)
    print("VERIFICATION SUITE FOR PC-004630 (MSbar, mu = 2 GeV) -- REVISED")
    print("=" * 94)

    # =========================================================================
    # SECTION 1: 34-Bin Hackett Lattice, D'Agostini Bias, 3-Loop RG & ETMC 2026
    # =========================================================================
    print("\n[1] HACKETT 34-BIN COVARIANCE, D'AGOSTINI BIAS, 3-LOOP RG & ETMC 2026 CONTINUUM")
    mt_l, mtD_l = lat["mt"], lat["mt_D"]
    C_ag = lat["AgDg_cov"][:34, :34]
    sd_ag = np.sqrt(np.diag(C_ag))
    eigs_ag = np.linalg.eigvalsh(C_ag / np.outer(sd_ag, sd_ag))[::-1]
    off34 = ~np.eye(34, dtype=bool)
    Y34 = np.outer(lat["Ag"], lat["Ag"])
    sigZ_ag = float(np.sqrt(np.sum(C_ag[off34] * Y34[off34]) / np.sum(Y34[off34]**2)))
    frac_rank1 = 1.0 - float(np.linalg.norm(C_ag[off34] - sigZ_ag**2 * Y34[off34]) / np.linalg.norm(C_ag[off34]))
    assert abs(eigs_ag[0] - 17.87) < 0.05 and abs(sigZ_ag - 0.0534) < 0.001

    cinv67 = np.linalg.inv(lat["AgDg_cov"])
    def c2_naive67(p):
        r = lat["AgDg"] - np.concatenate([p[0]/(1+mt_l/p[1]**2)**2, p[2]/(1+mtD_l/p[3]**2)**2])
        return float(r @ cinv67 @ r)
    p_ng, e_ng, _, f_ng, _ = fit_hess(c2_naive67, [0.50, 1.26, -2.5, 0.55], [(0.1,0.9),(0.3,4),(-15,2),(0.2,4)], 67)

    var_Ag_pt = np.maximum(np.diag(C_ag) - (sigZ_ag * lat["Ag"])**2, 0.25*np.diag(C_ag))
    var_Dg = np.diag(lat["AgDg_cov"])[34:]
    def c2_unbiased(p):
        Ag_m = p[0]/(1+mt_l/p[1]**2)**2; Dg_m = p[2]/(1+mtD_l/p[3]**2)**2
        wA = 1.0/var_Ag_pt; iz2 = 1.0/sigZ_ag**2
        zh = (np.sum(wA*lat["Ag"]*Ag_m) + iz2)/(np.sum(wA*Ag_m**2) + iz2)
        return float(np.sum(wA*(lat["Ag"] - zh*Ag_m)**2) + ((zh-1)/sigZ_ag)**2 + np.sum((lat["Dg"] - Dg_m)**2/var_Dg))
    p_ub, e_ub, _, f_ub, _ = fit_hess(c2_unbiased, [0.50, 1.26, -2.57, 0.54], [(0.1,0.9),(0.3,4),(-15,2),(0.2,4)], 67)
    bias_pct = (p_ng[0] / 0.501 - 1.0) * 100.0
    print(f"  Ag 34x34 corr lambda_1 = {eigs_ag[0]:.2f}/34 ({eigs_ag[0]/34*100:.1f}%), sigma_Z = {sigZ_ag*100:.2f}% (rank-1 captures {frac_rank1*100:.1f}% off-diag)")
    print(f"  Naive 67x67 GLS (D'Agostini biased): Ag0={p_ng[0]:.4f}({e_ng[0]:.4f}), mA={p_ng[1]:.4f}({e_ng[1]:.4f})  [bias vs 0.501 = {bias_pct:+.1f}%]")
    print(f"  Unbiased mult-nuisance fit:          Ag0={p_ub[0]:.4f}({e_ub[0]:.4f}), mA={p_ub[1]:.4f}({e_ub[1]:.4f}), Dg0={p_ub[2]:+.3f}({e_ub[2]:.3f}), mD={p_ub[3]:.4f}({e_ub[3]:.4f}), chi2/63={f_ub/63:.3f}")
    assert abs(p_ub[0] - 0.4973) < 0.002 and abs(p_ub[1] - 1.2613) < 0.002 and abs(bias_pct + 13.7) < 0.3

    E4_mc = evolution_matrix(1.54845, mu0=2.0, nf=4, nloop=3)
    assert np.max(np.abs(E4_mc.sum(axis=0) - 1.0)) < 1e-12
    als_mc4 = alpha_s_run(1.54845, mu_ref=2.0, alpha_ref=0.305, nf=4, nloop=3)
    E3_up = evolution_matrix(2.0, mu0=1.54845, nf=3, nloop=3, alpha_ref=als_mc4, mu_ref=1.54845)
    F3_etmc = E3_up @ (E4_mc @ np.array([ETMC["Aq0"], ETMC["Ag0"]]))
    Ag3_etmc = float(F3_etmc[1]); Aq3_etmc = float(F3_etmc[0])
    Ag3_etmc_err = float(np.hypot(ETMC["Ag0_err"], 0.5*ETMC["Ac0"]))
    sig_etmc_hack_nf4 = (ETMC["Ag0"] - 0.501) / np.hypot(ETMC["Ag0_err"], 0.027)
    sig_etmc_hack_nf3 = (Ag3_etmc - p_ub[0]) / np.hypot(Ag3_etmc_err, e_ub[0])
    sig_etmc_ct18_nf4 = (ETMC["Ag0"] - CT18_AG0[0]) / np.hypot(ETMC["Ag0_err"], CT18_AG0[1])
    sig_etmc_ct18_nf3 = (Ag3_etmc - CT18_AG0[0]) / np.hypot(Ag3_etmc_err, CT18_AG0[1])
    print(f"  ETMC 2026 cont (Nf=4 -> Nf=3): Ag0 = {ETMC['Ag0']:.3f}({ETMC['Ag0_err']:.3f}) -> {Ag3_etmc:.4f}({Ag3_etmc_err:.4f}) | vs Hackett: {sig_etmc_hack_nf4:+.2f}s (Nf=4), {sig_etmc_hack_nf3:+.2f}s (Nf=3) | vs CT18: {sig_etmc_ct18_nf4:+.2f}s (Nf=4), {sig_etmc_ct18_nf3:+.2f}s (Nf=3)")
    assert abs(sig_etmc_hack_nf4 + 2.92) < 0.05 and abs(sig_etmc_hack_nf3 + 2.58) < 0.05 and abs(sig_etmc_ct18_nf4 + 1.17) < 0.05

    mc = 1.54845
    cq4, cg4, als4, _ = effective_wilson_at_mu0(mc, mu0=2.0, m_c=mc, nf=4, nloop=3)
    cq_2g, cg_2g, _, _ = effective_wilson_at_mu0(2.0, mu0=2.0, m_c=mc, nf=4, nloop=3)
    cq3, cg3, als3, _ = effective_wilson_at_mu0(1.50, mu0=2.0, m_c=1.50, nf=3, nloop=2)
    cq_lo, cg_lo, _, _ = effective_wilson_at_mu0(mc/np.sqrt(2.0), mu0=2.0, m_c=mc, nf=4, nloop=3)
    cq_hi, cg_hi, _, _ = effective_wilson_at_mu0(2.0*mc, mu0=2.0, m_c=mc, nf=4, nloop=3)
    amp_lo = cq_lo*0.586 + cg_lo*0.414; amp_mc = cq4*0.586 + cg4*0.414; amp_hi = cq_hi*0.586 + cg_hi*0.414
    swing_dsdt = (amp_hi / amp_lo)**2
    print(f"  NLO C_eff(2->mu_F): mc=[{cq4:+.5f}, {cg4:+.5f}], 2GeV=[{cq_2g:+.5f}, {cg_2g:+.5f}], M_Jpsi=[{cq_hi:+.5f}, {cg_hi:+.5f}] | Nf=3 2-loop=[{cq3:+.5f}, {cg3:+.5f}]")
    print(f"  O(as^3) scale swing mu_F in [mc/sqrt(2), 2 mc]: CT18 net amp {amp_lo:.5f} -> {amp_mc:.5f} -> {amp_hi:.5f} (d_sigma/dt swing = {swing_dsdt:.2f}x!)")
    assert swing_dsdt > 6.5

    # =========================================================================
    # SECTION 2: First 145-Pt Differential Inversion of MB-hQCD (2607.25099) vs Fixed-j=2
    # =========================================================================
    print("\n[2] SPIN-RESUMMED MB-hQCD (2607.25099) vs FIXED-j=2 hQCD (mz19, mz22, SW-j2) ON 145 PTS")
    mb_c1 = dsdt_mb_vec([10.3], [0.80], lam=8.13, NV2=5.27e-5, Ag0=0.430, kN=0.388, mS=0.630, c_B=1.65)[0]
    mb_c2 = dsdt_mb_vec([10.3], [0.80], lam=8.13, NV2=5.27e-5, Ag0=0.430, kN=0.388, mS=0.630, c_B=1.78)[0]
    assert abs(mb_c1 - mb_c2) / mb_c1 < 1e-6 and abs(mb_c1 - 1.0298824628) / 1.0298824628 < 1e-6
    print(f"  MB contour invariance verified: dsdt(10.3, 0.80) = {mb_c1:.8f} nb/GeV^2 (|c=1.65 - c=1.78| rel = {abs(mb_c1-mb_c2)/mb_c1:.2e})")
    print(f"  CLAS12 correlated scale systematic (2602.22128v2 Table 1): {SCALE_SYST['clas12']*100:.3f}%")

    E_d = np.array([p["E"] for p in diff]); mt_d = np.array([p["mt"] for p in diff])
    y_d = np.array([p["y"] for p in diff]); err_d_raw = np.array([p["tot_raw"] for p in diff])
    err_d_pt = np.array([p["pt_err"] for p in diff]); exp_d = np.array([p["exp"] for p in diff])
    E_t = np.array([p["E"] for p in tot_cs]); y_t = np.array([p["y"] for p in tot_cs])
    err_t_pt = np.array([p["pt_err"] for p in tot_cs]); exp_t = np.array([p["exp"] for p in tot_cs])

    pred_mb0 = dsdt_mb_vec(E_d, mt_d, lam=8.13, NV2=5.27e-5, Ag0=0.430, kN=0.388, mS=0.630)
    c2_mb0_raw, _ = chi2_nuis(pred_mb0, y_d, err_d_raw, exp_d, False)
    c2_mb0_nuis, _ = chi2_nuis(pred_mb0, y_d, err_d_pt, exp_d, True)
    pred_tot0 = sigma_mb_vec(E_t, n_t=6, lam=8.13, NV2=5.27e-5, Ag0=0.430, kN=0.388, mS=0.630)
    c2_tot0, _ = chi2_nuis(pred_tot0, y_t, err_t_pt, exp_t, True)
    print(f"  2607.25099 Tab. S1 0-param pred: chi2_diff(raw)={c2_mb0_raw:.1f}/145, chi2_diff(nuis)={c2_mb0_nuis:.1f}/145 ({c2_mb0_nuis/145:.2f}), chi2_tot={c2_tot0:.1f}/28")
    assert c2_mb0_nuis > 590.0

    p19r, e19r, _, f19r, n19r = fit_hess(lambda p: chi2_nuis(dsdt_mz19(E_d, mt_d, p[0], p[1], p[2], 0.414, 7.768), y_d, err_d_raw, exp_d, False)[0],
                                         [1.70, -0.39, 1.38], [(0.5,4),(-3,0.5),(0.3,4)], 145)
    p19n, e19n, cov19n, f19n, n19n = fit_hess(lambda p: chi2_nuis(dsdt_mz19(E_d, mt_d, p[0], p[1], p[2], 0.414, 7.768), y_d, err_d_pt, exp_d, True)[0],
                                              [1.67, -0.37, 1.38], [(0.5,4),(-3,0.5),(0.3,4)], 145)
    p19f, e19f, cov19f, f19f, n19f = fit_hess(lambda p: chi2_nuis(dsdt_mz19(E_d, mt_d, p[0], p[1], p[2], 0.414, p[3]), y_d, err_d_pt, exp_d, True)[0],
                                              [1.62, -0.45, 1.27, 8.43], [(0.5,4),(-4,0.5),(0.3,4),(2,20)], 145)
    p22f, e22f, _, f22f, n22f = fit_hess(lambda p: chi2_nuis(dsdt_mz22(E_d, mt_d, p[0], p[1], p[2], 0.414, p[3]), y_d, err_d_pt, exp_d, True)[0],
                                         [1.82, -0.42, 1.47, 2.46], [(0.5,4),(-4,0.5),(0.3,4),(0.5,10)], 145)

    pmb, emb, _, fmb, nmb = fit_hess(lambda p: chi2_nuis(dsdt_mb_vec(E_d, mt_d, lam=8.13, NV2=np.exp(p[2]), Ag0=0.414, kN=p[0], mS=p[1]), y_d, err_d_pt, exp_d, True)[0],
                                     [0.514, 2.25, np.log(4.36e-4)], [(0.2,0.75),(0.25,2.50),(-18,-3)], 145)
    Dg0_mb = -(4*M_N**2/3)*0.414 / pmb[1]**2; Dg0_mb_e = abs(Dg0_mb)*2*emb[1]/pmb[1]

    mask_lo = (mt_d <= 2.0)
    pmbl, embl, _, fmbl, nmbl = fit_hess(lambda p: chi2_nuis(dsdt_mb_vec(E_d[mask_lo], mt_d[mask_lo], lam=8.13, NV2=np.exp(p[2]), Ag0=0.414, kN=p[0], mS=p[1]), y_d[mask_lo], err_d_pt[mask_lo], exp_d[mask_lo], True)[0],
                                         [0.467, 1.93, np.log(2.5e-4)], [(0.2,0.75),(0.25,2.50),(-18,-2)], int(mask_lo.sum()))
    p19l, e19l, _, f19l, n19l = fit_hess(lambda p: chi2_nuis(dsdt_mz19(E_d[mask_lo], mt_d[mask_lo], p[0], p[1], p[2], 0.414, 7.768), y_d[mask_lo], err_d_pt[mask_lo], exp_d[mask_lo], True)[0],
                                         [1.65, -0.39, 1.31], [(0.5,4),(-3,0.5),(0.3,4)], int(mask_lo.sum()))

    s_d = M_N**2 + 2*M_N*E_d
    R_kin = (_F_mz19(s_d, -mt_d)*(2*mt_d + 8*M_N**2)/(4*M_N**2)) / ((9.0/128.0)*s_d**4)
    pmbk, embk, _, fmbk, nmbk = fit_hess(lambda p: chi2_nuis(R_kin*dsdt_mb_vec(E_d, mt_d, lam=8.13, NV2=np.exp(p[2]), Ag0=0.414, kN=p[0], mS=p[1]), y_d, err_d_pt, exp_d, True)[0],
                                         [0.472, 2.00, np.log(2.5e-4)], [(0.2,0.75),(0.25,2.50),(-18,-2)], 145)
    Dg0_mbk = -(4*M_N**2/3)*0.414 / pmbk[1]**2

    print(f"  mz19 (fixed Ne=7.768, raw):  mA={p19r[0]:.3f}({e19r[0]:.3f}), Cg0={p19r[1]:+.3f}({e19r[1]:.3f}), mC={p19r[2]:.3f}({e19r[2]:.3f}) | chi2/142={f19r/n19r:.3f}")
    print(f"  mz19 (fixed Ne=7.768, nuis): mA={p19n[0]:.3f}({e19n[0]:.3f}), Cg0={p19n[1]:+.3f}({e19n[1]:.3f}), mC={p19n[2]:.3f}({e19n[2]:.3f}) | chi2/142={f19n/n19n:.3f}")
    print(f"  mz19 (free Ne, nuis):        mA={p19f[0]:.3f}({e19f[0]:.3f}), Cg0={p19f[1]:+.3f}({e19f[1]:.3f}), mC={p19f[2]:.3f}({e19f[2]:.3f}), Ne={p19f[3]:.2f}({e19f[3]:.2f}) | chi2/141={f19f/n19f:.3f}")
    print(f"  mz22 (free Ne, nuis, #10066):mA={p22f[0]:.3f}({e22f[0]:.3f}), Cg0={p22f[1]:+.3f}({e22f[1]:.3f}), mC={p22f[2]:.3f}({e22f[2]:.3f}), Ne={p22f[3]:.2f}({e22f[3]:.2f}) | chi2/141={f22f/n22f:.3f}")
    print(f"  MB-hQCD (lam=8.13, 145 pts): kN={pmb[0]:.4f}({emb[0]:.4f}), mS={pmb[1]:.3f}({emb[1]:.3f}), Dg0={Dg0_mb:+.3f}({Dg0_mb_e:.3f}) | chi2/142={fmb:.1f}/142={fmb/nmb:.3f}")
    print(f"  MB-hQCD (low-|t|<=2, 97pt):  kN={pmbl[0]:.4f}({embl[0]:.4f}), mS={pmbl[1]:.3f}({embl[1]:.3f}) | chi2/94={fmbl:.1f}/94={fmbl/nmbl:.3f} (vs mz19 {f19l:.1f}/94={f19l/n19l:.3f})")
    print(f"  MB-hQCD + R_kin (145 pts):   kN={pmbk[0]:.4f}({embk[0]:.4f}), mS={pmbk[1]:.3f}({embk[1]:.3f}), Dg0={Dg0_mbk:+.3f} | chi2/142={fmbk:.1f}/142={fmbk/nmbk:.3f}")
    assert abs(p19r[0] - 1.699) < 0.005 and abs(p19r[1] + 0.386) < 0.005 and abs(p19r[2] - 1.382) < 0.01
    assert fmb / nmb > 2.45 and f19n / n19n < 0.95 and pmb[0] > 0.50 and abs(Dg0_mb) < 0.15

    Ag_err_l = np.sqrt(np.diag(lat["AgDg_cov"])[:34]); Dg_err_l = np.sqrt(np.diag(lat["AgDg_cov"])[34:])
    chi2_A_shape_19 = float(np.sum(((0.501/(1+mt_l/p19n[0]**2)**3 - lat["Ag"])/Ag_err_l)**2))/34.0
    chi2_A_shape_19f = float(np.sum(((0.501/(1+mt_l/p19f[0]**2)**3 - lat["Ag"])/Ag_err_l)**2))/34.0
    chi2_A_shape_22 = float(np.sum(((0.501/(1+mt_l/p22f[0]**2)**3 - lat["Ag"])/Ag_err_l)**2))/34.0
    chi2_A_shape_mb = float(np.sum(((softwall_Ag_j2(mt_l, 0.501, pmb[0]) - lat["Ag"])/Ag_err_l)**2))/34.0
    chi2_D_19 = float(np.sum(((4*p19n[1]/(1+mtD_l/p19n[2]**2)**3 - lat["Dg"])/Dg_err_l)**2))/33.0
    chi2_D_19f = float(np.sum(((4*p19f[1]/(1+mtD_l/p19f[2]**2)**3 - lat["Dg"])/Dg_err_l)**2))/33.0
    chi2_D_22 = float(np.sum(((4*p22f[1]/(1+mtD_l/p22f[2]**2)**3 - lat["Dg"])/Dg_err_l)**2))/33.0
    print(f"  Hackett 34-bin shape/Dg chi2/bin: mz19(fixN) Ag_sh={chi2_A_shape_19:.2f}, Dg={chi2_D_19:.2f} | mz19(freeN) Ag_sh={chi2_A_shape_19f:.2f}, Dg={chi2_D_19f:.2f} | mz22(freeN) Ag_sh={chi2_A_shape_22:.2f}, Dg={chi2_D_22:.2f} | MB Ag_sh={chi2_A_shape_mb:.2f}")
    assert chi2_A_shape_19 < 1.2 and chi2_A_shape_19f < 0.6 and chi2_A_shape_22 > 5.0 and chi2_A_shape_mb > 25.0

    # =========================================================================
    # SECTION 3A: NLO GPD Phase-Space Audit, CFF Amplification & UNRESTRICTED Profiles
    # =========================================================================
    print("\n[3A] NLO GPD PHASE-SPACE AUDIT, AMPLIFICATION THEOREM & FULL UNRESTRICTED m_Ag PROFILES")
    n56 = sum(p["xi"] > 0.45 for p in diff); n56_hi = sum(p["xi"] > 0.45 and p["mt"] > 2.5 for p in diff)
    n38 = sum(p["xi"] > 0.50 for p in diff); n38_hi = sum(p["xi"] > 0.50 and p["mt"] > 2.5 for p in diff)
    n38_t20 = sum(p["xi"] > 0.50 and p["mt"] <= 2.0 for p in diff)
    print(f"  Phase-space audit: xi>0.45 -> {n56_hi}/{n56} ({n56_hi/n56*100:.1f}%) have -t>2.5 GeV^2; xi>0.50 -> {n38_hi}/{n38} ({n38_hi/n38*100:.1f}%) have -t>2.5 GeV^2 (only {n38_t20} have -t<=2.0!)")
    assert n56 == 56 and n56_hi == 34 and n38 == 38 and n38_hi == 31 and n38_t20 == 3

    for tag, ag0, aq0 in [("CT18", 0.414, 0.586), ("ETMC26", ETMC["Ag0"], ETMC["Aq0"])]:
        Agv = ag0/(1+np.array([0.0,1.0,2.0])/1.262**2)**2; Aqv = aq0/(1+np.array([0.0,1.0,2.0])/1.477**2)**2
        r = np.abs(cq4*Aqv)/(cg4*Agv); amp = np.sqrt(1+r**2)/np.abs(1-r)
        print(f"  Destructive amp A_int(-t=0,1,2) [{tag:6s}]: r={np.round(r,2)} -> A_int={np.round(amp,2)}x")

    def mk_sub(cond):
        sub = [p for p in diff if cond(p)]
        return {"n": len(sub), "E": np.array([p["E"] for p in sub]), "mt": np.array([p["mt"] for p in sub]),
                "xi": np.array([p["xi"] for p in sub]), "y": np.array([p["y"] for p in sub]),
                "pt_err": np.array([p["pt_err"] for p in sub]), "exp": np.array([p["exp"] for p in sub])}

    s_48 = mk_sub(lambda p: p["xi"] > 0.45 and p["exp"] in ("gluex", "clas12"))
    s_56 = mk_sub(lambda p: p["xi"] > 0.45)
    s_22 = mk_sub(lambda p: p["xi"] > 0.45 and p["mt"] <= 2.5)
    s_12 = mk_sub(lambda p: p["xi"] > 0.45 and p["mt"] <= 2.0)
    s_53 = mk_sub(lambda p: p["xi"] > 0.40 and p["mt"] <= 2.0)

    mA_prof_grid = np.array([
        0.45, 0.55, 0.65, 0.75, 0.80, 0.85, 0.875, 0.90, 0.95, 1.00, 1.05, 1.15,
        1.262, 1.35, 1.45, 1.55, 1.65, 1.75, 1.85, 1.95, 2.05, 2.15, 2.30, 2.45, 2.70
    ])
    i1262 = int(np.argmin(np.abs(mA_prof_grid - 1.262)))
    i095  = int(np.argmin(np.abs(mA_prof_grid - 0.95)))

    prof_cases = [
        ("#10066 repro (25pt, flat30, real, cut)",       s_48, cq3,   cg3,   ALPHA_EM_0,   "flat30",    0.30, False, True,  0.414, 0.586),
        ("56pt (xi>0.45), muF=mc, flat30, real, cut",    s_56, cq4,   cg4,   ALPHA_EM_GUO, "flat30",    0.30, False, True,  0.414, 0.586),
        ("56pt (xi>0.45), muF=mc, cff40+det, Cx DD",     s_56, cq4,   cg4,   ALPHA_EM_GUO, "cff_det",   0.40, True,  False, 0.414, 0.586),
        ("56pt (xi>0.45), muF=mc, cff40_nodet, Cx DD",   s_56, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("56pt (xi>0.45), muF=2GeV, cff40_nodet, Cx",    s_56, cq_2g, cg_2g, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("56pt (xi>0.45), muF=M_Jpsi, cff40_nodet, Cx",  s_56, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("56pt (xi>0.45), muF=M_Jpsi, cff40+det, Cx",    s_56, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_det",   0.40, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=mc, exp_only, Cx DD",      s_22, cq4,   cg4,   ALPHA_EM_GUO, "exp_only",  0.00, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=mc, cff40_nodet, Cx DD",   s_22, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=2GeV, cff40_nodet, Cx",    s_22, cq_2g, cg_2g, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=M_Jpsi, exp_only, Cx",     s_22, cq_hi, cg_hi, ALPHA_EM_GUO, "exp_only",  0.00, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=M_Jpsi, cff40_nodet, Cx",  s_22, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=mc, cff40+det, Cx DD",     s_22, cq4,   cg4,   ALPHA_EM_GUO, "cff_det",   0.40, True,  False, 0.414, 0.586),
        ("22pt (-t<=2.5), muF=M_Jpsi, cff40+det, Cx",    s_22, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_det",   0.40, True,  False, 0.414, 0.586),
        ("12pt (-t<=2.0), muF=mc, cff40_nodet, Cx DD",   s_12, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("12pt (-t<=2.0), muF=M_Jpsi, cff40_nodet, Cx",  s_12, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("53pt (xi>.4,t<=2), muF=mc, exp_only, Cx",      s_53, cq4,   cg4,   ALPHA_EM_GUO, "exp_only",  0.00, True,  False, 0.414, 0.586),
        ("53pt (xi>.4,t<=2), muF=mc, cff40_nodet, Cx",   s_53, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        ("53pt (xi>.4,t<=2), muF=M_Jpsi, cff40_nodet",   s_53, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, 0.414, 0.586),
        # Anchor dependence on clean 22pt sample:
        ("22pt, muF=mc, cff40_nodet [ETMC Ag0=0.378]",   s_22, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, Ag3_etmc, 1.0 - Ag3_etmc),
        ("22pt, muF=mc, cff40_nodet [Hackett Ag0=0.497]",s_22, cq4,   cg4,   ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, p_ub[0],  1.0 - p_ub[0]),
        ("22pt, muF=MJ, cff40_nodet [Hackett Ag0=0.497]",s_22, cq_hi, cg_hi, ALPHA_EM_GUO, "cff_nodet", 0.40, True,  False, p_ub[0],  1.0 - p_ub[0]),
    ]

    prof_store = {}
    print("  --- Unrestricted Profile Summary over m_Ag in [0.45, 2.70] GeV (ZERO artificial >=1.25 cut!) ---")
    for lab, ds, cqv, cgv, aem, md, dc, cx, hc, ag0v, aq0v in prof_cases:
        vals, bC0, bmC, smin = gpd_unrestricted_profile(
            ds, cqv, cgv, mA_prof_grid, mode=md, d_cff=dc, use_cx=cx, hcut=hc, aem=aem, Ag0=ag0v, Aq0=aq0v
        )
        fmin = float(np.min(vals)); ib = int(np.argmin(vals))
        d1262 = float(vals[i1262] - fmin); sig = float(np.sqrt(max(0.0, d1262)))
        # Also record gluon-dominated (Re S_net > 0 everywhere) local min for physical insight
        gdom = (smin > 0.0)
        mA_gd = float(mA_prof_grid[gdom][int(np.argmin(vals[gdom]))]) if np.any(gdom) else np.nan
        prof_store[lab] = (vals, bC0, bmC, smin, fmin, float(mA_prof_grid[ib]), d1262, sig)
        print(f"  {lab:47s} | mA_min={mA_prof_grid[ib]:5.3f} | dchi2(1.262)={d1262:6.2f} ({sig:4.2f}s) | gdom_min={mA_gd:5.3f}")

    # Assert Reviewer Request 1 exact numbers!
    v_det, bC_det, bm_det, sm_det, fmin_det, mA_det, d1262_det, sig_det = prof_store["56pt (xi>0.45), muF=mc, cff40+det, Cx DD"]
    d1262_det_ge095 = float(v_det[i1262] - np.min(v_det[i095:]))
    v_mj_nd = prof_store["56pt (xi>0.45), muF=M_Jpsi, cff40_nodet, Cx"]
    # Also verify that muF=M_Jpsi cff40+det runs away all the way to mA -> 0 (0.05 GeV)
    v_mj_lo, _, _, _ = gpd_unrestricted_profile(s_56, cq_hi, cg_hi, np.array([0.05, 0.45, 1.262]), mode="cff_det", d_cff=0.40)
    print(f"\n  [Reviewer Request 1 Check] 56pt cff40+det unrestricted min at mA={mA_det:.3f} GeV (0.875 has dchi2={v_det[6]-fmin_det:.3f}):")
    print(f"    Unrestricted dchi2(1.262) = {d1262_det:.2f} ({sig_det:.2f}s); on original >=0.95 grid dchi2(1.262) = {d1262_det_ge095:.2f} ({np.sqrt(d1262_det_ge095):.2f}s) at 0.95 edge.")
    print(f"    56pt muF=M_Jpsi cff40_nodet exact: dchi2(1.262) = {v_mj_nd[6]:.4f} (sqrt = {v_mj_nd[7]:.4f} -> {v_mj_nd[7]:.2f}s at 11.198% CLAS12 syst; 2.73s at 11.13%).")
    print(f"    56pt muF=M_Jpsi cff40+det runaway check: mA=0.05 GeV drops further by {v_mj_lo[1]-v_mj_lo[0]:.2f} below 0.45 edge -> dchi2(1.262)={v_mj_lo[2]-v_mj_lo[0]:.2f} ({np.sqrt(v_mj_lo[2]-v_mj_lo[0]):.2f}s).")
    assert 0.80 <= mA_det <= 0.90 and abs(d1262_det - 6.57) < 0.20 and abs(d1262_det_ge095 - 5.94) < 0.20
    assert v_mj_lo[0] < v_mj_lo[1]
    assert abs(v_mj_nd[7] - 2.725) < 0.02
    assert abs(prof_store["22pt (-t<=2.5), muF=mc, cff40_nodet, Cx DD"][7] - 2.25) < 0.05
    assert abs(prof_store["22pt (-t<=2.5), muF=M_Jpsi, cff40_nodet, Cx"][7] - 2.18) < 0.05
    assert abs(prof_store["12pt (-t<=2.0), muF=mc, cff40_nodet, Cx DD"][7] - 1.21) < 0.05
    assert abs(prof_store["53pt (xi>.4,t<=2), muF=mc, cff40_nodet, Cx"][7] - 3.03) < 0.05

    # Print complete 25-point unrestricted profiles for the 4 key benchmark cases
    print("\n  --- Complete Unrestricted Profile Curves Delta_chi2(m_Ag) for Key Cases ---")
    hdr_cases = [
        ("56pt cff40+det (mc)",      "56pt (xi>0.45), muF=mc, cff40+det, Cx DD"),
        ("56pt cff40_nodet (mc)",    "56pt (xi>0.45), muF=mc, cff40_nodet, Cx DD"),
        ("56pt cff40_nodet (M_Jpsi)","56pt (xi>0.45), muF=M_Jpsi, cff40_nodet, Cx"),
        ("22pt cff40_nodet (mc)",    "22pt (-t<=2.5), muF=mc, cff40_nodet, Cx DD"),
        ("22pt cff40_nodet (M_Jpsi)","22pt (-t<=2.5), muF=M_Jpsi, cff40_nodet, Cx"),
    ]
    print("    m_Ag  | " + " | ".join(f"{h:19s}" for h, _ in hdr_cases) + " | minReS(22,mc)")
    for k, mAv in enumerate(mA_prof_grid):
        cols = []
        for _, key in hdr_cases:
            vals, _, _, _, fmin, _, _, _ = prof_store[key]
            dc = vals[k] - fmin
            cols.append(f"{dc:6.2f} ({np.sqrt(max(0.0, dc)):4.2f}s)     ")
        s22 = prof_store["22pt (-t<=2.5), muF=mc, cff40_nodet, Cx DD"][3][k]
        print(f"   {mAv:5.3f} | " + " | ".join(cols) + f" | {s22:+7.3f}")

    # Correlated global CFF(40%) profile checks (continuous 4D Nelder-Mead polish over C0, mC, eps_g, eps_q)
    print("\n  --- Correlated Global CFF(40%) Profile Checks (2 global nuisances eps_g, eps_q, continuous polish) ---")
    for lab, ds, cqv, cgv, ln_flag in [
        ("22pt muF=mc   CORR-CFF Gauss (1+eps>0.05)", s_22, cq4,   cg4,   False),
        ("22pt muF=mc   CORR-CFF LogNorm exp(eps)",   s_22, cq4,   cg4,   True),
        ("22pt muF=MJ   CORR-CFF Gauss (1+eps>0.05)", s_22, cq_hi, cg_hi, False),
        ("22pt muF=MJ   CORR-CFF LogNorm exp(eps)",   s_22, cq_hi, cg_hi, True),
        ("53pt muF=mc   CORR-CFF Gauss (1+eps>0.05)", s_53, cq4,   cg4,   False),
        ("53pt muF=mc   CORR-CFF LogNorm exp(eps)",   s_53, cq4,   cg4,   True),
    ]:
        p_c, be_c = gpd_corr_profile_mA(ds, cqv, cgv, mA_prof_grid, d_cff=0.40, lognorm=ln_flag)
        fm = float(np.min(p_c)); ib = int(np.argmin(p_c))
        d1 = float(p_c[i1262] - fm)
        print(f"  {lab:44s} | fmin={fm:5.2f} at mA={mA_prof_grid[ib]:5.3f} (eps={be_c[ib][0]:+.2f},{be_c[ib][1]:+.2f}) | dchi2(1.262)={d1:5.2f} ({np.sqrt(max(0,d1)):.2f}s, eps={be_c[i1262][0]:+.2f},{be_c[i1262][1]:+.2f})")

    # =========================================================================
    # SECTION 3B: Audit of Withdrawn Lattice-Dominated Joint Fit & GENUINE J/psi-Only NLO GPD
    # =========================================================================
    print("\n[3B] LATTICE-DOMINANCE AUDIT OF WITHDRAWN JOINT FIT & GENUINE J/psi-ONLY NLO GPD DETERMINATIONS")
    var_Aq = np.diag(lat["AqDq_cov"])[:34]; var_Dq = np.diag(lat["AqDq_cov"])[34:]

    # Diagnostic ablation ONLY: verify Reviewer Request 2 (0 J/psi pts vs 22-pt joint)
    def _ablation_joint(dsub=None):
        p = np.array([0.495, 1.26, -0.45, 0.85, 0.505, 1.47, -0.28, 1.15])
        n_iter = 1 if dsub is None else 5
        if dsub is not None:
            E, mt, xi, yo, pe, ex = dsub["E"], dsub["mt"], dsub["xi"], dsub["y"], dsub["pt_err"], dsub["exp"]
            pref = gpd_pref(E, ALPHA_EM_GUO)
            img = radyushkin_im_re_ratio(xi, 1.15, 5.5, 2); imq = radyushkin_im_re_ratio(xi, 0.50, 3.2, 1)
        for _ in range(n_iter):
            if dsub is not None:
                Qgg, Qgq, Qqq, _, _ = gpd_Q(mt, xi, p[0]/(1+mt/p[1]**2)**2, p[2]/(1+mt/p[3]**2)**3,
                                            p[4]/(1+mt/p[5]**2)**2, p[6]/(1+mt/p[7]**2)**3, cq4, cg4, img, imq)
                _, vth = cff_mean_var(pref, Qgg, Qgq, Qqq, 0.40)
                s2f = pe**2 + vth
            def obj(q):
                Ag_m = q[0]/(1+mt_l/q[1]**2)**2; Dg_m = 4*q[2]/(1+mtD_l/q[3]**2)**3
                Aq_m = q[4]/(1+mt_l/q[5]**2)**2; Dq_m = 4*q[6]/(1+mtD_l/q[7]**2)**3
                wA = 1.0/var_Ag_pt; iz2 = 1.0/sigZ_ag**2
                zh = (np.sum(wA*lat["Ag"]*Ag_m) + iz2)/(np.sum(wA*Ag_m**2) + iz2)
                c_lat = (float(np.sum(wA*(lat["Ag"] - zh*Ag_m)**2) + ((zh-1)/sigZ_ag)**2)
                         + float(np.sum((lat["Dg"] - Dg_m)**2/var_Dg))
                         + float(np.sum((lat["Aq"] - Aq_m)**2/var_Aq))
                         + float(np.sum((lat["Dq"] - Dq_m)**2/var_Dq))
                         + ((q[0] + q[4] - 1.0)/0.005)**2)
                if dsub is None:
                    return c_lat
                _, _, _, G2, _ = gpd_Q(mt, xi, q[0]/(1+mt/q[1]**2)**2, q[2]/(1+mt/q[3]**2)**3,
                                       q[4]/(1+mt/q[5]**2)**2, q[6]/(1+mt/q[7]**2)**3, cq4, cg4, img, imq)
                c_exp, _ = chi2_nuis(pref*G2, yo, np.sqrt(s2f), ex, True)
                return c_lat + c_exp
            p, e, _, _, _ = fit_hess(obj, p, [(0.2,0.8),(0.5,3.5),(-3,0.5),(0.3,3.5),(0.2,0.8),(0.5,3.5),(-3,0.5),(0.3,3.5)],
                                     134 + (0 if dsub is None else dsub["n"]))
        return p, e

    p_lat0, e_lat0 = _ablation_joint(None)
    p_oldj, e_oldj = _ablation_joint(s_22)
    print(f"  [Reviewer Request 2 Audit - WITHDRAWN] Lattice-only (0 J/psi pts): mAg={p_lat0[1]:.3f}({e_lat0[1]:.3f}), Dg0={4*p_lat0[2]:+.3f}({4*e_lat0[2]:.3f})")
    print(f"  [Reviewer Request 2 Audit - WITHDRAWN] Old 22pt joint (+lattice):  mAg={p_oldj[1]:.3f}({e_oldj[1]:.3f}), Dg0={4*p_oldj[2]:+.3f}({4*e_oldj[2]:.3f})")
    print("  -> Confirmed lattice-dominated (shifts by only 0.008 GeV and 0.07); REPLACED below by genuine J/psi-only determinations!")
    assert abs(p_lat0[1] - 1.261) < 0.005 and abs(4*p_lat0[2] + 1.858) < 0.01
    assert abs(p_oldj[1] - 1.269) < 0.005 and abs(4*p_oldj[2] + 1.930) < 0.01

    # Verify rotated (u,v) quadrature convergence to <1e-4 on prof_mA before running full 3D grids
    _mA_chk = np.array([1.262, 1.45, 1.65, 1.85, 2.20])
    _C0_chk = np.array([-2.0, -0.5, -0.2]); _mC_chk = np.array([0.60, 1.00, 1.80])
    _q65 = gpd_corr_lognorm_3d(s_22, cq4, cg4, _mA_chk, _C0_chk, _mC_chk, n_v=65, n_u=95)
    _q111 = gpd_corr_lognorm_3d(s_22, cq4, cg4, _mA_chk, _C0_chk, _mC_chk, n_v=111, n_u=151)
    _qerr22 = float(np.max(np.abs((np.min(_q65, axis=(1,2)) - np.min(_q65)) - (np.min(_q111, axis=(1,2)) - np.min(_q111)))))
    _q75_53 = gpd_corr_lognorm_3d(s_53, cq4, cg4, _mA_chk, _C0_chk, _mC_chk, n_v=75, n_u=111)
    _q111_53 = gpd_corr_lognorm_3d(s_53, cq4, cg4, _mA_chk, _C0_chk, _mC_chk, n_v=111, n_u=151)
    _qerr53 = float(np.max(np.abs((np.min(_q75_53, axis=(1,2)) - np.min(_q75_53)) - (np.min(_q111_53, axis=(1,2)) - np.min(_q111_53)))))
    print(f"  [Quadrature check] Rotated (u,v) convergence vs 111x151 max |Delta prof_mA|: 22pt(65x95)={_qerr22:.2e}, 53pt(75x111)={_qerr53:.2e}")
    assert _qerr22 < 1e-4 and _qerr53 < 1e-4

    # Genuine J/psi-only NLO GPD 3D grid posteriors (ZERO Hackett gluon data in the objective!)
    mA_3d_arr = np.sort(np.unique(np.concatenate([np.linspace(0.45, 2.75, 47), [0.875, 1.262]])))
    C0_3d_arr = np.linspace(-2.5, 0.0, 51)     # Dg(0) in [-10, 0]
    mC_3d_arr = np.linspace(0.35, 2.85, 51)

    def _trap_w(x):
        w = np.empty_like(x)
        w[0] = 0.5 * (x[1] - x[0]); w[-1] = 0.5 * (x[-1] - x[-2])
        w[1:-1] = 0.5 * (x[2:] - x[:-2])
        return w

    def analyze_jpsi_only_3d(label, nll2, Ag0=0.414, mAq=1.477, Aq0_rT=0.586, Dq0_rT=-1.30, Dq0_err=0.49, mCq_gj=0.81):
        fmin = float(np.min(nll2))
        idx = np.unravel_index(int(np.argmin(nll2)), nll2.shape)
        mA_b, Dg0_b, mC_b = float(mA_3d_arr[idx[0]]), float(4.0*C0_3d_arr[idx[1]]), float(mC_3d_arr[idx[2]])
        prof_mA = np.min(nll2, axis=(1, 2)) - fmin
        d1262 = float(prof_mA[int(np.argmin(np.abs(mA_3d_arr - 1.262)))])
        mA_1s = mA_3d_arr[prof_mA <= 1.0]

        dmA = _trap_w(mA_3d_arr); dC0 = _trap_w(C0_3d_arr); dmC = _trap_w(mC_3d_arr)
        w = np.exp(-0.5 * (nll2 - fmin)) * (dmA[:, None, None] * dC0[None, :, None] * dmC[None, None, :])
        w /= np.sum(w)

        mA_g3 = np.broadcast_to(mA_3d_arr[:, None, None], nll2.shape)
        Dg0_g3 = np.broadcast_to(4.0 * C0_3d_arr[None, :, None], nll2.shape)
        mC_g3 = np.broadcast_to(mC_3d_arr[None, None, :], nll2.shape)

        def qstats(v3d):
            v = v3d.ravel(); ww = w.ravel()
            o = np.argsort(v); vs = v[o]; ws = np.cumsum(ww[o])
            q16, q50, q84 = np.interp([0.158655, 0.5, 0.841345], ws, vs)
            return float(q50), float(q16), float(q84)

        qA = qstats(mA_g3); qD = qstats(Dg0_g3); qM = qstats(mC_g3)
        Ag_med, Ag_16, Ag_84, Ag_map = [], [], [], []
        Dg_med, Dg_16, Dg_84, Dg_map = [], [], [], []
        for mtv in t_grid:
            q50, q16, q84 = qstats(Ag0 / (1.0 + mtv / mA_g3**2)**2)
            Ag_med.append(q50); Ag_16.append(q16); Ag_84.append(q84); Ag_map.append(Ag0 / (1.0 + mtv / mA_b**2)**2)
            q50, q16, q84 = qstats(Dg0_g3 / (1.0 + mtv / mC_g3**2)**3)
            Dg_med.append(q50); Dg_16.append(q16); Dg_84.append(q84); Dg_map.append(Dg0_b / (1.0 + mtv / mC_b**2)**3)

        # Propagate posterior samples into RG-invariant D_tot(0), r_Theta and Syamtomov GJ SDMEs
        rng = np.random.default_rng(42)
        flat_idx = rng.choice(w.size, size=8000, p=w.ravel())
        iA_s, iC_s, im_s = np.unravel_index(flat_idx, nll2.shape)
        mA_s = mA_3d_arr[iA_s]; Dg0_s = 4.0 * C0_3d_arr[iC_s]; mC_s = mC_3d_arr[im_s]
        Dq0_s = rng.normal(Dq0_rT, Dq0_err, size=8000)
        Dtot_s = Dg0_s + Dq0_s
        rT_s = np.sqrt(np.maximum(0.0, (6.0*(2.0*Ag0/mA_s**2 + 2.0*Aq0_rT/mAq**2) - (9.0/(2.0*M_N**2))*Dtot_s)*HBAR_C_FM**2))
        Dtot_q = np.percentile(Dtot_s, [15.8655, 50.0, 84.1345])
        rT_q = np.percentile(rT_s, [15.8655, 50.0, 84.1345])

        # Consistent momentum sum rule Aq(0) = 1 - Ag(0) = Aq0_rT in Syamtomov Eq. (4) & (6)!
        mt_gj = 2.0; Aq2 = Aq0_rT/(1+mt_gj/mAq**2)**2; Dq2 = Dq0_rT/(1+mt_gj/mCq_gj**2)**2
        gp_s, r00_s, r1m1_s, sens_s, ctrl_s = [], [], [], [], []
        for k in range(2000):
            ag2 = Ag0/(1+mt_gj/mA_s[k]**2)**2; dg2 = Dg0_s[k]/(1+mt_gj/mC_s[k]**2)**3
            gp = gamma_phi_v3(mt_gj, ag2, Aq2, 0.0, 0.0, dg2, Dq2)
            r00, r1m1, sens, ctrl, _, _ = syamtomov_gj_v3(4.30, mt_gj, ag2, 0.0, gp)
            gp_s.append(gp); r00_s.append(r00); r1m1_s.append(r1m1); sens_s.append(sens); ctrl_s.append(ctrl)
        gj_q = {
            "gphi": np.percentile(gp_s,   [15.8655, 50.0, 84.1345]),
            "r00":  np.percentile(r00_s,  [15.8655, 50.0, 84.1345]),
            "r1m1": np.percentile(r1m1_s, [15.8655, 50.0, 84.1345]),
            "sens": np.percentile(sens_s, [15.8655, 50.0, 84.1345]),
            "ctrl": np.percentile(ctrl_s, [15.8655, 50.0, 84.1345]),
        }
        print(f"\n  [J/psi-ONLY: {label}]  fmin={fmin:.2f}, dchi2(1.262)={d1262:.2f} ({np.sqrt(max(0,d1262)):.2f}s)")
        print(f"    MAP: mA={mA_b:.3f} (prof 1s [{mA_1s[0]:.3f},{mA_1s[-1]:.3f}]), Dg0={Dg0_b:+.2f}, mC={mC_b:.3f}")
        print(f"    Bayes med [16,84]: mA={qA[0]:.3f} [{qA[1]:.3f},{qA[2]:.3f}], Dg0={qD[0]:+.2f} [{qD[1]:+.2f},{qD[2]:+.2f}], mC={qM[0]:.3f} [{qM[1]:.3f},{qM[2]:.3f}]")
        print(f"    Finite-t: Ag(1.0)={Ag_med[3]:.3f} [{Ag_16[3]:.3f},{Ag_84[3]:.3f}], Ag(2.0)={Ag_med[5]:.3f} [{Ag_16[5]:.3f},{Ag_84[5]:.3f}] | Dg(1.0)={Dg_med[3]:+.3f} [{Dg_16[3]:+.3f},{Dg_84[3]:+.3f}], Dg(2.0)={Dg_med[5]:+.3f} [{Dg_16[5]:+.3f},{Dg_84[5]:+.3f}]")
        return {
            "fmin": fmin, "d1262": d1262, "map": (mA_b, Dg0_b, mC_b), "prof_mA_1s": (float(mA_1s[0]), float(mA_1s[-1])),
            "mA_q": qA, "Dg0_q": qD, "mC_q": qM,
            "Ag_med": np.array(Ag_med), "Ag_16": np.array(Ag_16), "Ag_84": np.array(Ag_84), "Ag_map": np.array(Ag_map),
            "Dg_med": np.array(Dg_med), "Dg_16": np.array(Dg_16), "Dg_84": np.array(Dg_84), "Dg_map": np.array(Dg_map),
            "Dtot_q": Dtot_q, "rT_q": rT_q, "gj_q": gj_q,
        }

    # Evaluate primary & sensitivity J/psi-only 3D posteriors (exact converged rotated (u,v) quadrature)
    c2_22_mc_exp, _ = gpd_chi2_grid_3d(s_22, cq4,   cg4,   mA_3d_arr, C0_3d_arr, mC_3d_arr, mode="exp_only")
    c2_22_mc_nod, _ = gpd_chi2_grid_3d(s_22, cq4,   cg4,   mA_3d_arr, C0_3d_arr, mC_3d_arr, mode="cff_nodet", d_cff=0.40)
    nll_22_mc_cor   = gpd_corr_lognorm_3d(s_22, cq4, cg4,  mA_3d_arr, C0_3d_arr, mC_3d_arr, d_cff=0.40, n_v=65, n_u=95)
    nll_22_hi_cor   = gpd_corr_lognorm_3d(s_22, cq_hi, cg_hi, mA_3d_arr, C0_3d_arr, mC_3d_arr, d_cff=0.40, n_v=65, n_u=95)
    c2_53_mc_exp, _ = gpd_chi2_grid_3d(s_53, cq4,   cg4,   mA_3d_arr, C0_3d_arr, mC_3d_arr, mode="exp_only")
    nll_53_mc_cor   = gpd_corr_lognorm_3d(s_53, cq4, cg4,  mA_3d_arr, C0_3d_arr, mC_3d_arr, d_cff=0.40, n_v=75, n_u=111)
    # Non-lattice quark background sensitivity test on 22pt CORR-CFF
    nll_22_qalt     = gpd_corr_lognorm_3d(s_22, cq4, cg4,  mA_3d_arr, C0_3d_arr, mC_3d_arr, d_cff=0.40, n_v=65, n_u=95,
                                          mAq=1.20, Cq0=-0.40, mCq=0.90)

    jo_22_exp  = analyze_jpsi_only_3d("22pt (xi>0.45,-t<=2.5) muF=mc   exp_only",            c2_22_mc_exp)
    jo_22_cor  = analyze_jpsi_only_3d("22pt (xi>0.45,-t<=2.5) muF=mc   CORR-CFF LogN(0.40)",  nll_22_mc_cor)
    jo_22_nod  = analyze_jpsi_only_3d("22pt (xi>0.45,-t<=2.5) muF=mc   cff40_nodet",          c2_22_mc_nod)
    jo_22_hi   = analyze_jpsi_only_3d("22pt (xi>0.45,-t<=2.5) muF=MJ   CORR-CFF LogN(0.40)",  nll_22_hi_cor)
    jo_53_exp  = analyze_jpsi_only_3d("53pt (xi>0.40,-t<=2.0) muF=mc   exp_only",             c2_53_mc_exp)
    jo_53_cor  = analyze_jpsi_only_3d("53pt (xi>0.40,-t<=2.0) muF=mc   CORR-CFF LogN(0.40)",  nll_53_mc_cor)
    jo_22_qalt = analyze_jpsi_only_3d("22pt muF=mc CORR-CFF [Non-lat quark mAq=1.20,Dq=-1.6]", nll_22_qalt, mAq=1.20, Dq0_rT=-1.60, mCq_gj=0.90)

    # Prior-box sensitivity check on Dg(0) ridge (re-using exact nll_22_mc_cor for [-6,0] vs [-10,0])
    print("\n  --- Prior-Box Sensitivity Check (Dg(0) in [-6,0] vs [-10,0] vs [-16,0] on 22pt CORR-CFF) ---")
    for b_lab, Dg_lo in [("Dg0 in [-6, 0]", -6.0), ("Dg0 in [-10, 0] (default)", -10.0), ("Dg0 in [-16, 0]", -16.0)]:
        if Dg_lo == -10.0:
            _nll = nll_22_mc_cor; _c0a = C0_3d_arr
        elif Dg_lo == -6.0:
            _msk = (4.0 * C0_3d_arr >= -6.0 - 1e-9)
            _nll = nll_22_mc_cor[:, _msk, :]; _c0a = C0_3d_arr[_msk]
        else:
            _c0a = np.linspace(-4.0, 0.0, 41)
            _nll = gpd_corr_lognorm_3d(s_22, cq4, cg4, mA_3d_arr, _c0a, mC_3d_arr, d_cff=0.40, n_v=65, n_u=95)
        _fm = float(np.min(_nll))
        _w = np.exp(-0.5*(_nll - _fm)) * (_trap_w(mA_3d_arr)[:,None,None]*_trap_w(_c0a)[None,:,None]*_trap_w(mC_3d_arr)[None,None,:])
        _w /= np.sum(_w)
        def _qs(arr3):
            v = arr3.ravel(); o = np.argsort(v); return np.interp([0.158655, 0.5, 0.841345], np.cumsum(_w.ravel()[o]), v[o])
        _Dg0_q = _qs(np.broadcast_to(4.0*_c0a[None,:,None], _nll.shape))
        _Ag1_q = _qs(np.broadcast_to(0.414/(1.0 + 1.0/mA_3d_arr[:,None,None]**2)**2, _nll.shape))
        _Dg1_q = _qs(np.broadcast_to(4.0*_c0a[None,:,None]/(1.0 + 1.0/mC_3d_arr[None,None,:]**2)**3, _nll.shape))
        print(f"    {b_lab:26s}: Dg0={_Dg0_q[1]:+5.2f} [{_Dg0_q[0]:+6.2f},{_Dg0_q[2]:+5.2f}] | Ag(1.0)={_Ag1_q[1]:.3f} [{_Ag1_q[0]:.3f},{_Ag1_q[2]:.3f}] | Dg(1.0)={_Dg1_q[1]:+.3f} [{_Dg1_q[0]:+.3f},{_Dg1_q[2]:+.3f}]")

    assert jo_22_cor["mA_q"][0] > 1.70 and jo_22_cor["d1262"] > 3.0
    assert abs(jo_22_cor["Dg_med"][3] + 0.206) < 0.02 and abs(jo_22_cor["Dg_med"][5] + 0.060) < 0.015

    # =========================================================================
    # SECTION 4: Three Independent Physical Cross-Checks (Using Genuine J/psi-Only NLO GPD!)
    # =========================================================================
    print("\n[4A] MODEL-INDEPENDENT 5-SLICE FIXED-t ENERGY SCALING (145 PTS, UPGRADING 2404.18776)")
    slices = [(0.55, 0.85, 0.70), (0.85, 1.15, 1.00), (1.15, 1.45, 1.30), (1.45, 1.85, 1.65), (1.85, 2.45, 2.15)]
    s_ref = M_N**2 + 2*M_N*9.80
    a_vals, a_errs, c2_mb5, c2_kin5, c2_19_5 = [], [], 0.0, 0.0, 0.0
    E1, E2 = 8.95, 10.65
    s1, s2 = M_N**2 + 2*M_N*E1, M_N**2 + 2*M_N*E2
    dlnS = np.log((s2 - M_N**2) / (s1 - M_N**2))
    for lo, hi, tc in slices:
        sub = [p for p in diff if lo <= p["mt"] < hi and p["y"] > 0]
        Es = np.array([p["E"] for p in sub]); mts = np.array([p["mt"] for p in sub])
        ys = np.array([p["y"] for p in sub]); ers = np.array([p["pt_err"] for p in sub]); exs = np.array([p["exp"] for p in sub])
        us = np.log((M_N**2 + 2*M_N*Es - M_N**2) / (s_ref - M_N**2)); dts = mts - tc
        ps, es, _, _, _ = fit_hess(lambda q: chi2_nuis(np.exp(q[0] + q[1]*us - q[2]*dts), ys, ers, exs, True)[0],
                                   [np.log(np.median(ys)), 3.0, 1.5], [(-10,5),(-5,15),(0,8)], len(sub))
        ae = 0.5*(ps[1] + 2.0); aee = 0.5*es[1]
        mb1, mb2 = dsdt_mb_vec([E1, E2], [tc, tc], lam=8.13, NV2=5.27e-5, Ag0=0.430, kN=0.388, mS=0.630)
        amb = 0.5*(np.log(mb2/mb1)/dlnS + 2.0)
        Rk1 = (_F_mz19(s1, -tc)*(2*tc + 8*M_N**2)/(4*M_N**2))/((9/128)*s1**4)
        Rk2 = (_F_mz19(s2, -tc)*(2*tc + 8*M_N**2)/(4*M_N**2))/((9/128)*s2**4)
        akin = 0.5*(np.log((Rk2*mb2)/(Rk1*mb1))/dlnS + 2.0)
        a19 = 0.5*(np.log(dsdt_mz19(E2, tc, p19n[0], p19n[1], p19n[2]) / dsdt_mz19(E1, tc, p19n[0], p19n[1], p19n[2]))/dlnS + 2.0)
        a_vals.append(ae); a_errs.append(aee)
        c2_mb5 += ((ae - amb)/aee)**2; c2_kin5 += ((ae - akin)/aee)**2; c2_19_5 += ((ae - a19)/aee)**2
        print(f"  -t in [{lo:.2f},{hi:.2f}] (n={len(sub):2d}): alpha_eff = {ae:.2f}({aee:.2f}) | MB={amb:.2f} ({(ae-amb)/aee:+.1f}s), MB+Rkin={akin:.2f}, mz19={a19:.2f}")
    w5 = 1.0/np.array(a_errs)**2
    a_mean = float(np.sum(w5*np.array(a_vals))/np.sum(w5)); a_err = float(1.0/np.sqrt(np.sum(w5)))
    print(f"  Weighted mean: alpha_eff = {a_mean:.2f} +/- {a_err:.2f} | 5-slice chi2: MB={c2_mb5:.1f}, MB+Rkin={c2_kin5:.1f}, mz19={c2_19_5:.1f}")
    assert abs(a_mean - 3.58) < 0.05 and c2_mb5 > 140.0 and c2_19_5 < 8.0

    print("\n[4B] RG-INVARIANT SCALAR TRACE / EOS CROSS-CHECK (CAO-GUO-LI 2411.13398: Dtot=-3.38(35), r_Theta=0.97(3) fm)")
    def rg_chk(Ag0, Ag_sl, Dg0, Dg0_e, Dq0=-1.30, Dq0_e=0.49, Aq0=0.510, Aq_sl=0.510*2/1.477**2):
        Atot_sl = Ag_sl + Aq_sl*((1.0 - Ag0)/Aq0)
        Dtot = Dg0 + Dq0; Dtote = float(np.hypot(Dg0_e, Dq0_e))
        r2T = (6*Atot_sl - (9/(2*M_N**2))*Dtot)*HBAR_C_FM**2
        rT = float(np.sqrt(r2T)); rTe = float(0.5*(9/(2*M_N**2))*Dtote*HBAR_C_FM**2 / rT)
        sD = (Dtot - CGL["Dtot0"]) / np.hypot(Dtote, CGL["Dtot0_err"])
        sR = (rT - CGL["r_Theta"]) / np.hypot(rTe, CGL["r_Theta_err"])
        return Dtot, Dtote, rT, rTe, sD, sR

    sl_mb = float((softwall_Ag_j2(0.0, 0.414, pmb[0]) - softwall_Ag_j2(1e-4, 0.414, pmb[0])) / 1e-4)
    rg_sym = [
        ("Hackett24_dipole",       rg_chk(0.501, 2*0.501/1.262**2, -2.57, 0.84)),
        ("hQCD_mz19_fixedN",       rg_chk(0.414, 3*0.414/p19n[0]**2, 4*p19n[1], 4*e19n[1])),
        ("hQCD_mz19_freeN",        rg_chk(0.414, 3*0.414/p19f[0]**2, 4*p19f[1], 4*e19f[1])),
        ("MB_hQCD_2607_inverted",  rg_chk(0.414, sl_mb, Dg0_mb, Dg0_mb_e)),
    ]
    for name, (Dt, Dte, rT, rTe, sD, sR) in rg_sym:
        print(f"  {name:34s}: Dtot(0)={Dt:+5.2f}({Dte:.2f}) [{sD:+5.2f}s] | r_Theta={rT:.3f}({rTe:.3f}) fm [{sR:+5.2f}s]")
    # Genuine J/psi-only NLO GPD rows (asymmetric 68% credible intervals, external Hackett Dq0=-1.30(49)):
    for name, jres in [
        ("J/psi-only NLO GPD 22pt (CORR-CFF)", jo_22_cor),
        ("J/psi-only NLO GPD 22pt (exp_only)", jo_22_exp),
        ("J/psi-only NLO GPD 22pt (cff40_nd)", jo_22_nod),
        ("J/psi-only NLO GPD 22pt (MJ, CORR)", jo_22_hi),
        ("J/psi-only NLO GPD 53pt (CORR-CFF)", jo_53_cor),
    ]:
        dq = jres["Dtot_q"]; rq = jres["rT_q"]
        # Asymmetric pull against CGL using the side facing CGL
        d_sig = (dq[1] - CGL["Dtot0"]) / np.hypot((dq[2] - dq[1]) if dq[1] < CGL["Dtot0"] else (dq[1] - dq[0]), CGL["Dtot0_err"])
        r_sig = (rq[1] - CGL["r_Theta"]) / np.hypot((rq[2] - rq[1]) if rq[1] < CGL["r_Theta"] else (rq[1] - rq[0]), CGL["r_Theta_err"])
        print(f"  {name:34s}: Dtot(0)={dq[1]:+5.2f} [{dq[0]:+5.2f},{dq[2]:+5.2f}] ({d_sig:+4.2f}s) | r_Theta={rq[1]:.3f} [{rq[0]:.3f},{rq[2]:.3f}] fm ({r_sig:+4.2f}s)")
    assert rg_sym[3][1][4] > 3.0 and (jo_22_cor["Dtot_q"][0] < CGL["Dtot0"] < jo_22_cor["Dtot_q"][2])

    print("\n[4C] CORRECTED SYAMTOMOV (2609.33908v3 Eq. 6, Sec. 5.1 & App. D.4) GJ POLARIZATION FILTER PREDICTIONS")
    # Benchmark exact 2609.33908v3 Eq. (6), (14)-(15) & Table 7 (M=0.94, Mv=3.10 at E_gamma=8.52 GeV, -t=2.0 GeV^2)
    W_bm = np.sqrt(0.94**2 + 2.0*0.94*8.52); mt_bm = 2.0
    ag_bm = 0.501/(1+mt_bm/1.262**2)**2; aq_bm = 0.510/(1+mt_bm/1.477**2)**2
    jg_bm = 0.255/(1+mt_bm/1.399**2)**2; jq_bm = 0.251/(1+mt_bm/1.620**2)**2
    bg_bm = 2.0*jg_bm - ag_bm; bq_bm = 2.0*jq_bm - aq_bm
    dg_bm = -2.57/(1+mt_bm/0.538**2)**2; dq_bm = -1.30/(1+mt_bm/0.810**2)**2
    gp_bm = gamma_phi_v3(mt_bm, ag_bm, aq_bm, bg_bm, bq_bm, dg_bm, dq_bm, M=0.94)
    r00_bm, r1m1_bm, _, _, aL_max_bm, RFL_bm = syamtomov_gj_v3(W_bm, mt_bm, ag_bm, bg_bm, gp_bm, M=0.94, Mv=3.10)
    r00_tt, r1m1_tt, _, _, _, _ = syamtomov_gj_v3(W_bm, mt_bm, 1.0, 0.38211, 0.0, M=0.94, Mv=3.10)
    print(f"  2609.33908v3 benchmark (E=8.52, -t=2.0, M=0.94, Mv=3.10): Gamma_phi^R={gp_bm:+.4f} GeV (pub +0.005 [-0.021,+0.053]), aL_max={aL_max_bm:.5f} (pub -0.15540), affine R_FL={RFL_bm:+.5f} verified <1e-10; dipole TT (0.3832, 0.0482) matched as ({r00_tt:.4f}, {r1m1_tt:.4f})")
    assert abs(aL_max_bm + 0.15540) < 1e-4 and abs(gp_bm) < 0.01 and abs(r00_tt - 0.3832) < 1e-4 and abs(r1m1_tt - 0.0482) < 1e-4

    print("  --- Model Comparison at W = 4.30 GeV, -t = 2.0 GeV^2 (enforcing Aq(0)=1-Ag(0) for CT18-anchored models) ---")
    mt_gj = 2.0; Dq2 = -1.30/(1+mt_gj/0.81**2)**2
    Aq2_H = 0.510/(1+mt_gj/1.477**2)**2      # Hackett Table S1 Aq(0)=0.510 (with Hackett Ag(0)=0.501)
    Aq2_C = 0.586/(1+mt_gj/1.477**2)**2      # CT18 momentum sum rule Aq(0)=1-0.414=0.586 (2609.33908v3 Eq. 4)
    sdme_cases = [
        ("Hackett_lat (Bg=0)",        0.501/(1+mt_gj/1.262**2)**2, Aq2_H, 0.0, 0.0, -2.57/(1+mt_gj/0.538**2)**2),
        ("Hackett_lat (ETMC Bg+1s)",  0.501/(1+mt_gj/1.262**2)**2, Aq2_H, (ETMC["Bg0"]+ETMC["Bg0_err"])/(1+mt_gj/1.262**2)**2, -(ETMC["Bg0"]+ETMC["Bg0_err"])/(1+mt_gj/1.262**2)**2, -2.57/(1+mt_gj/0.538**2)**2),
        ("hQCD_mz19_freeN",           0.414/(1+mt_gj/p19f[0]**2)**3, Aq2_C, 0.0, 0.0, 4*p19f[1]/(1+mt_gj/p19f[2]**2)**3),
        ("hQCD_mz19_fixedN",          0.414/(1+mt_gj/p19n[0]**2)**3, Aq2_C, 0.0, 0.0, 4*p19n[1]/(1+mt_gj/p19n[2]**2)**3),
        ("MB_hQCD_2607_inverted",     float(softwall_Ag_j2(mt_gj, 0.414, pmb[0])), Aq2_C, 0.0, 0.0, float(-(4*M_N**2/3)*softwall_Ag_j2(mt_gj, 0.414, pmb[0])/(mt_gj + pmb[1]**2))),
    ]
    sdme_vals = {}
    for lab, agv, aqv, bgv, bqv, dgv in sdme_cases:
        gp = gamma_phi_v3(mt_gj, agv, aqv, bgv, bqv, dgv, Dq2)
        r00, r1m1, sens, ctrl, _, _ = syamtomov_gj_v3(4.30, mt_gj, agv, bgv, gp)
        sdme_vals[lab] = (r00, r1m1, sens, ctrl)
        print(f"  {lab:32s}: Gphi={gp:+.4f} | rho0_00={r00:.4f}, rho0_1m1={r1m1:+.4f}, (Re r1_10-Im r2_10)={sens:+.4f}, ctrl={ctrl:+.4f}")

    for lab, jres in [
        ("J/psi-only NLO GPD 22pt (CORR)", jo_22_cor),
        ("J/psi-only NLO GPD 22pt (exp)",  jo_22_exp),
        ("J/psi-only NLO GPD 22pt (nodet)",jo_22_nod),
        ("J/psi-only NLO GPD 22pt (MJ)",   jo_22_hi),
    ]:
        gq = jres["gj_q"]
        print(f"  {lab:32s}: Gphi={gq['gphi'][1]:+.4f} [{gq['gphi'][0]:+.4f},{gq['gphi'][2]:+.4f}] | rho0_00={gq['r00'][1]:.4f} [{gq['r00'][0]:.4f},{gq['r00'][2]:.4f}], rho0_1m1={gq['r1m1'][1]:+.4f} [{gq['r1m1'][0]:+.4f},{gq['r1m1'][2]:+.4f}], sens={gq['sens'][1]:+.4f} [{gq['sens'][0]:+.4f},{gq['sens'][2]:+.4f}], ctrl={gq['ctrl'][1]:+.4f} [{gq['ctrl'][0]:+.4f},{gq['ctrl'][2]:+.4f}]")

    for i, nm in enumerate(["rho0_00", "rho0_1m1", "Re r1_10-Im r2_10", "Re r1_10+Im r2_10"]):
        dDg = abs(sdme_vals["hQCD_mz19_freeN"][i] - sdme_vals["Hackett_lat (Bg=0)"][i])
        dBg = abs(sdme_vals["Hackett_lat (ETMC Bg+1s)"][i] - sdme_vals["Hackett_lat (Bg=0)"][i])
        print(f"  Discriminant ratio |Delta(mz19-Hackett) / Delta_Bg(1s)| [{nm:16s}]: {dDg:.4f} / {dBg:.4f} = {dDg/dBg:.2f}x")
    d_r00_ratio = abs(sdme_vals["hQCD_mz19_freeN"][0] - sdme_vals["Hackett_lat (Bg=0)"][0]) / abs(sdme_vals["Hackett_lat (ETMC Bg+1s)"][0] - sdme_vals["Hackett_lat (Bg=0)"][0])
    d_sens_ratio = abs(sdme_vals["hQCD_mz19_freeN"][2] - sdme_vals["Hackett_lat (Bg=0)"][2]) / abs(sdme_vals["Hackett_lat (ETMC Bg+1s)"][2] - sdme_vals["Hackett_lat (Bg=0)"][2])
    assert d_sens_ratio > 9.0 and d_sens_ratio > 3.0 * d_r00_ratio

    # =========================================================================
    # SECTION 5: MASTER 5-WAY UNCERTAINTY BUDGET OVER 0 <= -t <= 2 GeV^2 (MSbar, 2 GeV)
    # =========================================================================
    print("\n[5] MASTER 5-WAY UNCERTAINTY BUDGET OVER 0 <= -t <= 2 GeV^2 (MSbar, mu = 2 GeV) -- GENUINE J/psi-ONLY")
    Ag_lat_dip = p_ub[0]/(1+t_grid/p_ub[1]**2)**2
    Dg_lat_dip = p_ub[2]/(1+t_grid/p_ub[3]**2)**2

    def c2_ub_trip(p):
        Ag_m = p[0]/(1+mt_l/p[1]**2)**3; Dg_m = p[2]/(1+mtD_l/p[3]**2)**3
        wA = 1.0/var_Ag_pt; iz2 = 1.0/sigZ_ag**2
        zh = (np.sum(wA*lat["Ag"]*Ag_m) + iz2)/(np.sum(wA*Ag_m**2) + iz2)
        return float(np.sum(wA*(lat["Ag"] - zh*Ag_m)**2) + ((zh-1)/sigZ_ag)**2 + np.sum((lat["Dg"] - Dg_m)**2/var_Dg))
    p_ubt, _, _, _, _ = fit_hess(c2_ub_trip, [0.49, 1.64, -1.80, 0.85], [(0.1,0.9),(0.3,4),(-15,2),(0.2,4)], 67)
    Ag_lat_trp = p_ubt[0]/(1+t_grid/p_ubt[1]**2)**3; Dg_lat_trp = p_ubt[2]/(1+t_grid/p_ubt[3]**2)**3

    t_cut = 4*0.170**2
    zv = lambda x: (np.sqrt(t_cut + x) - np.sqrt(t_cut)) / (np.sqrt(t_cut + x) + np.sqrt(t_cut))
    zA_l, zD_l, z_g = zv(mt_l), zv(mtD_l), zv(t_grid)
    def c2_ub_z2(p):
        Ag_m = p[0] + p[1]*zA_l + p[2]*zA_l**2; Dg_m = p[3] + p[4]*zD_l + p[5]*zD_l**2
        wA = 1.0/var_Ag_pt; iz2 = 1.0/sigZ_ag**2
        zh = (np.sum(wA*lat["Ag"]*Ag_m) + iz2)/(np.sum(wA*Ag_m**2) + iz2)
        return float(np.sum(wA*(lat["Ag"] - zh*Ag_m)**2) + ((zh-1)/sigZ_ag)**2 + np.sum((lat["Dg"] - Dg_m)**2/var_Dg))
    p_ubz, _, _, _, _ = fit_hess(c2_ub_z2, [0.51, -0.8, 0.3, -2.2, 5.0, -3.0], [(-5,5)]*6, 67)
    Ag_lat_z2 = p_ubz[0] + p_ubz[1]*z_g + p_ubz[2]*z_g**2
    Dg_lat_z2 = p_ubz[3] + p_ubz[4]*z_g + p_ubz[5]*z_g**2

    # ALL reaction-model curves are strictly J/psi-only at common CT18 Ag(0)=0.414!
    Ag_19 = 0.414/(1+t_grid/p19f[0]**2)**3; Dg_19 = 4*p19f[1]/(1+t_grid/p19f[2]**2)**3
    Ag_22 = 0.414/(1+t_grid/p22f[0]**2)**3; Dg_22 = 4*p22f[1]/(1+t_grid/p22f[2]**2)**3
    Ag_gpd = jo_22_cor["Ag_med"]; Ag_gpd_hw = 0.5*(jo_22_cor["Ag_84"] - jo_22_cor["Ag_16"])
    Dg_gpd = jo_22_cor["Dg_med"]; Dg_gpd_hw = 0.5*(jo_22_cor["Dg_84"] - jo_22_cor["Dg_16"])
    Ag_mb = softwall_Ag_j2(t_grid, 0.414, pmb[0]); Dg_mb_g = -(4*M_N**2/3)*Ag_mb/(t_grid + pmb[1]**2)

    def prop_trip(p, cov, Ag0_fixed=0.414):
        errA, errD = [], []
        for mtv in t_grid:
            gA = np.array([Ag0_fixed*6*mtv/((p[0]**3)*(1+mtv/p[0]**2)**4), 0.0, 0.0, 0.0])
            gD = np.array([0.0, 4.0/(1+mtv/p[2]**2)**3, 4*p[1]*6*mtv/((p[2]**3)*(1+mtv/p[2]**2)**4), 0.0])
            errA.append(float(np.sqrt(max(0.0, gA @ cov @ gA))))
            errD.append(float(np.sqrt(max(0.0, gD @ cov @ gD))))
        return np.array(errA), np.array(errD)
    eA_exp, eD_exp = prop_trip(p19f, cov19f)

    lat_cont_A = np.abs(Ag_lat_dip * (Ag3_etmc / p_ub[0] - 1.0))
    lat_stat_A = np.interp(t_grid, mt_l, Ag_err_l)
    lat_stat_D = np.array([e_ub[2]] + [float(np.interp(x, mtD_l, Dg_err_l)) for x in t_grid[1:]])
    extrap_A = 0.5*(np.maximum.reduce([Ag_lat_dip, Ag_lat_trp, Ag_lat_z2]) - np.minimum.reduce([Ag_lat_dip, Ag_lat_trp, Ag_lat_z2]))
    extrap_D = 0.5*(np.maximum.reduce([Dg_lat_dip, Dg_lat_trp, Dg_lat_z2]) - np.minimum.reduce([Dg_lat_dip, Dg_lat_trp, Dg_lat_z2]))
    # Genuine J/psi-only reaction half-spread across mz19(freeN), mz22(freeN), and J/psi-only NLO GPD (22pt CORR-CFF)
    react_A = 0.5*(np.maximum.reduce([Ag_19, Ag_22, Ag_gpd]) - np.minimum.reduce([Ag_19, Ag_22, Ag_gpd]))
    react_D = 0.5*(np.maximum.reduce([Dg_19, Dg_22, Dg_gpd]) - np.minimum.reduce([Dg_19, Dg_22, Dg_gpd]))
    scheme_A = np.hypot(0.0125*(Ag_lat_dip/Ag_lat_dip[0]), 0.01*Ag_lat_dip)
    scheme_D = 0.04*np.abs(Dg_lat_dip)

    print("  --- A_g(t) Budget in MSbar(2 GeV) [GPD column = genuine J/psi-only 22pt CORR-CFF med +/- half-width] ---")
    print("   -t   | Lat(dip) | mz19(fN) | GPD(J22-only)   | MB(2607) | Exp   | React | Extrap| Scheme| LatSt | LatCont")
    for i, mtv in enumerate(t_grid):
        print(f"  {mtv:5.2f} |  {Ag_lat_dip[i]:6.3f}  |  {Ag_19[i]:6.3f}  | {Ag_gpd[i]:5.3f} +/- {Ag_gpd_hw[i]:5.3f} |  {Ag_mb[i]:6.3f}  | {eA_exp[i]:.3f} | {react_A[i]:.3f} | {extrap_A[i]:.3f} | {scheme_A[i]:.3f} | {lat_stat_A[i]:.3f} | {lat_cont_A[i]:.3f}")

    print("\n  --- D_g(t) Budget in MSbar(2 GeV) [GPD column = genuine J/psi-only 22pt CORR-CFF med [16%, 84%]] ---")
    print("   -t   | Lat(dip) | mz19(fN) | GPD(J22-only) [16%,84%]  | MB(2607) | Exp   | React | Extrap| Scheme| LatSt")
    for i, mtv in enumerate(t_grid):
        print(f"  {mtv:5.2f} | {Dg_lat_dip[i]:+7.3f}  | {Dg_19[i]:+7.3f}  | {Dg_gpd[i]:+6.3f} [{jo_22_cor['Dg_16'][i]:+6.3f},{jo_22_cor['Dg_84'][i]:+6.3f}] | {Dg_mb_g[i]:+7.3f}  | {eD_exp[i]:.3f} | {react_D[i]:.3f} | {extrap_D[i]:.3f} | {scheme_D[i]:.3f} | {lat_stat_D[i]:.3f}")

    # Assert key revised budget conclusions:
    # Reaction spread on A_g now rivals/exceeds LatCont at -t >= 1.0 GeV^2!
    assert react_A[3] >= 0.040 and react_A[5] > lat_cont_A[5]
    # Reaction spread on D_g still dominates at -t in [0.5, 2.0] GeV^2!
    assert react_D[3] > 3.0 * eD_exp[3] and react_D[5] > 2.5 * eD_exp[5]

    dt = time.time() - t0
    print("\n" + "=" * 94)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {dt:.1f}s.")
    print("=" * 94)


if __name__ == "__main__":
    main()
