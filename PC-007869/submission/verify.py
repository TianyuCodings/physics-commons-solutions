#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-7869 (PC-007869, Revision 1):
"Symmetric-matter pressure at three to five times saturation from gold collision flows"

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
Runtime: ~5-10 seconds.

Verifies all pillars of SOLUTION.md and CHANGES.md:
  1. Direct cold (T=0) symmetric nuclear matter (SNM) reconstruction of E/A(n),
     eps(n), P(n), and c_s^2(n) across 7 transport-code families (9 BUU/QMD
     implementations: IBUU, SMASH-Bayes, SMASH+MD, JAM2 RQMDv, JAM RQMD.RMF+MD,
     PHQMD, UrQMD-Bayes, Danielewicz pBUU, FOPI-IQMD), including saturation
     self-checks and relativistic causality-violation densities n_acausal.
  2. Vlasov-Landau stress-tensor identity T_{ab}^{MD}[f] for momentum-dependent
     Lorentzian interactions (verified against thermodynamic P_MD(T=0) to <1e-7),
     Rankine-Hugoniot fixed-excitation-energy thermal excess Delta P_th^{MD},
     non-equilibrium two-stream transverse excess Delta P_perp^{MD}, optical-potential
     U_opt(p, n0) / U_opt(inf) structural degeneracy, and HRG Gruneisen softening
     (N-only vs IBUU 44 states vs SMASH-like 347 states).
  3. SMASH Eq.(21) linear-response GLS & 2D Wald tension tests (E895 v1 vs v2),
     STAR conditional anticorrelation bias slope dc^2_{[3,4]}/dc^2_{[2,3]}, and
     audit of IBUU MDI-230 (arXiv:2607.23195) vs E895 (nucl-ex/0005005).
  4. Fisher information matrix & marginalized information-gain attribution across
     (2,3)n0, (3,4)n0, and (4,5)n0.
  5a. Explicit UrQMD c_s^2(eps) -> P(n_B) thermodynamic reconstruction from embedded
      digitized vector data of arXiv:2211.11670 Fig. 5 (csqband.pdf), comparing four
      anchor conventions (CMF splice at 2n0 with P_2=23.44 and P_2=32.43, plus
      reproduction of prior submission Anchor C and n0=0.16 Anchor D) and documenting
      the fixed CMF input EOS for n_B <= 2n0.
  5b. Analytic Cauchy-Schwarz variance inequality + direct Monte Carlo demonstration
      on the SMASH-Bayes piecewise-c_s^2 EOS (arXiv:2208.11996) showing that
      integrating pointwise 68% c_s^2 band edges produces an extremal envelope
      strictly wider than a true marginal 68% P(n_B) credible interval (79-100%
      coverage), plus verification of SMASH-Bayes +/-1sigma (2208.11996 Fig. 11) vs
      +/-2sigma (2301.13253 Fig. 2.4 white paper).
  5c. Explicit interval taxonomy (distinguishing true Bayesian 68% CIs, Bayesian ~95%
      CIs, single-parameter bands, empirical transport envelopes, author-constructed
      discrete model brackets, and reconstructed c_s^2-edge extremal envelopes),
      overlap corridors with/without UrQMD-15pt and JAM2 [MS2,MH2], exploratory
      heterogeneity diagnostics, unweighted 7-curve dispersion, and analytical
      relativistic causality propagation (0 <= c_s^2 <= 1) from 4.0 n0 to 4.5, 5.0 n0.
"""
import math
import time
import numpy as np
from scipy import integrate, optimize, stats

t_start = time.perf_counter()

HBARC = 197.3269804  # MeV fm
MN_938 = 938.0       # SMASH / JAM / PHQMD nucleon mass [MeV]
MN_939 = 938.918     # Average nucleon mass (IBUU) [MeV]

# ==============================================================================
# HELPER FUNCTIONS: ALGEBRAICALLY CLOSED LORENTZIAN INTEGRALS & THERMODYNAMICS
# ==============================================================================
def J_lorentz_closed(x):
    """
    Closed-form dimensionless double Fermi-sphere Lorentzian integral:
      J(x) = [1 / (4 pi kF^3 / 3)^2] * int_{|p|<kF} d^3p int_{|p'|<kF} d^3p'
             [ 1 / (1 + (p - p')^2 / Lam^2) ],   x = kF / Lam.
    (Das et al. PRC 67, 034611 (2003); verified below to <1e-12 vs quadrature.)
    """
    if x < 0.15:
        s = 0.0
        for k in range(12):
            ck = ((-1)**k) * (3.0 / 32.0) * (4.0**(k + 3)) * (4.0 / (2*k + 3) - 3.0 / (k + 2) + 1.0 / (k + 3))
            s += ck * (x**(2 * k))
        return s
    return (3.0 / (32.0 * x**6)) * (
        24.0 * x**4
        - 4.0 * x**2
        - 32.0 * x**3 * np.arctan(2.0 * x)
        + (12.0 * x**2 + 1.0) * np.log(1.0 + 4.0 * x**2)
    )

def lorentz_single_S(p, kF, Lam):
    """Single Fermi-sphere average S(p; kF, Lam) = (3/(4pi kF^3)) int_{|p'|<kF} d^3p'/(1+(p-p')^2/Lam^2)."""
    if kF <= 0.0:
        return 1.0
    if p < 1e-12 * Lam:
        inner = 4.0 * np.pi * Lam**3 * (kF / Lam - np.arctan(kF / Lam))
    else:
        t1 = ((Lam**2 + kF**2 - p**2) / (2.0 * p * Lam)) * np.log(
            ((p + kF)**2 + Lam**2) / ((p - kF)**2 + Lam**2)
        )
        t2 = 2.0 * kF / Lam - 2.0 * (np.arctan((p + kF) / Lam) - np.arctan((p - kF) / Lam))
        inner = np.pi * Lam**3 * (t1 + t2)
    return inner / ((4.0 / 3.0) * np.pi * kF**3)

def J_lorentz_quad(x):
    val, _ = integrate.quad(
        lambda y: 3.0 * y**2 * lorentz_single_S(y * x, x, 1.0),
        0.0, 1.0, epsabs=1e-13, epsrel=1e-13
    )
    return val

def ekin_nonrel(n, m=MN_939):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    return 0.6 * kF**2 / (2.0 * m)

def ekin_rel(n, m=MN_938):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    EF = np.sqrt(kF**2 + m**2)
    eps = 4.0 / (16.0 * np.pi**2 * HBARC**3) * (
        kF * EF * (2.0 * kF**2 + m**2) - m**4 * np.arcsinh(kF / m)
    )
    return eps / n - m

def Pkin_rel(n, m=MN_938):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    EF = np.sqrt(kF**2 + m**2)
    return 4.0 / (48.0 * np.pi**2 * HBARC**3) * (
        kF * EF * (2.0 * kF**2 - 3.0 * m**2) + 3.0 * m**4 * np.arcsinh(kF / m)
    )

def thermo_from_EA(EA_fn, u_grid, n0, m=MN_939):
    """T=0 SNM thermodynamics from energy per nucleon E/A(n) = eps/n - m."""
    dn = 1e-4 * n0
    def P_of_n(n):
        return n**2 * (EA_fn(n + dn) - EA_fn(n - dn)) / (2.0 * dn)
    def eps_of_n(n):
        return n * (m + EA_fn(n))
    def cs2_of_n(n):
        dP = (P_of_n(n + dn) - P_of_n(n - dn)) / (2.0 * dn)
        deps = (eps_of_n(n + dn) - eps_of_n(n - dn)) / (2.0 * dn)
        return dP / deps
    EA0 = EA_fn(n0)
    P0 = P_of_n(n0)
    K0 = 9.0 * (P_of_n(n0 + dn) - P_of_n(n0 - dn)) / (2.0 * dn)  # 9 (dP/dn)|_{n0} = 9 n0 d^2(eps)/dn^2
    K0_EA = 9.0 * n0**2 * (EA_fn(n0 + dn) - 2.0 * EA_fn(n0) + EA_fn(n0 - dn)) / (dn**2)
    out = {}
    for u in u_grid:
        n = u * n0
        out[u] = dict(EA=EA_fn(n), eps=eps_of_n(n), P=P_of_n(n), cs2=cs2_of_n(n))
    us_coarse = np.linspace(1.5, 5.5, 17)
    cs2_coarse = np.array([cs2_of_n(u * n0) for u in us_coarse])
    idx_ac = np.where(cs2_coarse > 1.0)[0]
    u_ac = None
    if len(idx_ac) > 0:
        i0 = idx_ac[0]
        u_ac = optimize.brentq(lambda u: cs2_of_n(u * n0) - 1.0, us_coarse[max(0, i0 - 1)], us_coarse[i0])
    return dict(EA0=EA0, P0=P0, K0=K0, K0_EA=K0_EA, grid=out, u_acausal=u_ac, P_fn=P_of_n, eps_fn=eps_of_n, cs2_fn=cs2_of_n)

max_J_err = max(abs(J_lorentz_closed(x) - J_lorentz_quad(x)) for x in [0.1, 0.4, 1.0, 2.0, 3.5])
assert max_J_err < 1e-12, f"J_lorentz closed form mismatch: {max_J_err}"
print(f"[CHECK 0] Closed-form Lorentzian double integral J(x) verified to {max_J_err:.2e}")

# ==============================================================================
# PILLAR 1: DIRECT COLD SNM RECONSTRUCTION & CAUSALITY AUDIT
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 1: COLD SNM P(n), eps(n), c_s^2(n) & CAUSALITY AUDIT ACROSS TRANSPORT CODES")
print("=" * 96)

u_grid = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]

# 1a. IBUU MDI-230 (arXiv:2607.23195 & arXiv:2604.27678)
n0_ibuu = 0.16
pF0_ibuu = (1.5 * np.pi**2 * n0_ibuu)**(1.0 / 3.0) * HBARC
Lam_ibuu = 2.424 * pF0_ibuu
C_ibuu = -60.486 - 99.702  # -160.188 MeV

def EA_ibuu_mdi230(n):
    u = n / n0_ibuu
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    return (ekin_nonrel(n, MN_939)
            + (-66.963 / 2.0) * u
            + (141.963 / (1.2652 + 1.0)) * (u**1.2652)
            + 0.5 * C_ibuu * u * J_lorentz_closed(kF / Lam_ibuu))

def make_mid(alpha, beta, xi, n0=0.16, m=MN_939):
    return lambda n: ekin_nonrel(n, m) + 0.5 * alpha * (n / n0) + (beta / (xi + 1.0)) * ((n / n0)**xi)

# 1b. SMASH+MD (arXiv:2405.09889 Table 1: SM, MM, HM)
def make_smash_md(A, B, tau, C, Lam_invfm, n0=0.168, m=MN_938):
    Lam = Lam_invfm * HBARC
    def EA(n):
        u = n / n0
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        return ekin_rel(n, m) + 0.5 * A * u + (B / (tau + 1.0)) * (u**tau) + C * u * J_lorentz_closed(kF / Lam)
    return EA

# 1c. JAM2 RQMDv Vector (arXiv:2109.07594 Sec. II.C & Table 1: MS2, MH2, MS1, MH1)
# Includes both temporal U_m^0 and self-consistent spatial U_m_vec(p) (p* = p - U_m_vec)
# per arXiv:2109.07594 Eqs. (21)-(22) [tex lines 733-748], reproducing MS2/MH2 in eosVecU.pdf to <=0.2 MeV/A.
def make_jam2_vec(alpha, beta, gamma, C1, C2, mu1, mu2, n0=0.168, m=MN_938):
    gx, gw = np.polynomial.legendre.leggauss(32)
    xi = 0.5 * (gx + 1.0); wi = 0.5 * gw

    def solve_vec(n):
        u = n / n0
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        p = xi * kF
        wpp = (2.0 / (np.pi**2 * HBARC**3)) * (p**2) * (kF * wi)
        P = p[:, None]; Pp = p[None, :]
        K0 = np.zeros((len(p), len(p))); K1 = np.zeros((len(p), len(p)))
        for Ck, muk in [(C1, mu1), (C2, mu2)]:
            if Ck == 0.0:
                continue
            Lam = muk * HBARC
            I0 = (Lam**2 / (4.0 * P * Pp)) * np.log((Lam**2 + (P + Pp)**2) / (Lam**2 + (P - Pp)**2))
            I1 = -Lam**2 / (2.0 * P * Pp) + ((Lam**2 + P**2 + Pp**2) / (2.0 * P * Pp)) * I0
            K0 += (Ck / n0) * I0
            K1 += (Ck / n0) * I1
        Um0 = K0 @ wpp
        pstar = p.copy()
        for _ in range(50):
            estar = np.sqrt(m**2 + pstar**2)
            pstar_new = p - K1 @ (wpp * (pstar / estar))
            if np.max(np.abs(pstar_new - pstar)) < 1e-11:
                pstar = pstar_new
                break
            pstar = pstar_new
        estar = np.sqrt(m**2 + pstar**2)
        Umr = K1 @ (wpp * (pstar / estar))
        e_sk = 0.5 * alpha * u * n + (beta / (gamma + 1.0)) * (u**gamma) * n
        e_tot = np.sum(wpp * (estar + 0.5 * Um0 + 0.5 * (pstar / estar) * Umr)) + e_sk
        return e_tot / n - m, p, wpp, pstar, estar

    return lambda n: solve_vec(n)[0]

# 1d. JAM RQMD.RMF+MD (arXiv:2004.05550 Sec. II.A & Table 1: MD2 bestfit, MD4, NS1, NS2)
# Includes self-consistent spatial vector MD component V_vec^MD(p) (p* = p - V_vec^MD)
# per arXiv:2004.05550 Eqs. (1)-(9) [tex lines 345-405], reproducing eosp2.pdf to <=0.05 MeV/A.
def make_jam_rmf(gs, gv, g2, g3, bgs, bgv, Lams, Lamv, n0=0.168, m=MN_938, ms=550.0, mv=783.0):
    Lams_MeV = Lams * 1000.0 if Lams is not None else None
    Lamv_MeV = Lamv * 1000.0 if Lamv is not None else None
    g2_MeV = g2 * HBARC
    Cv_loc = (gv / mv)**2
    Cs_md = (bgs / ms)**2 if bgs is not None else 0.0
    Cv_md = (bgv / mv)**2 if bgv is not None else 0.0
    gx, gw = np.polynomial.legendre.leggauss(32)
    xi = 0.5 * (gx + 1.0); wi = 0.5 * gw

    def solve_n(n):
        kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
        p = xi * kF
        dp_w = (2.0 / np.pi**2) * (p**2) * (kF * wi)
        rho_v = np.sum(dp_w)
        P = p[:, None]; Pp = p[None, :]
        def I01(Lam):
            I0 = (Lam**2 / (4.0 * P * Pp)) * np.log((Lam**2 + (P + Pp)**2) / (Lam**2 + (P - Pp)**2))
            I1 = -Lam**2 / (2.0 * P * Pp) + ((Lam**2 + P**2 + Pp**2) / (2.0 * P * Pp)) * I0
            return I0, I1
        Ks0, _ = I01(Lams_MeV) if Cs_md > 0 else (None, None)
        Kv0, Kv1 = I01(Lamv_MeV) if Cv_md > 0 else (None, None)
        mstar = np.full_like(p, 0.7 * m)
        pstar = p.copy()
        sigma = 0.0
        for _ in range(100):
            Estar = np.sqrt(mstar**2 + pstar**2)
            fac = mstar / Estar
            rho_s = np.sum(dp_w * fac)
            for _s in range(15):
                f_sig = ms**2 * sigma + g2_MeV * sigma**2 + g3 * sigma**3 - gs * rho_s
                df_sig = ms**2 + 2.0 * g2_MeV * sigma + 3.0 * g3 * sigma**2
                sigma -= f_sig / df_sig
            Vs_md = Cs_md * (Ks0 @ (dp_w * fac)) if Cs_md > 0 else np.zeros_like(p)
            mstar_new = m - gs * sigma - Vs_md
            pstar_new = (p - Cv_md * (Kv1 @ (dp_w * (pstar / Estar)))) if Cv_md > 0 else p.copy()
            if max(np.max(np.abs(mstar_new - mstar)), np.max(np.abs(pstar_new - pstar))) < 1e-10:
                mstar, pstar = mstar_new, pstar_new
                break
            mstar = 0.5 * mstar + 0.5 * mstar_new
            pstar = 0.5 * pstar + 0.5 * pstar_new
        Estar = np.sqrt(mstar**2 + pstar**2)
        fac = mstar / Estar
        Vs_md = Cs_md * (Ks0 @ (dp_w * fac)) if Cs_md > 0 else np.zeros_like(p)
        V0_md = Cv_md * (Kv0 @ dp_w) if Cv_md > 0 else np.zeros_like(p)
        Vr_md = Cv_md * (Kv1 @ (dp_w * (pstar / Estar))) if Cv_md > 0 else np.zeros_like(p)
        V0_loc = Cv_loc * rho_v
        U_sig = 0.5 * ms**2 * sigma**2 + (g2_MeV / 3.0) * sigma**3 + (g3 / 4.0) * sigma**4
        e_MeV4 = np.sum(dp_w * (Estar + 0.5 * V0_loc + 0.5 * V0_md + 0.5 * fac * Vs_md + 0.5 * (pstar / Estar) * Vr_md)) + U_sig
        return e_MeV4 / rho_v - m, mstar[-1] / m

    return (lambda n: solve_n(n)[0]), solve_n

# 1e. SMASH-Bayes non-MD piecewise-c_s^2 EOS (arXiv:2208.11996 Eqs. 16-20, App. C)
def build_smash_bayes_curve(K0_target=285.0, c2_23=0.49, c2_34=-0.03, c2_45=0.30, us=None):
    if us is None:
        us = u_grid
    n0 = 0.166; m = MN_938; E_bin = -15.65
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0) * HBARC
    EF0 = np.sqrt(kF0**2 + m**2)
    Pkin0 = Pkin_rel(n0, m)
    Ekin0 = ekin_rel(n0, m)
    R1 = -Pkin0 / n0 - (E_bin - Ekin0)
    R2 = (K0_target / 9.0 - kF0**2 / (3.0 * EF0)) + 2.0 * Pkin0 / n0
    gamma = R2 / R1
    B = R1 * (gamma + 1.0) / (gamma - 1.0)
    A = 2.0 * (-Pkin0 / n0 - B * gamma / (gamma + 1.0))

    # Closed-form thermodynamics for Skyrme <= 2n0 and piecewise constant c_s^2 > 2n0:
    # For constant c_s^2 = c2 on [u_a, u_b]:
    #   dmu/mu = c2 dn/n => mu(u) = mu_a (u/u_a)^c2
    #   dP = n dmu => P(u) - P(u_a) = [c2/(1+c2)] * n0 * u_a * mu_a * [(u/u_a)^(1+c2) - 1]
    #   eps(u) = n * mu(u) - P(u)  (Euler identity at T=0)
    def mu_kin(u):
        kF = (1.5 * np.pi**2 * (u * n0))**(1.0 / 3.0) * HBARC
        return np.sqrt(kF**2 + m**2)

    def skyrme_state(u):
        n = u * n0
        U = A * u + B * (u**gamma)
        Vint = n0 * (0.5 * A * u**2 + (B / (gamma + 1.0)) * (u**(gamma + 1.0)))
        eps = n * (m + ekin_rel(n, m)) + Vint
        P = Pkin_rel(n, m) + n * U - Vint
        mu = mu_kin(u) + U
        return P, eps, mu

    def step_const_cs2(u_a, P_a, mu_a, u_b, c2):
        r = u_b / u_a
        mu_b = mu_a * (r**c2)
        if abs(1.0 + c2) < 1e-8:
            dP = c2 * n0 * u_a * mu_a * np.log(r)
        else:
            dP = (c2 / (1.0 + c2)) * n0 * u_a * mu_a * (r**(1.0 + c2) - 1.0)
        P_b = P_a + dP
        eps_b = (u_b * n0) * mu_b - P_b
        return P_b, eps_b, mu_b

    P2, eps2, mu2 = skyrme_state(2.0)
    P3, eps3, mu3 = step_const_cs2(2.0, P2, mu2, 3.0, c2_23)
    P4, eps4, mu4 = step_const_cs2(3.0, P3, mu3, 4.0, c2_34)

    out = {}
    for u in us:
        n = u * n0
        if u <= 2.0:
            P, eps, _ = skyrme_state(u)
            kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
            dPkin = kF**2 / (3.0 * np.sqrt(kF**2 + m**2))
            dU = (A + B * gamma * u**(gamma - 1.0)) / n0
            cs2 = (dPkin + n * dU) / (np.sqrt(kF**2 + m**2) + A * u + B * u**gamma)
        elif u <= 3.0:
            P, eps, _ = step_const_cs2(2.0, P2, mu2, u, c2_23); cs2 = c2_23
        elif u <= 4.0:
            P, eps, _ = step_const_cs2(3.0, P3, mu3, u, c2_34); cs2 = c2_34
        else:
            P, eps, _ = step_const_cs2(4.0, P4, mu4, u, c2_45); cs2 = c2_45
        out[u] = dict(EA=eps / n - m, eps=eps, P=P, cs2=cs2)
    return out, (A, B, gamma)

analytic_list = [
    ("IBUU MDI-230 (2607.23195)",        0.160, MN_939, EA_ibuu_mdi230, -16.0, 230.0),
    ("IBUU MID-soft K210 (2607.23195)",  0.160, MN_939, make_mid(-303.32, 250.06, 1.21, 0.16, MN_939), -16.4, 214.3),
    ("IBUU MID-stiff K380 (2607.23195)", 0.160, MN_939, make_mid(-123.03, 69.77, 2.01, 0.16, MN_939), -16.2, 375.9),
    ("SMASH+MD SM K215 (2405.09889)",    0.168, MN_938, make_smash_md(-108.6, 136.8, 1.26, -63.6, 2.13), -15.9, 220.5),
    ("SMASH+MD MM K290 (2405.09889)",    0.168, MN_938, make_smash_md(-29.3, 57.2, 1.76, -63.6, 2.13), -16.1, 288.9),
    ("SMASH+MD HM K380 (2405.09889)",    0.168, MN_938, make_smash_md(-11.13, 38.28, 2.40, -63.12, 2.12), -16.0, 380.1),
    ("JAM2 RQMDv MS2 K210 (2109.07594)", 0.168, MN_938, make_jam2_vec(-515.7, 590.6, 1.071, -399.0, 367.3, 2.02, 1.0), -15.35, 210.6),
    ("JAM2 RQMDv MH2 K380 (2109.07594)", 0.168, MN_938, make_jam2_vec(-13.12, 88.85, 1.674, -399.0, 367.3, 2.02, 1.0), -16.0, 379.7),
    ("JAM2 RQMDv MS1 K210 (2109.07594)", 0.168, MN_938, make_jam2_vec(-233.1, 313.7, 1.109, -169.8, 0.0, 3.23, 1.0), -16.06, 208.5),
    ("JAM2 RQMDv MH1 K380 (2109.07594)", 0.168, MN_938, make_jam2_vec(38.95, 41.71, 2.273, -169.8, 0.0, 3.23, 1.0), -16.03, 379.2),
    ("PHQMD S K200 (2507.14255)",        0.168, MN_938, make_mid(-383.5, 329.5, 1.15, 0.168, MN_938), -15.63, 187.4),
    ("PHQMD H K380 (2507.14255)",        0.168, MN_938, make_mid(-125.3, 71.0, 2.00, 0.168, MN_938), -16.12, 378.9),
]
ea_md2, sol_md2 = make_jam_rmf(9.233, 3.888, 4.012, 5.520, 2.502, 10.43, 0.4897, 2.489)
ea_md4, sol_md4 = make_jam_rmf(4.059, 5.632, -160.3, 2684.0, 5.544, 3.926, 0.704, 4.252)
ea_ns1, sol_ns1 = make_jam_rmf(6.448, 6.859, -38.0, 339.6, None, None, None, None)
ea_ns2, sol_ns2 = make_jam_rmf(7.902, 6.859, 44.31, 21.99, None, None, None, None)
analytic_list += [
    ("JAM RMF MD2 bestfit (2004.05550)", 0.168, MN_938, ea_md2, -16.0, 381.0),
    ("JAM RMF MD4 soft (2004.05550)",    0.168, MN_938, ea_md4, -16.0, 210.1),
    ("JAM RMF NS1 K380 (2004.05550)",    0.168, MN_938, ea_ns1, -16.0, 380.0),
    ("JAM RMF NS2 K210 (2004.05550)",    0.168, MN_938, ea_ns2, -16.0, 210.0),
]

res_models = {}
for name, n0, m, fn, ea_exp, k0_exp in analytic_list:
    r = thermo_from_EA(fn, u_grid, n0, m)
    res_models[name] = r
    assert abs(r["P0"]) < 0.35, f"Saturation pressure failed for {name}: {r['P0']}"
    assert abs(r["EA0"] - ea_exp) < 0.15, f"EA0 mismatch for {name}: {r['EA0']} vs {ea_exp}"
    assert abs(r["K0"] - k0_exp) < 1.0, f"K0 mismatch for {name}: {r['K0']} vs {k0_exp}"
    ac_str = f"acausal>{r['u_acausal']:.2f}n0" if r["u_acausal"] is not None else "causal<=5.5n0"
    print(f"  {name:36s} | EA0={r['EA0']:+6.2f} P0={r['P0']:+5.2f} K0={r['K0']:5.1f} | "
          f"P(2,3,4,5)={r['grid'][2.0]['P']:5.1f},{r['grid'][3.0]['P']:5.1f},{r['grid'][4.0]['P']:5.1f},{r['grid'][5.0]['P']:6.1f} | {ac_str}")

_, ms_md2 = sol_md2(0.168)
_, ms_md4 = sol_md4(0.168)
assert abs(ms_md2 - 0.65) < 0.01 and abs(ms_md4 - 0.83) < 0.01

sb_map, (A_sb, B_sb, g_sb) = build_smash_bayes_curve()
assert abs(sb_map[2.0]["P"] - 18.7) < 0.2 and abs(sb_map[3.0]["P"] - 108.7) < 0.2
assert abs(sb_map[4.0]["P"] - 102.7) < 0.2 and abs(sb_map[5.0]["P"] - 164.7) < 0.2
print(f"  {'SMASH-Bayes MAP (2208.11996)':36s} | A={A_sb:.1f} B={B_sb:.1f} g={g_sb:.3f} | "
      f"P(2,3,4,5)={sb_map[2.0]['P']:5.1f},{sb_map[3.0]['P']:5.1f},{sb_map[4.0]['P']:5.1f},{sb_map[5.0]['P']:6.1f} | spinodal (3,4)n0")

# 1f. Causality check of SMASH+MD HADES-Bayes (arXiv:2409.16927 anc/EOS_comparison.txt)
# Exact linear interpolation of the 100-row anc/EOS_comparison.txt table onto u=1.006..4.500
# (reproducing the full 100-row grid crossing u_ac=3.78 n0 and cs2(4n0)=1.075 to 0.002;
# cols: rho/rho0, P_mean, P_1s_lo, P_1s_hi [MeV/fm^3]):
smash_md_hades_table = np.array([
    [1.006,   0.04,   0.04,   0.04],
    [1.253,   2.61,   2.57,   2.65],
    [1.500,   7.47,   7.34,   7.60],
    [1.747,  15.27,  14.98,  15.58],
    [2.000,  27.02,  26.44,  27.63],
    [2.241,  42.40,  41.41,  43.44],
    [2.500,  64.27,  62.64,  65.97],
    [2.735,  89.52,  87.10,  92.05],
    [3.000, 125.03, 121.44, 128.81],
    [3.265, 168.79, 163.68, 174.19],
    [3.500, 215.31, 208.49, 222.52],
    [3.759, 275.69, 266.57, 285.35],
    [4.000, 341.27, 329.56, 353.71],
    [4.253, 420.60, 405.64, 436.51],
    [4.500, 509.22, 490.51, 529.14],
])

def first_law_eps_cs2(u_arr, P_arr, n0=0.168, m=MN_938, E_sat=-16.0):
    n = u_arr * n0
    integ = P_arr / (n**2)
    I = np.zeros_like(u_arr)
    for i in range(1, len(u_arr)):
        I[i] = I[i - 1] + 0.5 * (integ[i - 1] + integ[i]) * (n[i] - n[i - 1])
    eps = n * (m + E_sat + I)
    cs2 = np.gradient(P_arr, eps)
    return eps, cs2

eps_2409, cs2_2409 = first_law_eps_cs2(smash_md_hades_table[:, 0], smash_md_hades_table[:, 1], n0=0.168)
idx_ac_2409 = np.where(cs2_2409 > 1.0)[0][0]
u_ac_2409 = np.interp(1.0, cs2_2409[idx_ac_2409-1:idx_ac_2409+1], smash_md_hades_table[:, 0][idx_ac_2409-1:idx_ac_2409+1])
assert 3.70 <= u_ac_2409 <= 3.85, f"Unexpected 2409.16927 causality crossing: {u_ac_2409}"
print(f"  {'SMASH+MD HADES-Bayes (2409.16927)':36s} | K0=348.2 | P(2,3,4,4.5)=27.0,125.0,341.3,509.2 | acausal>{u_ac_2409:.2f}n0 (cs2@4n0={np.interp(4.0, smash_md_hades_table[:,0], cs2_2409):.3f})")

assert abs(res_models["SMASH+MD HM K380 (2405.09889)"]["u_acausal"] - 3.25) < 0.05
assert abs(res_models["JAM2 RQMDv MH1 K380 (2109.07594)"]["u_acausal"] - 3.45) < 0.05
assert abs(res_models["IBUU MID-stiff K380 (2607.23195)"]["u_acausal"] - 3.68) < 0.05
assert abs(res_models["PHQMD H K380 (2507.14255)"]["u_acausal"] - 3.70) < 0.05
assert res_models["IBUU MDI-230 (2607.23195)"]["u_acausal"] is None
assert res_models["JAM RMF MD2 bestfit (2004.05550)"]["u_acausal"] is None
assert res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["u_acausal"] is None

# ==============================================================================
# PILLAR 2: VLASOV-LANDAU MD STRESS THEOREM, OPTICAL POTENTIAL DEGENERACY & HRG
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 2: VLASOV-LANDAU MD STRESS TENSOR, U_opt(inf) DEGENERACY & HRG GRUNEISEN SOFTENING")
print("=" * 96)

def K_iso_ang(p, pp, Lam):
    s_min = (p - pp)**2 / Lam**2
    s_max = (p + pp)**2 / Lam**2
    if s_max - s_min < 1e-12:
        s = 0.5 * (s_min + s_max)
        return (1.0 / 3.0) / (1.0 + s) + (2.0 / 3.0) / (1.0 + s)**2
    ant = lambda s: (1.0 / 3.0) * np.log(1.0 + s) - (2.0 / 3.0) / (1.0 + s)
    return (ant(s_max) - ant(s_min)) / (s_max - s_min)

def K_E_ang(p, pp, Lam):
    s_min = (p - pp)**2 / Lam**2
    s_max = (p + pp)**2 / Lam**2
    if s_max - s_min < 1e-12:
        return 1.0 / (1.0 + 0.5 * (s_min + s_max))
    return (np.log(1.0 + s_max) - np.log(1.0 + s_min)) / (s_max - s_min)

def P_MD_T0_thermo(n, n0, C_eff, Lam):
    dn = 1e-5 * n0
    def emd(nn):
        kF = (1.5 * np.pi**2 * nn)**(1.0 / 3.0) * HBARC
        return 0.5 * C_eff * (nn / n0) * J_lorentz_closed(kF / Lam)
    return n**2 * (emd(n + dn) - emd(n - dn)) / (2.0 * dn)

gx40, gw40 = np.polynomial.legendre.leggauss(40)
xi40 = 0.5 * (gx40 + 1.0); wi40 = 0.5 * gw40
max_vlasov_err = 0.0
for u in [1.0, 2.0, 3.0, 4.0]:
    n = u * n0_ibuu
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    p = xi40 * kF
    w_n = (2.0 / (np.pi**2 * HBARC**3)) * (p**2) * (kF * wi40)
    Kmat = np.array([[K_iso_ang(pi, pj, Lam_ibuu) for pj in p] for pi in p])
    P_vl = (C_ibuu / (2.0 * n0_ibuu)) * (w_n @ Kmat @ w_n)
    P_th = P_MD_T0_thermo(n, n0_ibuu, C_ibuu, Lam_ibuu)
    max_vlasov_err = max(max_vlasov_err, abs(P_vl - P_th))
assert max_vlasov_err < 1e-7, f"Vlasov-Landau identity error: {max_vlasov_err}"
print(f"[CHECK 2a] Vlasov-Landau MD stress-tensor identity verified at T=0 (1-4 n0) to {max_vlasov_err:.2e} MeV/fm^3")

def solve_fixed_eth_md(n, eth, n0, C_list, Lam_list, m=MN_939, rel_kin=False):
    kF = (1.5 * np.pi**2 * n)**(1.0 / 3.0) * HBARC
    if rel_kin:
        ekin0 = ekin_rel(n, m); Pkin0 = Pkin_rel(n, m)
    else:
        ekin0 = 0.6 * kF**2 / (2.0 * m); Pkin0 = (2.0 / 5.0) * (kF**2 / (2.0 * m)) * n
    emd0 = sum(0.5 * C * (n / n0) * J_lorentz_closed(kF / Lam) for C, Lam in zip(C_list, Lam_list))
    Pmd0 = sum(P_MD_T0_thermo(n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    p_max = max(kF * 3.5, 4500.0)
    gx, gw = np.polynomial.legendre.leggauss(64)
    p = 0.5 * (gx + 1.0) * p_max; dp = 0.5 * gw * p_max
    g_w = (2.0 / (np.pi**2 * HBARC**3)) * (p**2) * dp
    ekin_p = (np.sqrt(p**2 + m**2) - m) if rel_kin else (p**2 / (2.0 * m))
    v_p = (p / np.sqrt(p**2 + m**2)) if rel_kin else (p / m)
    KE_list = [np.array([[K_E_ang(pi, pj, Lam) for pj in p] for pi in p]) for Lam in Lam_list]
    KP_list = [np.array([[K_iso_ang(pi, pj, Lam) for pj in p] for pi in p]) for Lam in Lam_list]

    def state_T(T, use_md):
        def solve_mu(U_p):
            et = ekin_p + U_p
            return optimize.brentq(
                lambda mu: np.sum(g_w / (np.exp(np.clip((et - mu) / T, -500.0, 500.0)) + 1.0)) - n,
                np.min(et) - 35.0 * T, np.max(et) + 25.0 * T, xtol=1e-10
            )
        if not use_md:
            mu = solve_mu(np.zeros_like(p))
            w = g_w / (np.exp(np.clip((ekin_p - mu) / T, -500.0, 500.0)) + 1.0)
            return np.sum(w * ekin_p) / n - ekin0, (1.0 / 3.0) * np.sum(w * p * v_p) - Pkin0
        U_p = np.zeros_like(p)
        for _ in range(60):
            mu = solve_mu(U_p)
            w = g_w / (np.exp(np.clip((ekin_p + U_p - mu) / T, -500.0, 500.0)) + 1.0)
            U_new = sum((C / n0) * (KE @ w) for C, KE in zip(C_list, KE_list))
            if np.max(np.abs(U_new - U_p)) < 1e-8:
                U_p = U_new; break
            U_p = 0.5 * U_p + 0.5 * U_new
        w = g_w / (np.exp(np.clip((ekin_p + U_p - mu) / T, -500.0, 500.0)) + 1.0)
        ek = np.sum(w * ekin_p) / n
        emd = sum((C / (2.0 * n0)) * (w @ KE @ w) for C, KE in zip(C_list, KE_list)) / n
        Pk = (1.0 / 3.0) * np.sum(w * p * v_p)
        Pmd = sum((C / (2.0 * n0)) * (w @ KP @ w) for C, KP in zip(C_list, KP_list))
        return (ek + emd) - (ekin0 + emd0), (Pk + Pmd) - (Pkin0 + Pmd0)

    T_st = optimize.brentq(lambda T: state_T(T, False)[0] - eth, 5.0, 320.0, xtol=1e-5)
    _, Pth_st = state_T(T_st, False)
    T_md = optimize.brentq(lambda T: state_T(T, True)[0] - eth, 5.0, 320.0, xtol=1e-5)
    _, Pth_md = state_T(T_md, True)
    return Pth_md - Pth_st, Pth_st / (n * eth), Pth_md / (n * eth)

for lbl, n0, Cs, Lams, m, rk, u, eth in [
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 3.0, 200.0),
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 3.0, 350.0),
    ("IBUU MDI-230", 0.160, [C_ibuu], [Lam_ibuu], MN_939, False, 4.0, 350.0),
    ("SMASH+MD SM",  0.168, [-127.2], [2.13 * HBARC], MN_938, True, 3.0, 200.0),
    ("JAM2 RQMDv",   0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938, True, 3.0, 200.0),
    ("JAM2 RQMDv",   0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938, True, 3.0, 350.0),
]:
    dP, g_st, g_md = solve_fixed_eth_md(u * n0, eth, n0, Cs, Lams, m, rk)
    assert dP > 0.0 and g_md > g_st
    print(f"  [Fixed e_th={eth:3.0f} MeV/A, {u:.0f}n0] {lbl:14s}: dP_ex={dP:+5.1f} MeV/fm^3 (Gamma_th: {g_st:.3f} -> {g_md:.3f})")

def two_stream_dP_perp(n, sqrt_sNN, n0, C_list, Lam_list, m=MN_939):
    p_cm = np.sqrt(max((0.5 * sqrt_sNN * 1000.0)**2 - m**2, 0.0))
    kF_s = (1.5 * np.pi**2 * (0.5 * n))**(1.0 / 3.0) * HBARC
    P_intra = 2.0 * sum(P_MD_T0_thermo(0.5 * n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    rng = np.random.default_rng(2026)
    u1 = rng.uniform(-1.0, 1.0, (50000, 3)); u1 = u1[np.sum(u1**2, axis=1) <= 1.0][:25000] * kF_s
    u2 = rng.uniform(-1.0, 1.0, (50000, 3)); u2 = u2[np.sum(u2**2, axis=1) <= 1.0][:25000] * kF_s
    dqx = u1[:, 0] - u2[:, 0]; dqy = u1[:, 1] - u2[:, 1]; dqz = u1[:, 2] - u2[:, 2] + 2.0 * p_cm
    q2 = dqx**2 + dqy**2 + dqz**2
    P_inter = 0.0
    for C, Lam in zip(C_list, Lam_list):
        s = q2 / Lam**2; sx = dqx**2 / Lam**2
        P_inter += (C / (2.0 * n0)) * (0.5 * n**2) * np.mean(1.0 / (1.0 + s) - 2.0 * sx / (1.0 + s)**2)
    P_cold = sum(P_MD_T0_thermo(n, n0, C, Lam) for C, Lam in zip(C_list, Lam_list))
    return (P_intra + P_inter) - P_cold

dP_ts_ibuu_3 = two_stream_dP_perp(3.0 * 0.160, 3.8, 0.160, [C_ibuu], [Lam_ibuu], MN_939)
dP_ts_smash_3 = two_stream_dP_perp(3.0 * 0.168, 3.8, 0.168, [-127.2], [2.13 * HBARC], MN_938)
dP_ts_jam2_3 = two_stream_dP_perp(3.0 * 0.168, 3.8, 0.168, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC], MN_938)
assert 25.0 < dP_ts_ibuu_3 < 29.0 and 12.0 < dP_ts_smash_3 < 16.0 and 27.0 < dP_ts_jam2_3 < 31.0
print(f"  [Two-stream sNN=3.8 GeV, 3n0] dP_perp^MD: IBUU={dP_ts_ibuu_3:+.1f}, JAM2={dP_ts_jam2_3:+.1f}, SMASH+MD={dP_ts_smash_3:+.1f} MeV/fm^3 (ratios: IBUU/SMASH={dP_ts_ibuu_3/dP_ts_smash_3:.2f}x, JAM2/SMASH={dP_ts_jam2_3/dP_ts_smash_3:.2f}x)")

def uopt(p, n0, Uloc, Cs, Lams):
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0) * HBARC
    return Uloc + sum(C * lorentz_single_S(p, kF0, Lam) for C, Lam in zip(Cs, Lams))

def uopt_vec_sc(p_ext, n0, Uloc, Cs, Lams, m=MN_938):
    """Exact Lorentz-vector optical potential U_opt(p) = sqrt(m^2+(p-U_m^r)^2) + Uloc + U_m^0 - sqrt(m^2+p^2)."""
    kF0 = (1.5 * np.pi**2 * n0)**(1.0 / 3.0) * HBARC
    gx, gw = np.polynomial.legendre.leggauss(32)
    p_in = 0.5 * (gx + 1.0) * kF0
    wpp = (2.0 / (np.pi**2 * HBARC**3)) * (p_in**2) * (0.5 * gw * kF0)
    P = p_in[:, None]; Pp = p_in[None, :]
    K1 = np.zeros((len(p_in), len(p_in)))
    for Ck, Lam in zip(Cs, Lams):
        I0 = (Lam**2 / (4.0 * P * Pp)) * np.log((Lam**2 + (P + Pp)**2) / (Lam**2 + (P - Pp)**2))
        I1 = -Lam**2 / (2.0 * P * Pp) + ((Lam**2 + P**2 + Pp**2) / (2.0 * P * Pp)) * I0
        K1 += (Ck / n0) * I1
    pstar = p_in.copy()
    for _ in range(50):
        estar = np.sqrt(m**2 + pstar**2)
        pstar = p_in - K1 @ (wpp * (pstar / estar))
    estar = np.sqrt(m**2 + pstar**2)
    Um0 = 0.0; Umr = 0.0
    for Ck, Lam in zip(Cs, Lams):
        I0 = (Lam**2 / (4.0 * p_ext * p_in)) * np.log((Lam**2 + (p_ext + p_in)**2) / (Lam**2 + (p_ext - p_in)**2))
        I1 = -Lam**2 / (2.0 * p_ext * p_in) + ((Lam**2 + p_ext**2 + p_in**2) / (2.0 * p_ext * p_in)) * I0
        Um0 += (Ck / n0) * np.sum(I0 * wpp)
        Umr += (Ck / n0) * np.sum(I1 * wpp * (pstar / estar))
    return float(np.sqrt(m**2 + (p_ext - Umr)**2) + Uloc + Um0 - np.sqrt(m**2 + p_ext**2))

u_ibuu_1 = uopt(1000.0, 0.160, 75.0, [C_ibuu], [Lam_ibuu])
u_smash_1 = uopt(1000.0, 0.168, 28.2, [-127.2], [2.13 * HBARC])
u_jam2_065 = uopt_vec_sc(650.0, 0.168, 75.73, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC])
u_jam2_17 = uopt_vec_sc(1700.0, 0.168, 75.73, [-399.0, 367.3], [2.02 * HBARC, 1.0 * HBARC])
assert abs(u_jam2_065) < 0.1 and abs(u_jam2_17 - 60.0) < 0.1, f"JAM2 MH2 U_opt mismatch: {u_jam2_065}, {u_jam2_17}"
print(f"  [Optical potential] U(1 GeV): IBUU={u_ibuu_1:+.1f}, SMASH+MD={u_smash_1:+.1f} MeV | JAM2 MH2 U(0.65, 1.7 GeV)=({u_jam2_065:+.2f}, {u_jam2_17:+.2f}) MeV (paper: 0, 60 MeV)")

def hrg_thermo(T, mu_B, species_list):
    nB = 0.0; nN = 0.0; eps = 0.0; P = 0.0
    gx, gw = np.polynomial.legendre.leggauss(48)
    for name, m, g, B, stat in species_list:
        mu = B * mu_B
        E_max = max(m + 35.0 * T, mu + 35.0 * T)
        p_max = np.sqrt(max(E_max**2 - m**2, 1.0))
        p = 0.5 * (gx + 1.0) * p_max; dp = 0.5 * gw * p_max
        E = np.sqrt(p**2 + m**2)
        arg = np.clip((E - mu) / T, -500.0, 500.0)
        f = (1.0 / np.expm1(np.maximum(arg, 1e-12))) if stat == -1 else (1.0 / (np.exp(arg) + 1.0))
        pref = (g / (2.0 * np.pi**2 * HBARC**3)) * p**2 * dp
        n_s = np.sum(pref * f)
        nB += B * n_s
        if name == "N": nN += n_s
        eps += np.sum(pref * E * f)
        P += np.sum(pref * (p**2 / (3.0 * E)) * f)
    eps_ex = eps - MN_939 * nB
    return nB, eps_ex, P, P / max(eps_ex, 1e-12), 1.0 - nN / max(nB, 1e-12)

sp_N = [("N", 938.918, 4, 1, +1)]
sp_IBUU = [
    ("N", 938.918, 4, 1, +1), ("Delta(1232)", 1232.0, 16, 1, +1),
    ("N*(1440)", 1440.0, 4, 1, +1), ("N*(1535)", 1535.0, 4, 1, +1),
    ("pi", 138.0, 3, 0, -1), ("eta", 547.9, 1, 0, -1), ("rho", 775.3, 9, 0, -1), ("omega", 782.7, 3, 0, -1),
]
sp_SMASH = sp_IBUU + [
    ("N*(1520)", 1520.0, 8, 1, +1), ("Delta(1600)", 1600.0, 16, 1, +1), ("Delta(1620)", 1620.0, 8, 1, +1),
    ("N*(1650)", 1650.0, 4, 1, +1), ("N*(1675)", 1675.0, 12, 1, +1), ("N*(1680)", 1680.0, 12, 1, +1),
    ("Delta(1700)", 1700.0, 16, 1, +1), ("N*(1700)", 1700.0, 8, 1, +1), ("N*(1710)", 1710.0, 4, 1, +1),
    ("N*(1720)", 1720.0, 8, 1, +1), ("Delta(1900)", 1900.0, 8, 1, +1), ("Delta(1905)", 1905.0, 24, 1, +1),
    ("Delta(1910)", 1910.0, 8, 1, +1), ("Delta(1920)", 1920.0, 16, 1, +1), ("Delta(1930)", 1930.0, 24, 1, +1),
    ("Delta(1950)", 1950.0, 32, 1, +1), ("N*(1900)", 1900.0, 8, 1, +1), ("N*(1990)", 1990.0, 16, 1, +1),
    ("K", 495.0, 4, 0, -1), ("K*", 892.0, 12, 0, -1), ("eta'", 957.8, 1, 0, -1),
    ("phi", 1019.5, 3, 0, -1), ("f0/a0", 980.0, 4, 0, -1), ("b1/a1", 1230.0, 27, 0, -1), ("f2/a2", 1300.0, 20, 0, -1),
]
assert sum(g for _, _, g, _, _ in sp_IBUU) == 44 and sum(g for _, _, g, _, _ in sp_SMASH) == 347

for n_u, e_star, cond in [(2.0, 150.0, "HADES 2.4 GeV (2n0, e*=150)"),
                          (3.0, 300.0, "STAR 3.0 GeV  (3n0, e*=300)"),
                          (3.5, 500.0, "AGS/STAR 4 GeV (3.5n0, e*=500)")]:
    nt = n_u * 0.160
    vals_P = {}
    for nm, sp in [("N", sp_N), ("IBUU", sp_IBUU), ("SMASH", sp_SMASH)]:
        mu_of_T = lambda T, sp=sp: optimize.brentq(lambda mu: hrg_thermo(T, mu, sp)[0] - nt, -2000.0, 1400.0, xtol=1e-5)
        T_sol = optimize.brentq(lambda T, sp=sp: hrg_thermo(T, mu_of_T(T, sp), sp)[1] / nt - e_star, 25.0, 350.0, xtol=1e-4)
        _, _, P_th, Gam, f_res = hrg_thermo(T_sol, mu_of_T(T_sol, sp), sp)
        vals_P[nm] = (T_sol, P_th, Gam, f_res)
    print(f"  [HRG {cond:30s}] P_th(N/IBUU/SMASH) = {vals_P['N'][1]:.1f}/{vals_P['IBUU'][1]:.1f}/{vals_P['SMASH'][1]:.1f} MeV/fm^3 "
          f"(dP_IBUU->SMASH={vals_P['SMASH'][1]-vals_P['IBUU'][1]:+.1f}, Gamma={vals_P['IBUU'][2]:.3f}->{vals_P['SMASH'][2]:.3f})")
    if n_u == 2.0:
        assert abs(vals_P["SMASH"][1] - vals_P["IBUU"][1]) < 0.5
    if n_u == 3.5:
        assert vals_P["SMASH"][1] - vals_P["IBUU"][1] < -10.0

# ==============================================================================
# PILLAR 3: SMASH EQ.(21) GLS/WALD TENSION & AUDIT OF arXiv:2607.23195
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 3: SMASH EQ.(21) E895/STAR TENSION, ANTICORRELATION SLOPE & 2607.23195 AUDIT")
print("=" * 96)

y0_sm = np.array([0.40, 0.04, -0.04, 0.00, 0.04, 0.04])
A_sm = np.array([
    [ 0.35,  0.00],  # dv1/dy' at 2 AGeV
    [ 0.50,  0.14],  # dv1/dy' at 4 AGeV
    [ 0.36,  0.24],  # dv1/dy' at 8 AGeV
    [-0.06,  0.00],  # v2      at 2 AGeV
    [-0.06, -0.03],  # v2      at 4 AGeV
    [-0.03, -0.02],  # v2      at 8 AGeV
])
y_E895 = np.array([0.3013, 0.1925, 0.0561, -0.0510, -0.0051, +0.0143])
s_E895 = np.array([0.0300, 0.0190, 0.0056,  0.0034,  0.0030,  0.0046])
s_E895_sys = np.sqrt(s_E895**2 + np.array([0.05, 0.05, 0.03, 0.005, 0.005, 0.005])**2)

def gls(A, y0, y, s):
    W = np.diag(1.0 / s**2)
    cov = np.linalg.inv(A.T @ W @ A)
    th = cov @ (A.T @ W @ (y - y0))
    chi2 = float((y - (y0 + A @ th)).T @ W @ (y - (y0 + A @ th)))
    return th, cov, chi2

th_v1, C_v1, _ = gls(A_sm[:3], y0_sm[:3], y_E895[:3], s_E895[:3])
th_v2, C_v2, _ = gls(A_sm[3:], y0_sm[3:], y_E895[3:], s_E895[3:])
chi2_wald_stat = float((th_v1 - th_v2).T @ np.linalg.inv(C_v1 + C_v2) @ (th_v1 - th_v2))

th_v1s, C_v1s, _ = gls(A_sm[:3], y0_sm[:3], y_E895[:3], s_E895_sys[:3])
th_v2s, C_v2s, _ = gls(A_sm[3:], y0_sm[3:], y_E895[3:], s_E895_sys[3:])
chi2_wald_sys = float((th_v1s - th_v2s).T @ np.linalg.inv(C_v1s + C_v2s) @ (th_v1s - th_v2s))
assert chi2_wald_stat > 170.0 and chi2_wald_sys > 45.0
print(f"  [E895 v1 vs v2 2D Wald] stat-only: chi2={chi2_wald_stat:.1f} ({np.sqrt(chi2_wald_stat):.1f} sigma); "
      f"+b/pT sys: chi2={chi2_wald_sys:.1f} (p={1-stats.chi2.cdf(chi2_wald_sys,2):.2e}, {np.sqrt(chi2_wald_sys):.1f} sigma)")
print(f"    dv1-only (+sys): c23={th_v1s[0]:+.2f}+/-{np.sqrt(C_v1s[0,0]):.2f}, c34={th_v1s[1]:+.2f}+/-{np.sqrt(C_v1s[1,1]):.2f}")
print(f"    v2-only  (+sys): c23={th_v2s[0]:+.2f}+/-{np.sqrt(C_v2s[0,0]):.2f}, c34={th_v2s[1]:+.2f}+/-{np.sqrt(C_v2s[1,1]):.2f}")

logE = np.log([2.0, 4.0, 8.0])
d0_3 = np.interp(np.log(2.91), logE, y0_sm[:3]); v0_3 = np.interp(np.log(2.91), logE, y0_sm[3:])
Ad_3 = np.array([np.interp(np.log(2.91), logE, A_sm[:3, j]) for j in range(2)])
Av_3 = np.array([np.interp(np.log(2.91), logE, A_sm[3:, j]) for j in range(2)])
A_STAR = np.vstack([Ad_3, A_sm[2], Av_3, A_sm[5]])
y0_STAR = np.array([d0_3, y0_sm[2], v0_3, y0_sm[5]])
y_STAR = np.array([0.3964, 0.1217, -0.0188, +0.0283])
s_STAR = np.array([0.0076, 0.0152, 0.0020, 0.0060])
th_st, C_st, _ = gls(A_STAR, y0_STAR, y_STAR, s_STAR)
slope_34_23 = C_st[0, 1] / C_st[0, 0]
corr_st = C_st[0, 1] / np.sqrt(C_st[0, 0] * C_st[1, 1])
assert slope_34_23 < -2.5 and corr_st < -0.80
print(f"  [STAR Eq.(21) Anticorrelation] corr(c23,c34)={corr_st:+.3f}, conditional slope dc34/dc23={slope_34_23:+.3f}")
print(f"    => Delta c23=-0.20 (adding MD or xs systematic) shifts c34 by {slope_34_23*(-0.20):+.2f} (-0.03 -> {-0.03 + slope_34_23*(-0.20):+.2f})")

Elab_e895 = np.array([1.85, 3.9, 5.9, 7.9])
ymid_e895 = 0.5 * np.arccosh(1.0 + Elab_e895 / 0.938272)
e895_F_dyp = np.array([0.238, 0.205, 0.183, 0.164])
e895_F_err = np.array([0.015, 0.019, 0.016, 0.020])
e895_eps_dv1_dyp = np.array([0.2966, 0.1887, 0.1132, 0.0562])
ibuu_fig2_e895_dv1 = np.array([0.3034, 0.1891, 0.1200, 0.0633])
ibuu_fig2_mdi_dv1  = np.array([0.3370, 0.2589, 0.1779, 0.1165])
ibuu_fig2_mdi_dpx  = np.array([0.2414, 0.2222, 0.1634, 0.1494])
e895_err_dyp_10pct = np.array([0.0300, 0.0190, 0.0110, 0.0056])

rel_over_dyp = (ibuu_fig2_mdi_dv1 - ibuu_fig2_e895_dv1) / ibuu_fig2_e895_dv1 * 100.0
chi2_ibuu_dv1_dyp = float(np.sum(((ibuu_fig2_mdi_dv1 - ibuu_fig2_e895_dv1) / e895_err_dyp_10pct)**2))
chi2_ibuu_dv1_dy  = float(np.sum(((ibuu_fig2_mdi_dv1 - e895_eps_dv1_dyp / ymid_e895) / (e895_err_dyp_10pct / ymid_e895))**2))
chi2_ibuu_F_dyp   = float(np.sum(((ibuu_fig2_mdi_dpx - e895_F_dyp) / e895_F_err)**2))
chi2_ibuu_F_dy    = float(np.sum(((ibuu_fig2_mdi_dpx - e895_F_dyp / ymid_e895) / (e895_F_err / ymid_e895))**2))
assert chi2_ibuu_dv1_dyp / 4.0 > 30.0 and chi2_ibuu_F_dyp / 4.0 < 1.0
print(f"  [Audit 2607.23195] E895 y_mid = {np.round(ymid_e895, 3)}")
print(f"    MDI-230 vs plotted E895 dv1/dy': rel = {np.round(rel_over_dyp, 1)}%, chi2/dof = {chi2_ibuu_dv1_dyp:.1f}/4 ({chi2_ibuu_dv1_dyp/4:.1f})")
print(f"    MDI-230 vs unscaled E895 dv1/dy: chi2/dof = {chi2_ibuu_dv1_dy:.1f}/4 ({chi2_ibuu_dv1_dy/4:.1f})")
print(f"    MDI-230 Fig.2b vs E895 F(y'): chi2/dof = {chi2_ibuu_F_dyp:.2f}/4; vs Fy(y): chi2/dof = {chi2_ibuu_F_dy:.2f}/4")

# ==============================================================================
# PILLAR 4: FISHER INFORMATION & DENSITY-SENSITIVITY ATTRIBUTION (2-5 n0)
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 4: FISHER INFORMATION & MARGINALIZED INFORMATION GAIN ACROSS (2,3), (3,4), (4,5) n0")
print("=" * 96)
A_3bin = np.array([
    [ 0.35,  0.00,  0.000],
    [ 0.50,  0.14,  0.010],
    [ 0.36,  0.24,  0.038],
    [-0.06,  0.00,  0.000],
    [-0.06, -0.03,  0.000],
    [-0.03, -0.02, -0.005],
])
sig_prior = np.sqrt(1.0 / 12.0)
for lbl, sig in [("STAR-like exp precision", np.array([0.015, 0.015, 0.015, 0.005, 0.005, 0.005])),
                 ("With transport sys floor", np.array([0.050, 0.050, 0.050, 0.010, 0.010, 0.010]))]:
    F = A_3bin.T @ np.diag(1.0 / sig**2) @ A_3bin
    cov_post = np.linalg.inv(F + 12.0 * np.eye(3))
    sp = np.sqrt(np.diag(cov_post))
    ig = (1.0 - sp / sig_prior) * 100.0
    fd = np.diag(F)
    print(f"  {lbl:26s}: rel F_kk = ({fd[0]/fd[0]*100:5.1f}%, {fd[1]/fd[0]*100:4.1f}%, {fd[2]/fd[0]*100:4.2f}%) | "
          f"info gain = ({ig[0]:4.1f}%, {ig[1]:4.1f}%, {ig[2]:4.1f}%)")
    assert fd[2] / fd[0] < 0.005
    if "sys" in lbl:
        assert ig[2] < 2.0

# ==============================================================================
# PILLAR 5a: EXPLICIT UrQMD c_s^2(eps) -> P(n_B) RECONSTRUCTION & ANCHOR AUDIT
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 5a: UrQMD (arXiv:2211.11670 Fig. 5) c_s^2(eps) -> P(n_B) RECONSTRUCTION & ANCHOR AUDIT")
print("=" * 96)

# Digitized vector curves extracted directly from arXiv:2211.11670 csqband.pdf:
#   - Violet CMF curve up to eps = 260.5 MeV/fm^3 (caption: CMF fixed up to 270 MeV/fm^3, i.e., n_B <= 2 n_0)
#   - Red 15-pt MEAN and causality-filtered (<4.5 n0) pointwise 68% c_s^2 band edges (eps = 270..799 MeV/fm^3)
#   - Black 13-pt MEAN and band edges (eps = 270..799 MeV/fm^3)
URQMD_CMF_EPS = np.array([
    0.05, 13.03, 26.01, 38.91, 51.77, 64.59, 77.42, 90.22, 103.02, 115.83,
    128.64, 141.46, 154.33, 167.24, 180.21, 193.27, 206.43, 219.72, 233.15, 246.73, 260.50
])
URQMD_CMF_CS2 = np.array([
    -0.0008, -0.0057, -0.0105, -0.0094, -0.0066, -0.0042, -0.0007, 0.0054, 0.0130, 0.0232,
    0.0364, 0.0526, 0.0720, 0.0943, 0.1191, 0.1461, 0.1745, 0.2038, 0.2334, 0.2627, 0.2909
])
URQMD_15M_EPS = np.array([
    276.51, 290.19, 303.99, 317.93, 346.41, 361.00, 375.52, 391.09, 406.65, 422.58,
    438.83, 455.00, 472.95, 490.67, 508.85, 527.38, 546.45, 565.94, 585.85, 606.13,
    626.76, 647.68, 668.04, 689.43, 711.74, 733.53, 756.13, 777.19, 798.40, 819.83, 841.42, 849.11
])
URQMD_15M_CS2 = np.array([
    0.2215, 0.2704, 0.3241, 0.3863, 0.4885, 0.5564, 0.5989, 0.6377, 0.6844, 0.7177,
    0.7536, 0.7516, 0.7409, 0.7516, 0.7421, 0.7223, 0.6939, 0.6618, 0.6243, 0.5832,
    0.5403, 0.5065, 0.4657, 0.4113, 0.3784, 0.3568, 0.3551, 0.3742, 0.4004, 0.4525, 0.5443, 0.5931
])
URQMD_13M_EPS = np.array([
    275.68, 290.72, 306.08, 321.73, 337.27, 353.86, 370.27, 386.50, 420.44, 437.31,
    454.08, 470.28, 487.69, 504.25, 520.61, 536.58, 552.36, 567.78, 582.85, 597.55,
    611.86, 625.78, 638.51, 651.75, 665.45, 678.29, 691.74, 693.69
])
URQMD_13M_CS2 = np.array([
    0.3565, 0.3461, 0.3277, 0.3040, 0.2668, 0.2207, 0.1765, 0.1219, -0.0012, -0.0673,
    -0.1387, -0.1986, -0.2612, -0.3249, -0.3794, -0.4234, -0.4520, -0.4634, -0.4522, -0.4129,
    -0.3394, -0.2288, -0.0731, 0.1371, 0.4090, 0.7016, 1.1392, 1.2162
])
URQMD_BAND_EPS = np.array([
    270.0, 280.0, 290.0, 300.0, 310.0, 320.0, 330.0, 340.0, 350.0, 360.0,
    370.0, 380.0, 390.0, 400.0, 410.0, 420.0, 430.0, 440.0, 450.0, 460.0,
    470.0, 480.0, 490.0, 500.0, 510.0, 520.0, 530.0, 540.0, 550.0, 560.0,
    570.0, 580.0, 590.0, 600.0, 610.0, 620.0, 630.0, 640.0, 650.0, 660.0,
    670.0, 680.0, 690.0, 700.0, 710.0, 720.0, 730.0, 740.0, 750.0, 760.0,
    770.0, 780.0, 790.0, 799.0
])
URQMD_15LO_CS2 = np.array([
    0.0711, 0.1143, 0.1455, 0.1707, 0.1943, 0.2190, 0.2463, 0.2768, 0.3103, 0.3461,
    0.3834, 0.4210, 0.4578, 0.4929, 0.5252, 0.5541, 0.5791, 0.5999, 0.6163, 0.6284,
    0.6363, 0.6401, 0.6401, 0.6366, 0.6296, 0.6193, 0.6059, 0.5891, 0.5690, 0.5454,
    0.5181, 0.4869, 0.4517, 0.4125, 0.3693, 0.3224, 0.2722, 0.2192, 0.1645, 0.1089,
    0.0538, 0.0005, -0.0496, -0.0951, -0.1347, -0.1674, -0.1925, -0.2098, -0.2199, -0.2237,
    -0.2232, -0.2209, -0.2199, -0.2230
])
URQMD_15HI_CS2 = np.array([
    0.2993, 0.3137, 0.3469, 0.3933, 0.4483, 0.5085, 0.5707, 0.6325, 0.6918, 0.7470,
    0.7968, 0.8402, 0.8766, 0.9060, 0.9282, 0.9438, 0.9533, 0.9576, 0.9576, 0.9544,
    0.9491, 0.9426, 0.9360, 0.9300, 0.9252, 0.9221, 0.9208, 0.9213, 0.9232, 0.9260,
    0.9291, 0.9317, 0.9329, 0.9318, 0.9277, 0.9198, 0.9079, 0.8915, 0.8709, 0.8465,
    0.8190, 0.7896, 0.7597, 0.7310, 0.7055, 0.6849, 0.6714, 0.6666, 0.6720, 0.6888,
    0.7176, 0.7585, 0.8109, 0.8674
])
URQMD_13LO_CS2 = np.array([
    0.2155, 0.2198, 0.2301, 0.2378, 0.2369, 0.2242, 0.1986, 0.1609, 0.1130, 0.0576,
    -0.0023, -0.0635, -0.1235, -0.1801, -0.2318, -0.2777, -0.3179, -0.3528, -0.3835, -0.4114,
    -0.4379, -0.4649, -0.4937, -0.5257, -0.5617, -0.6022, -0.6472, -0.6963, -0.7487, -0.8030,
    -0.8581, -0.9122, -0.9641, -1.0126, -1.0567, -1.0962, -1.1312, -1.1626, -1.1920, -1.2213,
    -1.2531, -1.2905, -1.3365, -1.3942, -1.4667, -1.5564, -1.6657, -1.7968, -1.9518, -2.1340,
    -2.3488, -2.6054, -2.9196, -3.2724
])
URQMD_13HI_CS2 = np.array([
    0.4623, 0.4351, 0.4003, 0.3671, 0.3394, 0.3180, 0.3023, 0.2909, 0.2825, 0.2762,
    0.2710, 0.2666, 0.2625, 0.2583, 0.2537, 0.2479, 0.2404, 0.2302, 0.2165, 0.1986,
    0.1760, 0.1484, 0.1163, 0.0805, 0.0427, 0.0052, -0.0289, -0.0560, -0.0719, -0.0721,
    -0.0519, -0.0069, 0.0674, 0.1745, 0.3175, 0.4983, 0.7179, 0.9765, 1.2731, 1.6060,
    1.9734, 2.3734, 2.8047, 3.2676, 3.7641, 4.2992, 4.8812, 5.5225, 6.2394, 7.0523,
    7.9848, 9.0619, 10.3079, 11.5895
])

# Integrate violet CMF c_s^2(eps) curve up to the eps = 270.0 MeV/fm^3 splice point
slope_cmf_end = (URQMD_CMF_CS2[-1] - URQMD_CMF_CS2[-2]) / (URQMD_CMF_EPS[-1] - URQMD_CMF_EPS[-2])
cs2_cmf_270 = URQMD_CMF_CS2[-1] + slope_cmf_end * (270.0 - URQMD_CMF_EPS[-1])
e_cmf_270 = np.append(URQMD_CMF_EPS, 270.0)
c_cmf_270 = np.append(URQMD_CMF_CS2, cs2_cmf_270)
P_cmf_int_270 = float(integrate.trapezoid(c_cmf_270, e_cmf_270))
eg_cmf_fine = np.linspace(float(e_cmf_270[0]), 270.0, 2000)
Pg_cmf_fine = integrate.cumulative_trapezoid(np.interp(eg_cmf_fine, e_cmf_270, c_cmf_270), eg_cmf_fine, initial=0.0)
lnu_cmf_fine = integrate.cumulative_trapezoid(1.0 / (eg_cmf_fine + Pg_cmf_fine), eg_cmf_fine, initial=0.0)
u_cmf_fine = 2.0 * np.exp(lnu_cmf_fine - lnu_cmf_fine[-1])
P_cmf_150_A = float(np.interp(1.5, u_cmf_fine, Pg_cmf_fine))
assert abs(P_cmf_int_270 - 23.44) < 0.1
print(f"  CMF c_s^2(eps) integral from eps=0 to 270.0 MeV/fm^3 => P_2 = {P_cmf_int_270:.2f} MeV/fm^3 (P_1.5 = {P_cmf_150_A:.2f})")
print("  Note: UrQMD (arXiv:2211.11670 Eq. 3) fixes V(n_B) = V_CMF(n_B) for n_B <= 2n0 (h = -22.07 MeV),")
print("        so P(2n0) has ZERO fitted uncertainty in the model.")

def reconstruct_urqmd_Pn(eps_branch, cs2_branch, u_ref, eps_ref, P_ref, u_targets=(2.0, 2.5, 3.0, 3.5, 4.0, 4.5)):
    """
    Thermodynamic reconstruction of P(u = n_B/n_0) and eps(u) from a c_s^2(eps) curve:
      P(eps)   = P_ref + int_{eps_ref}^{eps} c_s^2(eps') deps'
      ln(u/u_ref) = int_{eps_ref}^{eps} deps' / (eps' + P(eps'))
    """
    e_full = np.concatenate([URQMD_CMF_EPS, eps_branch])
    c_full = np.concatenate([URQMD_CMF_CS2, cs2_branch])
    e_hi = np.linspace(eps_ref, min(float(e_full[-1]), 900.0), 4000)
    c_hi = np.interp(e_hi, e_full, c_full)
    P_hi = P_ref + integrate.cumulative_trapezoid(c_hi, e_hi, initial=0.0)
    valid = (e_hi + P_hi) > 1.0
    e_hi, P_hi = e_hi[valid], P_hi[valid]
    u_hi = np.exp(np.log(u_ref) + integrate.cumulative_trapezoid(1.0 / (e_hi + P_hi), e_hi, initial=0.0))
    u_at_270 = float(np.interp(270.0, e_hi, u_hi)) if eps_ref <= 270.0 else float("nan")
    P_out = {ut: (float(np.interp(ut, u_hi, P_hi)) if (u_hi[0] - 1e-9 <= ut <= u_hi[-1]) else float("nan")) for ut in u_targets}
    eps_out = {ut: (float(np.interp(ut, u_hi, e_hi)) if (u_hi[0] - 1e-9 <= ut <= u_hi[-1]) else float("nan")) for ut in u_targets}
    return P_out, eps_out, u_at_270

urqmd_recons = {}
for key, desc, uref, eref, pref in [
    ("A", "Anchor A (Primary CMF splice: u=2.0, eps=270.0, P=23.44 from int cs2_CMF)", 2.0, 270.0, P_cmf_int_270),
    ("B", "Anchor B (CMF eos_cmf.pdf P(2n0): u=2.0, eps=270.0, P=32.43)",              2.0, 270.0, 32.43),
    ("C", "Anchor C (Prior submission repro: u=1.0, eps=141.7, P=0.0)",                1.0, 141.7, 0.0),
    ("D", "Anchor D (n0=0.16 sat anchor: u=1.0, eps=147.52, P=0.0)",                   1.0, 147.52, 0.0),
]:
    urqmd_recons[key] = {}
    print(f"\n  --- {desc} ---")
    for br_name, eb, cb in [
        ("15pt_lo", URQMD_BAND_EPS, URQMD_15LO_CS2),
        ("15pt_M",  URQMD_15M_EPS,  URQMD_15M_CS2),
        ("15pt_hi", URQMD_BAND_EPS, URQMD_15HI_CS2),
        ("13pt_lo", URQMD_BAND_EPS, URQMD_13LO_CS2),
        ("13pt_M",  URQMD_13M_EPS,  URQMD_13M_CS2),
        ("13pt_hi", URQMD_BAND_EPS, URQMD_13HI_CS2),
    ]:
        P_d, eps_d, u270 = reconstruct_urqmd_Pn(eb, cb, uref, eref, pref)
        urqmd_recons[key][br_name] = (P_d, eps_d, u270)
        vals = " ".join(f"{P_d[u]:6.1f}" if not math.isnan(P_d[u]) else "   nan" for u in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5))
        print(f"    {br_name:7s} (u@270={u270:.2f}): P(2.0..4.5) = {vals}")

# Verify key Anchor A and Anchor C invariants
assert urqmd_recons["A"]["15pt_lo"][0][2.0] == urqmd_recons["A"]["15pt_hi"][0][2.0]  # fixed CMF at 2n0!
assert abs(urqmd_recons["A"]["15pt_lo"][0][3.0] - 71.8) < 0.3
assert abs(urqmd_recons["A"]["15pt_hi"][0][3.0] - 133.0) < 0.3
assert abs(urqmd_recons["A"]["15pt_lo"][0][4.0] - 176.5) < 0.4
assert abs(urqmd_recons["A"]["15pt_hi"][0][4.0] - 335.9) < 0.4
assert urqmd_recons["C"]["15pt_M"][2] < 1.90  # confirms Anchor C placed 270 MeV/fm^3 below 2.0 n0!
assert abs(urqmd_recons["C"]["15pt_M"][0][3.0] - 129.0) < 0.5  # reproduces prior submission (~128.7)

# ==============================================================================
# PILLAR 5b: WHY INTEGRATING POINTWISE 68% c_s^2 EDGES != 68% P(n_B) CREDIBLE BAND
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 5b: BAND-EDGE VARIANCE INEQUALITY & SMASH-BAYES MONTE CARLO COVERAGE CHECK")
print("=" * 96)
print("  Analytic variance inequality: P(eps) = P_2 + int_{eps_2}^{eps} c_s^2(eps') deps'")
print("    => Var[P(eps)] = int int Cov(c_s^2(e1), c_s^2(e2)) de1 de2 <= (int sigma_{c_s^2}(e') de')^2,")
print("    with equality ONLY if Corr(c_s^2(e1), c_s^2(e2)) == +1 everywhere.")
print("  Direct numerical test on SMASH-Bayes (arXiv:2208.11996: K0=285+/-67, c23=0.49+/-0.13, c34=-0.03+/-0.15):")

rng_mc = np.random.default_rng(42)
means_sb = np.array([285.0, 0.49, -0.03])
stds_sb  = np.array([67.0, 0.13, 0.15])
us_mc = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5]
p_edge_lo = build_smash_bayes_curve(*(means_sb - stds_sb), 0.30, us_mc)[0]
p_edge_hi = build_smash_bayes_curve(*(means_sb + stds_sb), 0.30, us_mc)[0]

mc_ratios = {}
for case_key, label, corr in [
    ("uncorr", "Uncorrelated bins (rho = 0)", np.eye(3)),
    ("anticorr", "Anti-correlated SMASH-like (rho(K0,c23)=-0.88, rho(c23,c34)=-0.78, rho(K0,c34)=+0.55)",
     np.array([[1.0, -0.88, 0.55], [-0.88, 1.0, -0.78], [0.55, -0.78, 1.0]])),
]:
    cov_mc = np.outer(stds_sb, stds_sb) * corr
    draws = rng_mc.multivariate_normal(means_sb, cov_mc, size=40000)
    draws = draws[draws[:, 0] > 130.0]
    # Vectorized exact evaluation of piecewise-c_s^2 P(u)
    n0_s = 0.166; m_s = MN_938; E_bin_s = -15.65
    kF0 = (1.5 * np.pi**2 * n0_s)**(1.0 / 3.0) * HBARC
    EF0 = np.sqrt(kF0**2 + m_s**2)
    Pkin0 = Pkin_rel(n0_s, m_s); Ekin0 = ekin_rel(n0_s, m_s)
    Pkin2 = Pkin_rel(2.0 * n0_s, m_s)
    kF2 = (1.5 * np.pi**2 * (2.0 * n0_s))**(1.0 / 3.0) * HBARC
    EF2 = np.sqrt(kF2**2 + m_s**2)
    R1 = -Pkin0 / n0_s - (E_bin_s - Ekin0)
    K_arr, c23_arr, c34_arr = draws[:, 0], draws[:, 1], draws[:, 2]
    R2 = (K_arr / 9.0 - kF0**2 / (3.0 * EF0)) + 2.0 * Pkin0 / n0_s
    gam = R2 / R1
    B_a = R1 * (gam + 1.0) / (gam - 1.0)
    A_a = 2.0 * (-Pkin0 / n0_s - B_a * gam / (gam + 1.0))
    U2 = A_a * 2.0 + B_a * (2.0**gam)
    V2 = n0_s * (0.5 * A_a * 4.0 + (B_a / (gam + 1.0)) * (2.0**(gam + 1.0)))
    P2 = Pkin2 + (2.0 * n0_s) * U2 - V2
    mu2 = EF2 + U2

    def vec_step(u_a, P_a, mu_a, u_b, c2):
        r = u_b / u_a
        mu_b = mu_a * (r**c2)
        dP = np.where(np.abs(1.0 + c2) < 1e-8,
                      c2 * n0_s * u_a * mu_a * np.log(r),
                      (c2 / (1.0 + c2)) * n0_s * u_a * mu_a * (r**(1.0 + c2) - 1.0))
        return P_a + dP, mu_b

    P25, _ = vec_step(2.0, P2, mu2, 2.5, c23_arr)
    P30, mu3 = vec_step(2.0, P2, mu2, 3.0, c23_arr)
    P35, _ = vec_step(3.0, P30, mu3, 3.5, c34_arr)
    P40, mu4 = vec_step(3.0, P30, mu3, 4.0, c34_arr)
    P45, _ = vec_step(4.0, P40, mu4, 4.5, np.full_like(c34_arr, 0.30))
    P_map_mc = {2.0: P2, 2.5: P25, 3.0: P30, 3.5: P35, 4.0: P40, 4.5: P45}
    print(f"\n  Case: {label}")
    mc_ratios[case_key] = {}
    for u in us_mc:
        arr = P_map_mc[u]
        q16, q84 = np.percentile(arr, [15.865, 84.135])
        w_true = q84 - q16
        lo_e, hi_e = p_edge_lo[u]["P"], p_edge_hi[u]["P"]
        w_edge = hi_e - lo_e
        cov_e = float(np.mean((arr >= lo_e) & (arr <= hi_e)) * 100.0)
        mc_ratios[case_key][u] = (w_edge / w_true, cov_e)
        print(f"    u={u:.1f}: true 68% CI=[{q16:5.1f},{q84:5.1f}] (w={w_true:5.1f}) | "
              f"edge env=[{lo_e:5.1f},{hi_e:5.1f}] (w={w_edge:5.1f}) | ratio={w_edge/w_true:4.2f}x | cov={cov_e:5.1f}%")

# Assert strict width inflation > 1.25x for uncorrelated and > 1.8x for anti-correlated at u >= 2.5
for u in [2.5, 3.0, 3.5, 4.0, 4.5]:
    assert mc_ratios["uncorr"][u][0] > 1.25 and mc_ratios["uncorr"][u][1] > 78.0
    assert mc_ratios["anticorr"][u][0] > 1.85 and mc_ratios["anticorr"][u][1] > 93.0

# ==============================================================================
# PILLAR 5c: INTERVAL TAXONOMY, OVERLAPS, HETEROGENEITY & CAUSALITY TO 5 n0
# ==============================================================================
print("\n" + "=" * 96)
print("PILLAR 5c: INTERVAL TAXONOMY, OVERLAPS, EXPLORATORY HETEROGENEITY & CAUSALITY TO 5 n0")
print("=" * 96)

# Explicit interval definitions with verified provenance & category:
# Category I-a: SMASH-Bayes +/-1sigma (68% CI, arXiv:2208.11996 Fig. 11 cs2_paper_50000_EOSs.png; STAR v1+v2, no MD)
#   Note: The green band in arXiv:2301.13253 Fig. 2.4 (VDF_generalized_cs2_plots_white_paper.pdf) matches
#   mean +/- 2*sigma (~95% CI) of arXiv:2208.11996 Fig. 11 to <=1.2 MeV/fm^3 (and +/-1sigma to <0.9 MeV/fm^3) across 2.0-4.5 n0.
smash_2s = {
    2.0: (4.80, 33.41), 2.5: (50.95, 72.77), 3.0: (72.66, 146.37),
    3.5: (84.78, 128.84), 4.0: (54.57, 154.92), 4.5: (83.15, 187.54),
}
smash_1s = {
    u: (0.5 * (lo + hi) - 0.25 * (hi - lo), 0.5 * (lo + hi) + 0.25 * (hi - lo))
    for u, (lo, hi) in smash_2s.items()
}
# Verify smash_1s matches direct sub-pixel measurements of 2208.11996 Fig. 11 thick dashed lines (within 0.9 MeV/fm^3)
fig11_1s_direct = {2.0: (12.0, 25.9), 2.5: (56.3, 66.5), 3.0: (91.0, 127.5), 3.5: (95.7, 117.8), 4.0: (79.5, 129.5), 4.5: (109.2, 161.5)}
for u in fig11_1s_direct:
    assert abs(smash_1s[u][0] - fig11_1s_direct[u][0]) < 0.6 and abs(smash_1s[u][1] - fig11_1s_direct[u][1]) < 0.9

# Category I-b: SMASH+MD HADES-Bayes 68% CI (arXiv:2409.16927 anc/EOS_comparison.txt, valid <=2.5n0; acausal >3.78n0)
hades_1s = {2.0: (26.44, 27.63), 2.5: (62.64, 65.97)}

# Category II: FOPI-IQMD single-parameter Skyrme error band K0=190+/-30 MeV (arXiv:1501.05246; 2301.13253 polygon)
fopi = {2.0: (7.54, 13.24), 2.5: (14.35, 28.71)}

# Category III: DLL-pBUU empirical transport-model consistency envelope (nucl-th/0208016; NOT stated as 68% CI)
dll = {
    2.0: (7.44, 13.62), 2.5: (16.00, 36.96), 3.0: (26.10, 74.54),
    3.5: (41.55, 117.39), 4.0: (56.13, 159.89), 4.5: (57.72, 206.65),
}

# Category IV: JAM2 RQMDv [MS2, MH2] author-constructed discrete model bracket (arXiv:2109.07594 Table 1)
#   (NOT a published band: MS2 describes E895 sideward flow for L=0.5 & 2.0 fm^2; MH2 describes it for L=2.0 but overestimates for L=0.5)
jam2_br = {
    u: (res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][u]["P"],
        res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][u]["P"])
    for u in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5)
}

# Category V: UrQMD-15pt & UrQMD-13pt reconstructed c_s^2-edge extremal envelopes (arXiv:2211.11670 Fig. 5)
#   (NOT 68% P(n_B) CIs; fixed to CMF for n_B <= 2n0; fitted to v2 & <m_T>-m0 with v1 only as cross-check)
urqmd15_A = {u: (urqmd_recons["A"]["15pt_lo"][0][u], urqmd_recons["A"]["15pt_hi"][0][u]) for u in (2.5, 3.0, 3.5, 4.0, 4.5)}
urqmd15_B = {u: (urqmd_recons["B"]["15pt_lo"][0][u], urqmd_recons["B"]["15pt_hi"][0][u]) for u in (2.5, 3.0, 3.5, 4.0, 4.5)}
urqmd13_A = {u: (urqmd_recons["A"]["13pt_lo"][0][u], urqmd_recons["A"]["13pt_hi"][0][u]) for u in (2.5, 3.0, 3.5, 4.0)}
urqmd15_prev = {2.0: (25.9, 28.8), 2.5: (45.9, 79.4), 3.0: (91.3, 171.5), 3.5: (150.7, 279.1), 4.0: (188.1, 390.4)}

def overlap_union(named_bands):
    lo = max(b[0] for _, b in named_bands)
    hi = min(b[1] for _, b in named_bands)
    ulo = min(b[0] for _, b in named_bands)
    uhi = max(b[1] for _, b in named_bands)
    return (lo, hi), (ulo, uhi)

def dl_diagnostic(named_bands):
    vals = np.array([0.5 * (b[0] + b[1]) for _, b in named_bands])
    sigs = np.array([0.5 * (b[1] - b[0]) for _, b in named_bands])
    w = 1.0 / sigs**2
    mu_fe = float(np.sum(w * vals) / np.sum(w))
    Q = float(np.sum(w * (vals - mu_fe)**2))
    df = len(vals) - 1
    p_Q = float(1.0 - stats.chi2.cdf(Q, df))
    I2 = max(0.0, (Q - df) / Q) * 100.0 if Q > 0 else 0.0
    C = float(np.sum(w) - np.sum(w**2) / np.sum(w))
    tau2 = max(0.0, (Q - df) / C)
    w_re = 1.0 / (sigs**2 + tau2)
    mu_re = float(np.sum(w_re * vals) / np.sum(w_re))
    se_re = float(np.sqrt(1.0 / np.sum(w_re)))
    pred = float(np.sqrt(se_re**2 + tau2))
    return dict(k=len(vals), Q=Q, df=df, p_Q=p_Q, I2=I2, tau=math.sqrt(tau2), mu_re=mu_re, pred=pred)

print("--- 1. v1+v2 Overlap Corridors (EXCLUDING UrQMD-15pt, which fits v2 & <m_T>-m0 only) ---")
print("  (a) DLL + JAM2[MS2,MH2] (Lorentz-vector MD) + SMASH +/-2sigma white-paper band (prior nonrel JAM2 gave [114.0,154.9] at 4n0):")
for u in (3.0, 3.5, 4.0):
    (lo, hi), (ulo, uhi) = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH2s", smash_2s[u])])
    assert hi > lo, f"Expected non-empty overlap at {u}n0!"
    print(f"    n={u:.1f}n0: NON-EMPTY overlap = [{lo:5.1f}, {hi:5.1f}] (width={hi-lo:4.1f}) | union = [{ulo:5.1f}, {uhi:5.1f}]")

print("  (b) Corrected SMASH +/-1sigma (68% CI, 2208.11996 Fig. 11) + DLL + JAM2[MS2,MH2]:")
for u in (3.0, 3.5, 4.0):
    (lo, hi), (ulo, uhi) = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u])])
    st = f"NON-EMPTY [{lo:5.1f}, {hi:5.1f}] (width={hi-lo:4.1f})" if hi >= lo else f"EMPTY (gap={lo-hi:4.1f}; closes at SMASH +/-2sig)"
    print(f"    n={u:.1f}n0: {st} | union = [{ulo:5.1f}, {uhi:5.1f}]")
assert overlap_union([("DLL", dll[3.5]), ("JAM2", jam2_br[3.5]), ("SMASH1s", smash_1s[3.5])])[0][1] > 117.0
assert overlap_union([("DLL", dll[4.0]), ("JAM2", jam2_br[4.0]), ("SMASH1s", smash_1s[4.0])])[0][1] > 129.0

print("  (c) Published v1+v2 bands ONLY (DLL empirical envelope + SMASH-Bayes +/-1sig / +/-2sig; NO JAM2 bracket):")
for u in (3.0, 3.5, 4.0, 4.5):
    (lo1, hi1), _ = overlap_union([("DLL", dll[u]), ("SMASH1s", smash_1s[u])])
    (lo2, hi2), _ = overlap_union([("DLL", dll[u]), ("SMASH2s", smash_2s[u])])
    s1 = f"[{lo1:5.1f}, {hi1:5.1f}]" if hi1 >= lo1 else f"EMPTY (gap={lo1-hi1:4.1f})"
    s2 = f"[{lo2:5.1f}, {hi2:5.1f}]" if hi2 >= lo2 else f"EMPTY (gap={lo2-hi2:4.1f})"
    print(f"    n={u:.1f}n0: DLL & SMASH(1s) = {s1:20s} | DLL & SMASH(2s) = {s2}")

print("\n--- 2. Including UrQMD-15pt Reconstructed Extremal Envelope (Anchor A vs Anchor B vs Prior C) ---")
for lbl, urq in [("Anchor A (CMF splice P2=23.4)", urqmd15_A), ("Anchor B (CMF P2=32.4)", urqmd15_B), ("Prior Anchor C (eps1=142)", urqmd15_prev)]:
    print(f"  [{lbl}]")
    for u in (3.0, 3.5, 4.0):
        (lo2, hi2), (ulo2, uhi2) = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH2s", smash_2s[u]), ("UrQMD15", urq[u])])
        (lo1, hi1), (ulo1, uhi1) = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u]), ("UrQMD15", urq[u])])
        s2 = f"[{lo2:5.1f},{hi2:5.1f}]" if hi2 >= lo2 else f"EMPTY(gap={lo2-hi2:4.1f})"
        s1 = f"[{lo1:5.1f},{hi1:5.1f}]" if hi1 >= lo1 else f"EMPTY(gap={lo1-hi1:4.1f})"
        print(f"    n={u:.1f}n0: w/SMASH2s={s2:18s} union=[{ulo2:5.1f},{uhi2:5.1f}] | w/SMASH1s={s1:18s} union=[{ulo1:5.1f},{uhi1:5.1f}]")
# Verify that under Anchor A, 3.0 n0 STILL has a non-empty overlap [72.7, 74.5] with SMASH +/-2sigma!
assert overlap_union([("DLL", dll[3.0]), ("JAM2", jam2_br[3.0]), ("SMASH2s", smash_2s[3.0]), ("UrQMD15", urqmd15_A[3.0])])[0][1] > 74.0

print("  [Alternative: UrQMD-13pt Anchor A (dropping 2 lowest <m_T>-m0 points)]")
for u in (3.0, 3.5, 4.0):
    (lo2, hi2), _ = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH2s", smash_2s[u]), ("UrQMD13", urqmd13_A[u])])
    (lo1, hi1), _ = overlap_union([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u]), ("UrQMD13", urqmd13_A[u])])
    s2 = f"[{lo2:5.1f},{hi2:5.1f}]" if hi2 >= lo2 else f"EMPTY(gap={lo2-hi2:4.1f})"
    s1 = f"[{lo1:5.1f},{hi1:5.1f}]" if hi1 >= lo1 else f"EMPTY(gap={lo1-hi1:4.1f})"
    print(f"    n={u:.1f}n0: UrQMD-13pt A=[{urqmd13_A[u][0]:5.1f},{urqmd13_A[u][1]:5.1f}] | w/SMASH2s={s2:18s} | w/SMASH1s={s1}")

print("\n--- 3. Exploratory Dispersion / Heterogeneity Diagnostics (Unlike Intervals; NOT Formal Normal Meta-Analysis) ---")
print("  (a) 2.0-2.5 n0 (excluding CMF-fixed UrQMD at 2.0 n0; SMASH +/-1sigma):")
for u in (2.0, 2.5):
    bl = [("FOPI", fopi[u]), ("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u]), ("HADES", hades_1s[u])]
    if u == 2.5: bl.append(("UrQMD15A", urqmd15_A[u]))
    r = dl_diagnostic(bl)
    assert r["p_Q"] < 1e-8
    print(f"    n={u:.1f}n0 (k={r['k']}): Q={r['Q']:5.1f} (p={r['p_Q']:.2e}), I2={r['I2']:4.1f}%, tau={r['tau']:4.1f}")
print("  (b) True Bayesian 68% CIs ONLY (SMASH-Bayes +/-1sigma vs HADES-Bayes +/-1sigma at 2.0-2.5 n0):")
for u in (2.0, 2.5):
    r = dl_diagnostic([("SMASH1s", smash_1s[u]), ("HADES1s", hades_1s[u])])
    print(f"    n={u:.1f}n0 (k=2): SMASH1s={tuple(round(x,1) for x in smash_1s[u])}, HADES1s={hades_1s[u]} -> Q={r['Q']:.2f} (p={r['p_Q']:.3f})")
print("  (c) 3.0-4.0 n0 (NOT statistically significant whether UrQMD-15pt is included or excluded):")
for u in (3.0, 3.5, 4.0):
    r_w  = dl_diagnostic([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u]), ("UrQMD15A", urqmd15_A[u])])
    r_no = dl_diagnostic([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH1s", smash_1s[u])])
    r_pr = dl_diagnostic([("DLL", dll[u]), ("JAM2", jam2_br[u]), ("SMASH2s", smash_2s[u]), ("UrQMD15p", urqmd15_prev[u])])
    assert r_w["p_Q"] > 0.20 and r_no["p_Q"] > 0.10 and r_pr["p_Q"] > 0.25
    print(f"    n={u:.1f}n0: w/UrQMD-A(1s) Q={r_w['Q']:4.2f} (p={r_w['p_Q']:.2f}) | "
          f"no-UrQMD(1s) Q={r_no['Q']:4.2f} (p={r_no['p_Q']:.2f}) | "
          f"prior-4band Q={r_pr['Q']:4.2f} (p={r_pr['p_Q']:.2f})")

# --- 4. Unweighted Inter-Code Dispersion (7 Independent High-Energy Best-Fit Curves) ---
# [DLL-mid, IBUU-MDI230, JAM2-MS2, JAM2-MH2, JAM-RMF-MD2, SMASH-Bayes-MAP, UrQMD-15pt-MEAN (Anchor A)]
print("\n--- 4. Unweighted Inter-Code Dispersion (7 High-Energy Single-Code Best-Fit Curves; UrQMD Anchor A) ---")
for u in (2.0, 2.5, 3.0, 3.5, 4.0):
    dll_mid = 0.5 * (dll[u][0] + dll[u][1])
    u15_m = urqmd_recons["A"]["15pt_M"][0][u]
    arr = np.array([
        dll_mid,
        res_models["IBUU MDI-230 (2607.23195)"]["grid"][u]["P"],
        res_models["JAM2 RQMDv MS2 K210 (2109.07594)"]["grid"][u]["P"],
        res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][u]["P"],
        res_models["JAM RMF MD2 bestfit (2004.05550)"]["grid"][u]["P"],
        sb_map[u]["P"],
        u15_m,
    ])
    ratio = arr.max() / arr.min()
    assert 2.2 < ratio < 3.0
    print(f"  n={u:.1f}n0: mean={arr.mean():5.1f}, SD={arr.std(ddof=1):4.1f}, median={np.median(arr):5.1f}, "
          f"min-max=[{arr.min():5.1f},{arr.max():5.1f}] ({ratio:.2f}x)")

# --- 5. First-Law eps_4 & Analytical Relativistic Causality Bounds (0 <= c_s^2 <= 1) at 4.5 and 5.0 n0 ---
def verify_causality_ode(P4, eps4, c2, u_target=5.0):
    sol = integrate.solve_ivp(
        lambda u, y: [c2 * (y[1] + y[0]) / u, (y[1] + y[0]) / u],
        [4.0, u_target], [P4, eps4], rtol=1e-12, atol=1e-14
    )
    P_ode = sol.y[0, -1]
    P_ana = P4 + (c2 / (1.0 + c2)) * (eps4 + P4) * ((u_target / 4.0)**(1.0 + c2) - 1.0)
    assert abs(P_ode - P_ana) < 1e-9, f"Causality ODE mismatch: {P_ode} vs {P_ana}"
    return P_ana

eps4_mh2 = res_models["JAM2 RQMDv MH2 K380 (2109.07594)"]["grid"][4.0]["eps"]
# First-law eps_4 along upper edge of each corridor:
# (1) SMASH-Bayes +/-1sigma upper edge (u=1..4; P(1.5)=7.35 from 2301.13253 Fig. 2.4 midpoint+1s)
eps4_sm1_hi = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                np.array([0.0, 7.35, smash_1s[2.0][1], smash_1s[2.5][1], smash_1s[3.0][1], smash_1s[3.5][1], smash_1s[4.0][1]]),
                                n0=0.166, m=MN_938, E_sat=-15.65)[0][-1]
# (2) SMASH-Bayes +/-2sigma upper edge (u=1..4; P(1.5)=9.10 from 2301.13253 Fig. 2.4)
eps4_sm2_hi = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                np.array([0.0, 9.10, smash_2s[2.0][1], smash_2s[2.5][1], smash_2s[3.0][1], smash_2s[3.5][1], smash_2s[4.0][1]]),
                                n0=0.166, m=MN_938, E_sat=-15.65)[0][-1]
# (3) UrQMD-15pt Anchor A & B upper edges: conservative physical first-law eps_4 at n0=0.160 fm^-3
#     (also print csqband.pdf-native eps_d[4.0] = 652.6 / 665.2 MeV/fm^3 for full transparency)
eps4_u15A_hi = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                 np.array([0.0, P_cmf_150_A, P_cmf_int_270, urqmd15_A[2.5][1], urqmd15_A[3.0][1], urqmd15_A[3.5][1], urqmd15_A[4.0][1]]),
                                 n0=0.160, m=MN_938, E_sat=-16.0)[0][-1]
eps4_u15B_hi = first_law_eps_cs2(np.array([1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]),
                                 np.array([0.0, 10.28, 32.43, urqmd15_B[2.5][1], urqmd15_B[3.0][1], urqmd15_B[3.5][1], urqmd15_B[4.0][1]]),
                                 n0=0.160, m=MN_938, E_sat=-16.0)[0][-1]
eps4_u15A_raw = urqmd_recons["A"]["15pt_hi"][1][4.0]
eps4_u15B_raw = urqmd_recons["B"]["15pt_hi"][1][4.0]

print("\n--- 5. First-Law eps_4 & Analytical Relativistic Causality Bounds (0 <= c_s^2 <= 1) at 4.5 and 5.0 n0 ---")
for lbl, P4_lo, P4_hi, eps4_hi in [
    ("v1+v2 overlap (DLL & SMASH 1s)",      smash_1s[4.0][0], smash_1s[4.0][1], eps4_sm1_hi),
    ("v1+v2 overlap (+JAM2; SMASH 1s)",     jam2_br[4.0][0],  smash_1s[4.0][1], eps4_sm1_hi),
    ("v1+v2 overlap (+JAM2; SMASH 2s)",     jam2_br[4.0][0],  smash_2s[4.0][1], eps4_sm2_hi),
    ("Causal MD envelope (DLL..JAM2-MH2)",  dll[4.0][0],      jam2_br[4.0][1],  eps4_mh2),
    ("Full union (UrQMD-15pt Anc A, n0=.16)", smash_2s[4.0][0], urqmd15_A[4.0][1], eps4_u15A_hi),
    ("Full union (UrQMD-15pt Anc B, n0=.16)", smash_2s[4.0][0], urqmd15_B[4.0][1], eps4_u15B_hi),
    ("Full union (Anc A, raw eps4=652.6)",  smash_2s[4.0][0], urqmd15_A[4.0][1], eps4_u15A_raw),
    ("Full union (Anc B, raw eps4=665.2)",  smash_2s[4.0][0], urqmd15_B[4.0][1], eps4_u15B_raw),
]:
    P45_hi = verify_causality_ode(P4_hi, eps4_hi, 1.0, 4.5)
    P50_hi = verify_causality_ode(P4_hi, eps4_hi, 1.0, 5.0)
    P50_conf = verify_causality_ode(P4_hi, eps4_hi, 1.0 / 3.0, 5.0)
    print(f"  {lbl:38s} | eps4_hi={eps4_hi:5.1f} | 4.0n0:[{P4_lo:5.1f},{P4_hi:5.1f}] "
          f"=> 4.5n0:[{P4_lo:5.1f},{P45_hi:5.1f}], 5.0n0:[{P4_lo:5.1f},{P50_hi:5.1f}] (c2=1/3 hi:{P50_conf:5.1f})")

print(f"\nALL ASSERTIONS PASSED in {time.perf_counter() - t_start:.2f} s.")
