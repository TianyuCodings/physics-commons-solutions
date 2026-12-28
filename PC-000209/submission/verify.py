#!/usr/bin/env python3
"""
Self-contained verification script for PC-000209 (PC-209: The hyperon puzzle in massive neutron stars).
Dependencies: Python 3 stdlib, numpy, scipy only. No network calls or external files required.

Reproduces and verifies every theorem, bound, forensic check, and numerical table in SOLUTION.md:
  1. Bikai Gao (2026), Phys. Rev. D 113, 083012 (arXiv:2602.12503):
     - Exact Gell-Mann-Nishijima beta-equilibrium error (Eqs. 47-49) and omega-gap error (Eqs. 55-56),
       reproducing published Figs. 5 & 6 and contrasting with true beta-equilibrium.
     - Hyperon-potential-independent causal TOV upper bounds (cs^2 = 1 and 1/3) and saturation-refit robustness.
     - Hyperon potential depths (Table VIII) and vector-coupling tension.
  2. General Scalar-Potential-Independent Parity-Doublet Obstruction Theorem:
     - Exact nucleon mass floor m_{N,+}^{min}(m_0), Hugenholtz-Van Hove vector ceiling V_{omega N}^{max}(m_0),
       and hard saturation cutoff m_0^{max} = 956.41 MeV.
     - Unconditional pointwise upper envelope P_env(eps; m_0) = sup_{u>=0} P_beta(eps; m_min, C_w^max, u)
       and TOV mass upper bounds M_max^{PDM,UB}(m_0), yielding critical m_0 cutoffs for 2.01 and 2.08 M_sun.
  3. Hao-Fu Zhu, Guo-Zhu Liu, Xufen Wu, Ye-Fei Yuan (2026), Phys. Rev. D 113, 043050 (arXiv:2602.07939)
     (and related hybrid DSE-RMFT works arXiv:2312.12289, arXiv:2612.02134):
     - Exact closed-form analytical thermodynamic inconsistency formula P_thermo - P_Eq47 verified to < 1e-8
       in SNM and < 1e-3 (grid finite-difference) in beta-equilibrium; true SNM saturation shift to 1.410 n_B0.
     - Secondary hyperon-sigma coupling bug in Eqs. (21)-(24).
     - Direct forensic proof of 173-347 MeV hyperon beta-equilibrium violation in published Figs. 2(b) & 5.
     - Faithful self-consistent solution of Eqs. (13)-(56) across L60/hL60, L80/hL80, L87.56/hL87.56 and variants,
       showing M_max, direct Urca (nDU and hDU) activation, and thermodynamic-pressure M_max drop.
"""

import time
import numpy as np
from scipy.optimize import root, brentq, minimize_scalar

# =============================================================================
# Physical Constants & Universal Helpers
# =============================================================================
HBARC = 197.3269804          # MeV fm
CONV_TOV = 1.323790e-6       # (G/c^4) * (1 MeV/fm^3 in J/m^3) * (10^3 m/km)^2
MSUN_KM = 1.476625038        # G M_sun / c^2 in km


def fermi_gas(mu, m):
    """Zero-temperature spin-1/2 Fermi gas: returns (n, n_s, eps, P) in MeV^3 / MeV^4."""
    if mu <= m:
        return 0.0, 0.0, 0.0, 0.0
    k = np.sqrt(mu * mu - m * m)
    n = k**3 / (3.0 * np.pi**2)
    lt = np.log((k + mu) / m)
    ns = (m / (2.0 * np.pi**2)) * (k * mu - m * m * lt)
    P = (1.0 / (24.0 * np.pi**2)) * (mu * k * (2.0 * k * k - 3.0 * m * m) + 3.0 * m**4 * lt)
    eps = mu * n - P
    return n, ns, eps, P


def build_analytic_crust(n0_mev3=0.16 * HBARC**3, m_nuc=939.0, m_e=0.511):
    """
    First-principles analytic low-density crust benchmark (zero hard-coded tables):
      - Outer crust (n_B <= 2.6e-4 fm^-3): degenerate relativistic e^- gas (Z/A = 26/56, Fe-56) + m_N n_B.
      - Inner crust (up to 0.5 n_0 = 0.08 fm^-3): free degenerate neutron Fermi gas.
    Because attractive nuclear interactions in the inner crust are omitted, P_free_n(0.5 n_0) = 1.15 MeV/fm^3
    is strictly stiffer than realistic SLy4/BPS crusts (~0.38 MeV/fm^3), providing a conservative upper bound
    for TOV upper-bound theorems while affecting M_max of ~2 M_sun stars by < 0.015 M_sun.
    """
    ec, pc = [], []
    n_drip_ratio = 2.6e-4 / (n0_mev3 / HBARC**3)
    for rn in np.geomspace(1e-9, n_drip_ratio, 40):
        nB = rn * n0_mev3
        ne = (26.0 / 56.0) * nB
        kFe = (3.0 * np.pi**2 * ne)**(1.0 / 3.0)
        _, _, ee, Pe = fermi_gas(np.sqrt(kFe**2 + m_e**2), m_e)
        ec.append((m_nuc * nB + ee) / HBARC**3)
        pc.append(Pe / HBARC**3)
    for rn in np.geomspace(n_drip_ratio * 1.05, 0.5, 50):
        nB = rn * n0_mev3
        kFn = (3.0 * np.pi**2 * nB)**(1.0 / 3.0)
        _, _, en, Pn = fermi_gas(np.sqrt(kFn**2 + m_nuc**2), m_nuc)
        if Pn / HBARC**3 > pc[-1]:
            ec.append(en / HBARC**3)
            pc.append(Pn / HBARC**3)
    return np.array(ec), np.array(pc)


CRUST_E, CRUST_P = build_analytic_crust()


def tov_star_rk4(Pc, p_arr, e_arr, dr=0.025):
    """Integrate TOV equations with 4th-order Runge-Kutta from r=1e-4 km to surface p=p_arr[0]."""
    p0 = p_arr[0]
    if Pc <= p0:
        return 0.0, 0.0
    r = 1e-4
    e0 = np.interp(Pc, p_arr, e_arr)
    m = (4.0 / 3.0) * np.pi * r**3 * e0 * CONV_TOV
    p = Pc

    def deriv(rv, pv, mv):
        if pv <= 0.0:
            return 0.0, 0.0
        ev = np.interp(pv, p_arr, e_arr)
        pg, eg = pv * CONV_TOV, ev * CONV_TOV
        den = rv * (rv - 2.0 * mv)
        if den <= 0.0:
            return 0.0, 0.0
        dp = -(eg + pg) * (mv + 4.0 * np.pi * rv**3 * pg) / (den * CONV_TOV)
        dm = 4.0 * np.pi * rv**2 * eg
        return dp, dm

    for _ in range(2500):
        dp1, dm1 = deriv(r, p, m)
        dp2, dm2 = deriv(r + 0.5 * dr, p + 0.5 * dr * dp1, m + 0.5 * dr * dm1)
        dp3, dm3 = deriv(r + 0.5 * dr, p + 0.5 * dr * dp2, m + 0.5 * dr * dm2)
        dp4, dm4 = deriv(r + dr, p + dr * dp3, m + dr * dm3)
        p_new = p + (dr / 6.0) * (dp1 + 2.0 * dp2 + 2.0 * dp3 + dp4)
        m_new = m + (dr / 6.0) * (dm1 + 2.0 * dm2 + 2.0 * dm3 + dm4)
        if p_new <= p0:
            frac = (p - p0) / (p - p_new) if p > p_new else 0.0
            return (m + frac * (m_new - m)) / MSUN_KM, r + frac * dr
        r += dr
        p = p_new
        m = m_new
    return 0.0, 0.0


def attach_crust_and_tov_max(eps_arr, P_arr, use_crust=True, p_min_core=0.30, dr=0.025):
    """Attach analytic crust smoothly below core and return (M_max [M_sun], R_max [km], Pc_max [MeV/fm^3])."""
    mask = (P_arr > p_min_core) & (eps_arr > 40.0)
    ec, pc = eps_arr[mask], P_arr[mask]
    if len(ec) < 4:
        return 0.0, 0.0, np.nan
    if use_crust:
        cm = (CRUST_E < ec[0] * 0.98) & (CRUST_P < pc[0] * 0.98)
        e = np.concatenate([CRUST_E[cm], ec])
        p = np.concatenate([CRUST_P[cm], pc])
    else:
        e, p = ec, pc
    Pcs = np.geomspace(max(p[0] * 5.0, 4.0), p[-1] * 0.999, 26)
    Ms = np.array([tov_star_rk4(Pc, p, e, dr=dr)[0] for Pc in Pcs])
    im = int(np.argmax(Ms))
    lo = Pcs[max(0, im - 1)]
    hi = Pcs[min(len(Pcs) - 1, im + 1)]
    res = minimize_scalar(
        lambda lnp: -tov_star_rk4(np.exp(lnp), p, e, dr=dr)[0],
        bounds=(np.log(lo), np.log(hi)),
        method="bounded",
        options={"xatol": 1e-3},
    )
    Pc_opt = float(np.exp(res.x))
    Mm, Rm = tov_star_rk4(Pc_opt, p, e, dr=dr)
    return float(Mm), float(Rm), Pc_opt


# =============================================================================
# PART 1 & 2: Bikai Gao (2026), Phys. Rev. D 113, 083012 (arXiv:2602.12503)
#             and General Scalar-Potential-Independent PDM Obstruction Theorem
# =============================================================================
GAO_FPI = 92.1
GAO_MPI = 140.0
GAO_MK = 494.0
GAO_FK = 110.0
GAO_MW = 783.0
GAO_MR = 776.0
GAO_MNP = 939.0
GAO_MNM = 1535.0
GAO_MLP = 1116.0
GAO_MSP = 1193.0
GAO_ME = 0.511
GAO_MMU = 105.658
GAO_N0 = 0.16 * HBARC**3

# Published Table VII parameters (arXiv:2602.12503v1, p. 13):
# (mu_bar^2/f_pi^2, lambda_4, lambda_6*f_pi^2, lambda_8*f_pi^4, g_wNN, g_rNN, lambda_wr)
GAO_TAB7 = {
    500: (75.17, 186.21, 157.36, 3.03, 7.74, 9.19, 0.07),
    600: (65.83, 167.85, 146.16, 2.89, 6.93, 9.22, 0.10),
    700: (51.28, 137.37, 125.89, 2.63, 6.05, 9.25, 0.16),
    800: (33.17,  97.92,  98.36, 2.24, 4.96, 9.29, 0.34),
    900: (12.23,  49.19,  61.79, 1.69, 3.23, 9.34, 1.74),
}

GAO_SP_NUC = [
    ("N", "+", +1, +0.5, 0, 1.0, "p"),
    ("N", "+",  0, -0.5, 0, 1.0, "n"),
    ("N", "-", +1, +0.5, 0, 1.0, "p*"),
    ("N", "-",  0, -0.5, 0, 1.0, "n*"),
]
GAO_SP_ALL = GAO_SP_NUC + [
    ("Lambda", "+",  0,  0.0, 1, 2.0 / 3.0, "L"),
    ("Lambda", "-",  0,  0.0, 1, 2.0 / 3.0, "L*"),
    ("Sigma",  "+", +1, +1.0, 1, 2.0 / 3.0, "S+"),
    ("Sigma",  "+",  0,  0.0, 1, 2.0 / 3.0, "S0"),
    ("Sigma",  "+", -1, -1.0, 1, 2.0 / 3.0, "S-"),
    ("Xi",     "+",  0, +0.5, 2, 1.0 / 3.0, "X0"),
    ("Xi",     "+", -1, -0.5, 2, 1.0 / 3.0, "X-"),
]


def gao_baryon_params(m0, ss0=127.0):
    s_sum = np.sqrt((GAO_MNM + GAO_MNP)**2 - 4.0 * m0**2) / GAO_FPI
    s_dif = (GAO_MNM - GAO_MNP) / GAO_FPI
    g1 = 0.5 * (s_sum + s_dif)
    g2 = 0.5 * (s_sum - s_dif)

    def mh(s, sg=1):
        return np.sqrt(m0**2 + (0.5 * (g1 + g2) * s)**2) - sg * 0.5 * (g1 - g2) * s

    m1 = GAO_MSP - mh(ss0, 1)
    m2 = 0.5 * (3.0 * (GAO_MLP - mh((4.0 * GAO_FPI - ss0) / 3.0, 1)) - m1)
    return g1, g2, m1, m2


def gao_baryon_masses(sig, m0, g1, g2, m1, m2, ss0=127.0):
    def mh(s, sg):
        return np.sqrt(m0**2 + (0.5 * (g1 + g2) * s)**2) - sg * 0.5 * (g1 - g2) * s

    def dmh(s, sg):
        return ((g1 + g2)**2 * s) / (2.0 * np.sqrt((g1 + g2)**2 * s**2 + 4.0 * m0**2)) - sg * 0.5 * (g1 - g2)

    sL = (4.0 * sig - ss0) / 3.0
    ms, dms = {}, {}
    for sg, tag in [(+1, "+"), (-1, "-")]:
        mN = mh(sig, sg)
        dmN = dmh(sig, sg)
        ms[("N", tag)] = mN
        dms[("N", tag)] = dmN
        ms[("Xi", tag)] = mN + m1 + m2
        dms[("Xi", tag)] = dmN
        ms[("Sigma", tag)] = mh(ss0, sg) + m1
        dms[("Sigma", tag)] = 0.0
        ms[("Lambda", tag)] = mh(sL, sg) + (m1 + 2.0 * m2) / 3.0
        dms[("Lambda", tag)] = dmh(sL, sg) * (4.0 / 3.0)
    return ms, dms


def gao_params_from_tab7(m0, ss0=127.0):
    mu2_r, l4, l6_r, l8_r, gw, gr, lwr = GAO_TAB7[m0]
    g1, g2, m1, m2 = gao_baryon_params(m0, ss0)
    return dict(
        m0=m0, ss0=ss0, g1=g1, g2=g2, m1=m1, m2=m2,
        mu2=mu2_r * GAO_FPI**2, l4=l4, l6=l6_r / GAO_FPI**2, l8=l8_r / GAO_FPI**4,
        gw=gw, gr=gr, lwr=lwr,
    )


def gao_fit_exact(m0, K0_t=240.0, S0_t=31.0, L0_t=70.0, ss0=127.9):
    g1, g2, m1, m2 = gao_baryon_params(m0, ss0)
    kF0 = (1.5 * np.pi**2 * GAO_N0)**(1.0 / 3.0)
    muB0 = GAO_MNP - 16.0
    cms = GAO_MK**2 * GAO_FK - 0.5 * GAO_MPI**2 * GAO_FPI

    def solve_iso(s):
        ms, dms = gao_baryon_masses(s, m0, g1, g2, m1, m2, ss0)
        mN, dmN = ms[("N", "+")], dms[("N", "+")]
        EF = np.sqrt(kF0**2 + mN**2)
        if EF >= muB0:
            return None
        gw = np.sqrt(GAO_MW**2 * (muB0 - EF) / GAO_N0)
        w = gw * GAO_N0 / GAO_MW**2
        _, ns1, _, P1 = fermi_gas(EF, mN)
        A = np.array([
            [-GAO_FPI, GAO_FPI**3, -GAO_FPI**5, 16.0 * GAO_FPI**7],
            [-0.5 * ss0, 0.5 * ss0**3, -0.5 * ss0**5, 8.0 * ss0**7],
            [-s, s**3, -s**5, 16.0 * s**7],
            [-0.5 * (s**2 - GAO_FPI**2), 0.25 * (s**4 - GAO_FPI**4),
             -(1.0 / 6.0) * (s**6 - GAO_FPI**6), 2.0 * (s**8 - GAO_FPI**8)],
        ])
        b = np.array([
            GAO_MPI**2 * GAO_FPI, cms,
            GAO_MPI**2 * GAO_FPI - 2.0 * ns1 * dmN,
            GAO_MPI**2 * GAO_FPI * (s - GAO_FPI) + 0.5 * GAO_MW**2 * w**2 + 2.0 * P1,
        ])
        mu2, l4, l6, l8 = np.linalg.solve(A, b)

        def snm_st(nB):
            kF = (1.5 * np.pi**2 * nB)**(1.0 / 3.0)

            def gap(sv):
                mm, dmm = gao_baryon_masses(sv, m0, g1, g2, m1, m2, ss0)
                ef = np.sqrt(kF**2 + mm[("N", "+")]**2)
                return (-mu2 * sv + l4 * sv**3 - l6 * sv**5 + 16.0 * l8 * sv**7
                        - GAO_MPI**2 * GAO_FPI + 2.0 * fermi_gas(ef, mm[("N", "+")])[1] * dmm[("N", "+")])

            sv = brentq(gap, 1.0, GAO_FPI)
            mm, _ = gao_baryon_masses(sv, m0, g1, g2, m1, m2, ss0)
            return sv, mm[("N", "+")], np.sqrt(kF**2 + mm[("N", "+")]**2), gw * nB / GAO_MW**2

        dn = 1e-4 * GAO_N0
        _, _, efp, wp = snm_st(GAO_N0 + dn)
        _, _, efm, wm = snm_st(GAO_N0 - dn)
        K0 = 9.0 * GAO_N0 * ((efp + gw * wp) - (efm + gw * wm)) / (2.0 * dn)
        return dict(s=s, mu2=mu2, l4=l4, l6=l6, l8=l8, gw=gw, K0=K0, snm_st=snm_st)

    prev, sol = None, None
    for sv in np.linspace(15.0, GAO_FPI - 0.5, 160):
        r = solve_iso(sv)
        if r is not None:
            if prev is not None and (prev["K0"] - K0_t) * (r["K0"] - K0_t) <= 0:
                sr = brentq(lambda x: solve_iso(x)["K0"] - K0_t, prev["s"], sv)
                sol = solve_iso(sr)
                break
            prev = r
    gw, snm_st = sol["gw"], sol["snm_st"]
    dn = 1e-4 * GAO_N0

    def SL(gr, lwr):
        def Sn(nB):
            kF = (1.5 * np.pi**2 * nB)**(1.0 / 3.0)
            _, _, ef, ww = snm_st(nB)
            return kF**2 / (6.0 * ef) + gr**2 * nB / (8.0 * (GAO_MR**2 + 2.0 * lwr * (gw * ww)**2 * gr**2))
        return Sn(GAO_N0), 3.0 * GAO_N0 * (Sn(GAO_N0 + dn) - Sn(GAO_N0 - dn)) / (2.0 * dn)

    gr, lwr = root(lambda x: [SL(x[0], x[1])[0] - S0_t, SL(x[0], x[1])[1] - L0_t], [9.2, 0.2]).x
    return dict(
        m0=m0, ss0=ss0, g1=g1, g2=g2, m1=m1, m2=m2,
        mu2=sol["mu2"], l4=sol["l4"], l6=sol["l6"], l8=sol["l8"],
        gw=gw, gr=gr, lwr=lwr,
    )


def solve_pdm_eos(p, include_hyperons=True, bug_gmn=False, bug_omega=False, include_stars=True, rn_grid=None):
    if rn_grid is None:
        rn_grid = np.concatenate([np.linspace(0.15, 1.0, 18), np.linspace(1.05, 8.0, 140)])
    species = GAO_SP_ALL if include_hyperons else GAO_SP_NUC
    if not include_stars:
        species = [s for s in species if s[1] == "+"]
    m0, ss0, g1, g2, m1, m2 = p["m0"], p["ss0"], p["g1"], p["g2"], p["m1"], p["m2"]
    mu2, l4, l6, l8, gw, gr, lwr = p["mu2"], p["l4"], p["l6"], p["l8"], p["gw"], p["gr"], p["lwr"]

    def Vsig(s):
        return -0.5 * mu2 * s**2 + 0.25 * l4 * s**4 - (1.0 / 6.0) * l6 * s**6 + 2.0 * l8 * s**8 - GAO_MPI**2 * GAO_FPI * s

    s_vac = brentq(lambda s: -mu2 * s + l4 * s**3 - l6 * s**5 + 16.0 * l8 * s**7 - GAO_MPI**2 * GAO_FPI,
                   GAO_FPI * 0.90, GAO_FPI * 1.10)
    V0 = Vsig(s_vac)
    xg = np.array([s_vac * 0.97, 945.0, -25.0, 2.5, -0.4])
    rows, onsets = [], {}
    for rn in rn_grid:
        nB = rn * GAO_N0

        def res(x):
            sig, muB, muQ, w, r = x
            if sig < 0.2 or sig > GAO_FPI * 1.2:
                return np.array([1e7] * 5)
            ms, dms = gao_baryon_masses(sig, m0, g1, g2, m1, m2, ss0)
            nB_s = nQ_s = nw_s = nI_s = ds_s = 0.0
            for fam, tag, Q, I3, S_abs, xw, nm in species:
                Q_eff = (Q + 0.5 * S_abs) if bug_gmn else Q
                mu_hat = muB + Q_eff * muQ - xw * gw * w - I3 * gr * r
                ni, nsi, _, _ = fermi_gas(mu_hat, ms[(fam, tag)])
                nB_s += ni
                nQ_s += Q * ni
                nw_s += (1.0 if bug_omega else xw) * ni
                nI_s += I3 * ni
                ds_s += nsi * dms[(fam, tag)]
            ne, _, _, _ = fermi_gas(-muQ, GAO_ME)
            nmu, _, _, _ = fermi_gas(-muQ, GAO_MMU)
            f1 = -mu2 * sig + l4 * sig**3 - l6 * sig**5 + 16.0 * l8 * sig**7 - GAO_MPI**2 * GAO_FPI + ds_s
            return np.array([
                f1 / 1e6,
                (nB_s - nB) / GAO_N0,
                (nQ_s - ne - nmu) / GAO_N0,
                (-GAO_MW**2 * w + gw * nw_s - 2.0 * lwr * gw**2 * gr**2 * w * r**2) / GAO_MW**2,
                (-GAO_MR**2 * r + gr * nI_s - 2.0 * lwr * gw**2 * gr**2 * w**2 * r) / GAO_MR**2,
            ])

        sol = root(res, xg, tol=1e-11)
        if np.max(np.abs(res(sol.x))) > 1e-6:
            sol = root(res, xg, method="lm", tol=1e-11)
        if np.max(np.abs(res(sol.x))) > 1e-5:
            break
        xg = sol.x
        sig, muB, muQ, w, r = xg
        ms, _ = gao_baryon_masses(sig, m0, g1, g2, m1, m2, ss0)
        ek = Pk = 0.0
        fracs = {}
        for fam, tag, Q, I3, S_abs, xw, nm in species:
            Q_eff = (Q + 0.5 * S_abs) if bug_gmn else Q
            mu_hat = muB + Q_eff * muQ - xw * gw * w - I3 * gr * r
            ni, _, ei, Pi = fermi_gas(mu_hat, ms[(fam, tag)])
            ek += ei
            Pk += Pi
            fracs[nm] = ni / nB
            if ni > 0 and nm not in onsets and nm not in ("p", "n"):
                onsets[nm] = round(float(rn), 2)
        ne, _, ee, Pe = fermi_gas(-muQ, GAO_ME)
        nmu, _, emu, Pmu = fermi_gas(-muQ, GAO_MMU)
        fracs["e"] = ne / nB
        fracs["mu"] = nmu / nB
        P_tot = -(Vsig(sig) - V0) + 0.5 * GAO_MW**2 * w**2 + 0.5 * GAO_MR**2 * r**2 + lwr * (gw * w)**2 * (gr * r)**2 + Pk + Pe + Pmu
        e_tot =  (Vsig(sig) - V0) + 0.5 * GAO_MW**2 * w**2 + 0.5 * GAO_MR**2 * r**2 + 3.0 * lwr * (gw * w)**2 * (gr * r)**2 + ek + ee + emu
        euler_err = (e_tot + P_tot - muB * nB) / (muB * nB)
        rows.append(dict(rn=float(rn), eps=float(e_tot / HBARC**3), P=float(P_tot / HBARC**3),
                         muB=float(muB), muQ=float(muQ), sig=float(sig), err=float(euler_err), fracs=fracs))
    return rows, onsets


def maxwell_high_density(eps, P, muB, rn):
    """Apply Maxwell construction only above sub-saturation liquid-gas region (keep stable core from P > 0.30)."""
    # Find first index above sub-saturation where P > 0.25 and dP/dn > 0
    dp_all = np.diff(P)
    i0 = 0
    for i in range(len(P) - 2):
        if rn[i] >= 0.40 and P[i] > 0.25 and dp_all[i] > 0:
            i0 = i
            break
    e, p, m = eps[i0:], P[i0:], muB[i0:]
    dp = np.diff(p)
    if np.all(dp > 0):
        return e, p, False
    idx_drop = int(np.where(dp <= 0)[0][0])
    j_min = idx_drop + 1 + int(np.argmin(p[idx_drop + 1:]))
    if j_min >= len(p) - 2 or np.max(p[j_min:]) <= p[idx_drop]:
        return e[:idx_drop + 1], p[:idx_drop + 1], True
    m1, P1, e1 = m[:idx_drop + 1], p[:idx_drop + 1], e[:idx_drop + 1]
    m2, P2, e2 = m[j_min:], p[j_min:], e[j_min:]
    inc2 = [0]
    for k in range(1, len(m2)):
        if m2[k] > m2[inc2[-1]] and P2[k] > P2[inc2[-1]]:
            inc2.append(k)
    m2, P2, e2 = m2[inc2], P2[inc2], e2[inc2]
    lo, hi = max(m1[0], m2[0]), min(m1[-1], m2[-1])
    if lo >= hi:
        return e1, P1, True
    f = lambda mu: np.interp(mu, m1, P1) - np.interp(mu, m2, P2)
    if f(lo) * f(hi) > 0:
        return e1, P1, True
    mu_eq = brentq(f, lo, hi)
    P_eq = float(np.interp(mu_eq, m1, P1))
    e_lo = float(np.interp(mu_eq, m1, e1))
    e_hi = float(np.interp(mu_eq, m2, e2))
    k1 = np.where(P1 < P_eq)[0]
    k2 = np.where(P2 > P_eq)[0]
    return np.concatenate([e1[k1], [e_lo, e_hi], e2[k2]]), np.concatenate([P1[k1], [P_eq, P_eq + 1e-6], P2[k2]]), True


def causal_ub_gao(eps_c, P_c, rn_c, n_tr, cs2_hi=1.0, use_crust=True):
    # Keep core above sub-saturation liquid-gas region
    dp_all = np.diff(P_c)
    i0 = 0
    for i in range(len(P_c) - 2):
        if rn_c[i] >= 0.40 and P_c[i] > 0.25 and dp_all[i] > 0:
            i0 = i
            break
    e_h, p_h, r_h = eps_c[i0:], P_c[i0:], rn_c[i0:]
    dp = np.diff(p_h)
    if np.any(dp <= 0):
        idx_u = int(np.where(dp <= 0)[0][0])
        if r_h[idx_u] < n_tr:
            return np.nan
    if n_tr > r_h[-1]:
        return np.nan
    idx = int(np.searchsorted(r_h, n_tr))
    e_tr = float(np.interp(n_tr, r_h, e_h))
    p_tr = float(np.interp(n_tr, r_h, p_h))
    p_hi = np.geomspace(p_tr * 1.0005, 5000.0, 120)
    e_hi = e_tr + (p_hi - p_tr) / cs2_hi
    e_all = np.concatenate([e_h[:idx], [e_tr], e_hi])
    p_all = np.concatenate([p_h[:idx], [p_tr], p_hi])
    return attach_crust_and_tov_max(e_all, p_all, use_crust=use_crust)[0]


def pdm_m_min(m0):
    return 2.0 * m0 * np.sqrt((GAO_MNP * GAO_MNM - m0**2) / ((GAO_MNP + GAO_MNM)**2 - 4.0 * m0**2))


def mu_lep_gao(nQ):
    if nQ <= 0.0:
        return GAO_ME
    hi = (3.0 * np.pi**2 * nQ)**(1.0 / 3.0) + GAO_MMU + 1.0
    return brentq(lambda mu: fermi_gas(mu, GAO_ME)[0] + fermi_gas(mu, GAO_MMU)[0] - nQ, GAO_ME, hi)


def eos_beta_const_u(mN, Cw, u, rns):
    es, Ps = [], []
    for rn in rns:
        nB = rn * GAO_N0

        def eq(xp):
            np1, nn1 = xp * nB, (1.0 - xp) * nB
            kFp = (3.0 * np.pi**2 * np1)**(1.0 / 3.0)
            kFn = (3.0 * np.pi**2 * nn1)**(1.0 / 3.0)
            return np.sqrt(kFn**2 + mN**2) - np.sqrt(kFp**2 + mN**2) + 0.5 * u * nB * (1.0 - 2.0 * xp) - mu_lep_gao(np1)

        if eq(0.0) <= 0.0:
            xp = 0.0
        elif eq(0.499999) >= 0.0:
            xp = 0.499999
        else:
            xp = brentq(eq, 0.0, 0.499999)
        np1, nn1 = xp * nB, (1.0 - xp) * nB
        EFp = np.sqrt((3.0 * np.pi**2 * np1)**(2.0 / 3.0) + mN**2)
        EFn = np.sqrt((3.0 * np.pi**2 * nn1)**(2.0 / 3.0) + mN**2)
        mue = mu_lep_gao(np1)
        _, _, ep, Pp = fermi_gas(EFp, mN)
        _, _, en, Pn = fermi_gas(EFn, mN)
        _, _, ee, Pe = fermi_gas(mue, GAO_ME)
        _, _, emu, Pmu = fermi_gas(mue, GAO_MMU)
        nI = 0.5 * (np1 - nn1)
        ev = 0.5 * Cw * nB**2 + 0.5 * u * nI**2
        es.append((ep + en + ee + emu + ev) / HBARC**3)
        Ps.append((Pp + Pn + Pe + Pmu + ev) / HBARC**3)
    return np.array(es), np.array(Ps)


def compute_pdm_envelope(m0, e_grid, rns, u_grid):
    kF0 = (1.5 * np.pi**2 * GAO_N0)**(1.0 / 3.0)
    m_min = pdm_m_min(m0)
    Vw_max = (GAO_MNP - 16.0) - np.sqrt(kF0**2 + m_min**2)
    Cw_max = Vw_max / GAO_N0
    P_env = np.zeros_like(e_grid)
    for u in u_grid:
        es, Ps = eos_beta_const_u(m_min, Cw_max, u, rns)
        P_env = np.maximum(P_env, np.interp(e_grid, es, Ps))
    return m_min, Vw_max, Cw_max, P_env


def pdm_ub_tov_mass(m0, e_grid, rns, u_grid, match_at_n0=False, P_n0_max=3.8):
    m_min, Vw_max, Cw_max, P_env = compute_pdm_envelope(m0, e_grid, rns, u_grid)
    if not match_at_n0:
        e_all = np.concatenate([CRUST_E, e_grid[1:]])
        P_all = np.concatenate([CRUST_P, P_env[1:]])
        i0 = len(CRUST_E)
    else:
        mhi = e_grid > 150.0
        e_all = np.concatenate([CRUST_E, [150.0], e_grid[mhi]])
        P_all = np.concatenate([CRUST_P, [P_n0_max], P_env[mhi]])
        i0 = len(CRUST_E) + 1
    for i in range(i0, len(P_all)):
        P_all[i] = min(P_all[i], P_all[i - 1] + (e_all[i] - e_all[i - 1]))
    # Already has full crust from 1e-9 n0 -> call tov directly
    Pcs = np.geomspace(5.0, P_all[-1] * 0.999, 24)
    Ms = [tov_star_rk4(Pc, P_all, e_all, dr=0.025)[0] for Pc in Pcs]
    im = int(np.argmax(Ms))
    lo, hi = Pcs[max(0, im - 1)], Pcs[min(len(Pcs) - 1, im + 1)]
    res = minimize_scalar(
        lambda lnp: -tov_star_rk4(np.exp(lnp), P_all, e_all, dr=0.025)[0],
        bounds=(np.log(lo), np.log(hi)),
        method="bounded",
        options={"xatol": 1e-3},
    )
    Mm, Rm = tov_star_rk4(float(np.exp(res.x)), P_all, e_all, dr=0.025)
    return float(Mm), float(Rm), m_min, Vw_max, P_env


# =============================================================================
# PART 3: Zhu, Liu, Wu, Yuan (2026), Phys. Rev. D 113, 043050 (arXiv:2602.07939)
# =============================================================================
ZHU_MN, ZHU_ML, ZHU_MS, ZHU_MX = 939.0, 1116.0, 1193.0, 1318.0
ZHU_ME, ZHU_MMU = 0.511, 105.7
ZHU_GSN, ZHU_GWN, ZHU_GRN = 17.5758, 11.3153, 6.5393
ZHU_MS_STAR, ZHU_MW, ZHU_MR = 1.9355 * 550.0, 783.0, 763.0
ZHU_LC, ZHU_OC = 1.6011, 1000.0
ZHU_NB0_FM3 = 0.1597
ZHU_NB0 = ZHU_NB0_FM3 * HBARC**3

ZHU_SP_NUC = [
    ("n", ZHU_MN,  0, -0.5, 1.0,    1.0,       1.0),
    ("p", ZHU_MN, +1, +0.5, 1.0,    1.0,       1.0),
]
ZHU_SP_HYP = ZHU_SP_NUC + [
    ("L",  ZHU_ML,  0,  0.0, 0.5969, 2.0 / 3.0, 1.0),
    ("X-", ZHU_MX, -1, -0.5, 0.3105, 1.0 / 3.0, 1.0),
    ("S-", ZHU_MS, -1, -1.0, 0.4223, 2.0 / 3.0, 1.0),
]


def solve_dse_zhu(kF, mB, gs, gw, gr, I3, Nw=16, Nq=12, return_zero_val=False):
    """Solve coupled Euclidean-rotated DSE Eqs. (13)-(15) of arXiv:2602.07939v2."""
    if kF < 1e-6:
        return (1.0, 1.0, 1.0, 1.0) if return_zero_val else (1.0, 1.0, 1.0)
    wn, ww = np.polynomial.legendre.leggauss(Nw)
    wp = 0.5 * ZHU_OC * (wn + 1.0)
    wt = 0.5 * ZHU_OC * ww
    qn, qw = np.polynomial.legendre.leggauss(Nq)
    qa = 0.5 * ZHU_LC * kF * (qn + 1.0)
    qt = 0.5 * ZHU_LC * kF * qw
    e = wp[:, None, None]
    w = wp[None, :, None]
    q = qa[None, None, :]
    b = 2.0 * q * kF

    def ang(dm2, m2):
        a = dm2 + q**2 + kF**2 + m2
        r = b / a
        I0 = (1.0 / b) * np.log((1.0 + r) / (1.0 - r))
        I1 = (a / b) * I0 - 2.0 / b
        return I0, I1

    I0s_m, I1s_m = ang((w - e)**2, ZHU_MS_STAR**2)
    I0s_p, I1s_p = ang((w + e)**2, ZHU_MS_STAR**2)
    I0w_m, I1w_m = ang((w - e)**2, ZHU_MW**2)
    I0w_p, I1w_p = ang((w + e)**2, ZHU_MW**2)
    I0r_m, I1r_m = ang((w - e)**2, ZHU_MR**2)
    I0r_p, I1r_p = ang((w + e)**2, ZHU_MR**2)
    g2r = (gr * I3)**2
    K02_m = gs**2 * I0s_m - gw**2 * I0w_m - g2r * I0r_m
    K02_p = gs**2 * I0s_p - gw**2 * I0w_p - g2r * I0r_p
    K1_m = gs**2 * I1s_m + gw**2 * I1w_m + g2r * I1r_m
    K1_p = gs**2 * I1s_p + gw**2 * I1w_p + g2r * I1r_p
    pref = (qa**2 * qt) / (8.0 * np.pi**3)
    M0 = (K02_m - K02_p) * (pref[None, None, :] * wt[None, :, None]) / wp[:, None, None]
    M1 = (K1_m + K1_p) * (pref[None, None, :] * wt[None, :, None]) * (qa[None, None, :] / kF)
    M2 = (K02_m + K02_p) * (pref[None, None, :] * wt[None, :, None])
    A0 = np.ones(Nw)
    A1 = np.ones(Nw)
    A2 = np.ones(Nw)
    for _ in range(120):
        D = A0[:, None]**2 * wp[:, None]**2 + A1[:, None]**2 * qa[None, :]**2 + A2[:, None]**2 * mB**2
        invD = 1.0 / D
        nA0 = 1.0 + np.einsum("ewq,wq->e", M0, (A0 * wp)[:, None] * invD)
        nA1 = 1.0 + np.einsum("ewq,wq->e", M1, A1[:, None] * invD)
        nA2 = 1.0 - np.einsum("ewq,wq->e", M2, A2[:, None] * invD)
        if max(np.max(np.abs(nA0 - A0)), np.max(np.abs(nA1 - A1)), np.max(np.abs(nA2 - A2))) < 1e-11:
            A0, A1, A2 = nA0, nA1, nA2
            break
        A0, A1, A2 = nA0, nA1, nA2
    b0 = float(np.sum(A0 * wt) / ZHU_OC)
    b1 = float(np.sum(A1 * wt) / ZHU_OC)
    b2 = float(np.sum(A2 * wt) / ZHU_OC)
    if return_zero_val:
        # Evaluate A2(eps=0) directly from converged A0, A1, A2 on quadrature grid:
        I0s0, _ = ang(wp[None, :, None]**2, ZHU_MS_STAR**2)
        I0w0, _ = ang(wp[None, :, None]**2, ZHU_MW**2)
        I0r0, _ = ang(wp[None, :, None]**2, ZHU_MR**2)
        K02_0 = gs**2 * I0s0[0] - gw**2 * I0w0[0] - g2r * I0r0[0]
        D = A0[:, None]**2 * wp[:, None]**2 + A1[:, None]**2 * qa[None, :]**2 + A2[:, None]**2 * mB**2
        A2_0 = float(1.0 - 2.0 * np.sum(K02_0 * (pref[None, :] * wt[:, None]) * A2[:, None] / D))
        return b0, b1, b2, A2_0
    return b0, b1, b2


def zhu_kin(kF, ms, b0, b1):
    """Exact closed-form integrals of Eqs. (29), (42), (46), (47) of arXiv:2602.07939v2."""
    if kF <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    v = b1 / b0
    nb = kF**3 / (3.0 * np.pi**2 * b0)
    ms = max(ms, 1e-6)
    x = v * kF / ms
    sq = np.sqrt(1.0 + x * x)
    ash = np.arcsinh(x)
    ns = (1.0 / np.pi**2) * (ms / b0) * (ms**2 / v**3) * 0.5 * (x * sq - ash)
    ek = (1.0 / np.pi**2) * (ms**4 / v**3) * 0.125 * (x * (1.0 + 2.0 * x * x) * sq - ash)
    Pk = (1.0 / (3.0 * np.pi**2)) * (ms**4 / v**3) * 0.125 * (x * (2.0 * x * x - 3.0) * sq + 3.0 * ash)
    return nb, ns, ek, Pk


def zhu_snm_point(r, Nw=24, Nq=18):
    """Exact SNM state (n_p^* = n_n^* = r n_B0 / 2, a_rho = 0) for arXiv:2602.07939v2."""
    nF = r * ZHU_NB0
    b0 = 1.0
    for _ in range(15):
        kF = (1.5 * np.pi**2 * b0 * nF)**(1.0 / 3.0)
        b0, b1, b2 = solve_dse_zhu(kF, ZHU_MN, ZHU_GSN, ZHU_GWN, ZHU_GRN, 0.5, Nw=Nw, Nq=Nq)
    # Solve sigma self-consistently: sigma = (g_sN / m_s*^2) * 2 * ns_1
    def f_sig(sig):
        ms = (b2 * ZHU_MN - ZHU_GSN * sig) / b0
        _, ns1, _, _ = zhu_kin(kF, ms, b0, b1)
        return sig - (ZHU_GSN / ZHU_MS_STAR**2) * (2.0 * ns1)

    sig = brentq(f_sig, 0.0, (b2 * ZHU_MN - 1.0) / ZHU_GSN)
    ms = (b2 * ZHU_MN - ZHU_GSN * sig) / b0
    nb1, ns1, ek1, Pk1 = zhu_kin(kF, ms, b0, b1)
    w0 = ZHU_GWN * nF / ZHU_MW**2
    eps = 2.0 * ek1 + 0.5 * ZHU_MS_STAR**2 * sig**2 + 0.5 * ZHU_MW**2 * w0**2
    P47 = 2.0 * Pk1 - 0.5 * ZHU_MS_STAR**2 * sig**2 + 0.5 * ZHU_MW**2 * w0**2
    return dict(r=r, nF=nF, kF=kF, b0=b0, b1=b1, b2=b2, sig=sig, ms=ms,
                ns=2.0 * ns1, Pk=2.0 * Pk1, eps=eps, P47=P47, w0=w0)


def solve_zhu_beta_eos(a_rho, species, mode="zhu", use_dse=True, r_grid=None):
    """Faithful self-consistent solver for Eqs. (13)-(56) of arXiv:2602.07939v2."""
    if r_grid is None:
        r_grid = np.concatenate([np.linspace(0.30, 1.0, 15), np.linspace(1.10, 7.0, 60)])
    A_prev = [(1.0, 1.0, 1.0)] * len(species)
    xg = np.array([15.0, 10.0, -1.0, 960.0, 50.0])
    out = []
    for r in r_grid:
        nF = r * ZHU_NB0
        gr_e = ZHU_GRN * np.exp(-a_rho * (r - 1.0))
        A = list(A_prev)
        max_iter = 10 if use_dse else 1
        for _ in range(max_iter):
            def res(x):
                sig, w0, r0, mun, mue = x
                SR = -(a_rho / ZHU_NB0) * ZHU_MR**2 * r0**2
                nB_s = nQ_s = s_r = w_r = r_r = 0.0
                for idx, (nm, mB, q, I3, xs, xw, xr) in enumerate(species):
                    b0, b1, b2 = A[idx]
                    gsB, gwB, grB = xs * ZHU_GSN, xw * ZHU_GWN, xr * gr_e
                    ms = (b2 * mB - gsB * sig) / b0
                    muB = mun - q * mue
                    if mode == "zhu":
                        EF = muB - gwB * w0 - grB * I3 * r0 - SR
                    elif mode == "zhu_const_grho":
                        EF = muB - gwB * w0 - (xr * ZHU_GRN) * I3 * r0 - SR
                    elif mode == "thermo_mu":
                        EF = (muB - gwB * w0 - grB * I3 * r0 - SR) / b0
                    kF = (b0 / b1) * np.sqrt(EF**2 - ms**2) if EF > abs(ms) else 0.0
                    nb, nsb, _, _ = zhu_kin(kF, ms, b0, b1)
                    nB_s += nb
                    nQ_s += q * nb
                    s_r += (gsB / ZHU_MS_STAR**2) * nsb
                    w_r += (gwB / ZHU_MW**2) * nb
                    r_r += (grB / ZHU_MR**2) * I3 * nb
                ne = fermi_gas(mue, ZHU_ME)[0]
                nmu = fermi_gas(mue, ZHU_MMU)[0]
                return np.array([(sig - s_r) / 20.0, (w0 - w_r) / 20.0, (r0 - r_r) / 5.0,
                                 (nB_s - nF) / ZHU_NB0, (nQ_s - ne - nmu) / ZHU_NB0])

            sol = root(res, xg, tol=1e-11)
            if np.max(np.abs(res(sol.x))) > 1e-6:
                sol = root(res, xg, method="lm", tol=1e-11)
            xg = sol.x
            if not use_dse:
                break
            sig, w0, r0, mun, mue = xg
            SR = -(a_rho / ZHU_NB0) * ZHU_MR**2 * r0**2
            nA = []
            md = 0.0
            for idx, (nm, mB, q, I3, xs, xw, xr) in enumerate(species):
                b0, b1, b2 = A[idx]
                gsB, gwB, grB = xs * ZHU_GSN, xw * ZHU_GWN, xr * gr_e
                ms = (b2 * mB - gsB * sig) / b0
                muB = mun - q * mue
                if mode == "zhu":
                    EF = muB - gwB * w0 - grB * I3 * r0 - SR
                elif mode == "zhu_const_grho":
                    EF = muB - gwB * w0 - (xr * ZHU_GRN) * I3 * r0 - SR
                elif mode == "thermo_mu":
                    EF = (muB - gwB * w0 - grB * I3 * r0 - SR) / b0
                kF = (b0 / b1) * np.sqrt(EF**2 - ms**2) if EF > abs(ms) else 0.0
                nb0, nb1, nb2 = solve_dse_zhu(kF, mB, gsB, gwB, grB, I3, Nw=14, Nq=10)
                md = max(md, abs(nb0 - b0), abs(nb1 - b1), abs(nb2 - b2))
                nA.append((nb0, nb1, nb2))
            A = nA
            if md < 1e-6:
                break
        A_prev = list(A)
        sig, w0, r0, mun, mue = xg
        SR = -(a_rho / ZHU_NB0) * ZHU_MR**2 * r0**2
        ek = Pk = 0.0
        sp_data = {}
        for idx, (nm, mB, q, I3, xs, xw, xr) in enumerate(species):
            b0, b1, b2 = A[idx]
            gsB, gwB, grB = xs * ZHU_GSN, xw * ZHU_GWN, xr * gr_e
            ms = (b2 * mB - gsB * sig) / b0
            muB = mun - q * mue
            if mode == "zhu":
                EF = muB - gwB * w0 - grB * I3 * r0 - SR
            elif mode == "zhu_const_grho":
                EF = muB - gwB * w0 - (xr * ZHU_GRN) * I3 * r0 - SR
            elif mode == "thermo_mu":
                EF = (muB - gwB * w0 - grB * I3 * r0 - SR) / b0
            kF = (b0 / b1) * np.sqrt(EF**2 - ms**2) if EF > abs(ms) else 0.0
            nb, nsb, ebi, Pbi = zhu_kin(kF, ms, b0, b1)
            ek += ebi
            Pk += Pbi
            sp_data[nm] = dict(nb=nb, nsb=nsb, Pk=Pbi, b0=b0, b1=b1, b2=b2,
                               EF=EF, kF=kF, Y=nb / nF, mB=mB)
        ne, _, ee, Pe = fermi_gas(mue, ZHU_ME)
        nmu, _, emu, Pmu = fermi_gas(mue, ZHU_MMU)
        kFe = (3.0 * np.pi**2 * ne)**(1.0 / 3.0) if ne > 0 else 0.0
        nDU_ok = (sp_data["p"]["kF"] + kFe >= sp_data["n"]["kF"])
        hDU_L_ok = ("L" in sp_data and sp_data["L"]["Y"] > 1e-4 and
                    sp_data["p"]["kF"] + kFe >= sp_data["L"]["kF"])
        eps = ek + 0.5 * ZHU_MS_STAR**2 * sig**2 + 0.5 * ZHU_MW**2 * w0**2 + 0.5 * ZHU_MR**2 * r0**2 + ee + emu
        P47 = Pk - 0.5 * ZHU_MS_STAR**2 * sig**2 + 0.5 * ZHU_MW**2 * w0**2 + 0.5 * ZHU_MR**2 * r0**2 + Pe + Pmu + nF * SR
        out.append(dict(r=float(r), nF=float(nF), eps=float(eps / HBARC**3), P47=float(P47 / HBARC**3),
                        sp=sp_data, Ye=ne / nF, Ymu=nmu / nF, nDU=nDU_ok, hDU_L=hDU_L_ok))
    ns = np.array([x["nF"] for x in out])
    es = np.array([x["eps"] for x in out])
    Pth = ns**2 * np.gradient(es / ns, ns, edge_order=2)
    for i in range(len(out)):
        out[i]["Pth"] = float(Pth[i])
    return out


# =============================================================================
# Main Verification Driver
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 88)
    print("PC-000209 (PC-209) COMPLETE ANALYTICAL & NUMERICAL VERIFICATION SUITE")
    print("=" * 88)

    # -------------------------------------------------------------------------
    # SECTION 1: Bikai Gao (2026), Phys. Rev. D 113, 083012 (arXiv:2602.12503)
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] Bikai Gao (2026), arXiv:2602.12503 — Beta-Eq, Omega-Gap & Causal TOV Audit")
    print("-" * 88)
    gao_results = {}
    gao_nuc_eos = {}
    for m0 in [500, 600, 700, 800, 900]:
        p = gao_params_from_tab7(m0, ss0=127.0)
        rows_bug, on_bug = solve_pdm_eos(p, include_hyperons=True, bug_gmn=True, bug_omega=True, include_stars=False)
        rows_tru, on_tru = solve_pdm_eos(p, include_hyperons=True, bug_gmn=False, bug_omega=False, include_stars=True)
        rows_nuc, on_nuc = solve_pdm_eos(p, include_hyperons=False, bug_gmn=False, bug_omega=False, include_stars=True)
        eN = np.array([r["eps"] for r in rows_nuc])
        PN = np.array([r["P"] for r in rows_nuc])
        mN_a = np.array([r["muB"] for r in rows_nuc])
        rnN = np.array([r["rn"] for r in rows_nuc])
        gao_nuc_eos[m0] = (eN, PN, rnN)

        eN_m, PN_m, had_pt = maxwell_high_density(eN, PN, mN_a, rnN)
        MmN_cr, _, _ = attach_crust_and_tov_max(eN_m, PN_m, use_crust=True)
        MmN_nc, _, _ = attach_crust_and_tov_max(eN_m, PN_m, use_crust=False)

        eY = np.array([r["eps"] for r in rows_tru])
        PY = np.array([r["P"] for r in rows_tru])
        mY_a = np.array([r["muB"] for r in rows_tru])
        rnY = np.array([r["rn"] for r in rows_tru])
        eY_m, PY_m, _ = maxwell_high_density(eY, PY, mY_a, rnY)
        MmY_cr, _, _ = attach_crust_and_tov_max(eY_m, PY_m, use_crust=True)

        c1 = [causal_ub_gao(eN, PN, rnN, nt, 1.0, use_crust=True) for nt in [2.0, 3.0, 4.0, 5.0]]
        c3 = [causal_ub_gao(eN, PN, rnN, nt, 1.0 / 3.0, use_crust=True) for nt in [2.0, 3.0, 4.0, 5.0]]

        def find_ntr_max(M_targ, cs2_h):
            hi_rn = min(rnN[-1], 6.0)
            mhi = rnN >= 1.0
            dp = np.diff(PN[mhi])
            if np.any(dp <= 0):
                hi_rn = min(hi_rn, float(rnN[mhi][np.where(dp <= 0)[0][0]]) - 0.02)
            f = lambda nt: causal_ub_gao(eN, PN, rnN, nt, cs2_h, use_crust=True) - M_targ
            if f(1.2) < 0:
                return np.nan
            if f(hi_rn) > 0:
                return hi_rn
            return float(brentq(f, 1.2, hi_rn, xtol=2e-3))

        nt201_1, nt208_1 = find_ntr_max(2.01, 1.0), find_ntr_max(2.08, 1.0)
        nt201_3, nt208_3 = find_ntr_max(2.01, 1.0 / 3.0), find_ntr_max(2.08, 1.0 / 3.0)
        max_eu_tru = max(abs(r["err"]) for r in rows_tru)
        max_eu_bug = max(abs(r["err"]) for r in rows_bug)
        gao_results[m0] = dict(
            on_bug=on_bug, on_tru=on_tru, MmN=MmN_cr, MmN_nc=MmN_nc, MmY=MmY_cr,
            c1=c1, c3=c3, nt201_1=nt201_1, nt208_1=nt208_1, nt201_3=nt201_3, nt208_3=nt208_3,
            eu_tru=max_eu_tru, eu_bug=max_eu_bug,
        )
        print(f"m0={m0} MeV: BUG onsets={on_bug} | TRUE onsets={on_tru}")
        print(f"   NUC Mmax={MmN_cr:.3f} (no-crust:{MmN_nc:.3f}) Msun, TRUE-HYP Mmax={MmY_cr:.3f} Msun | Euler err: true={max_eu_tru:.1e}, bug={max_eu_bug:.2e}")
        print(f"   Causal UB (cs2=1)   @(2,3,4,5 n0): {[round(x,3) if not np.isnan(x) else None for x in c1]} | n_tr^max(2.01,2.08)=({nt201_1:.2f},{nt208_1:.2f}) n0")
        print(f"   Causal UB (cs2=1/3) @(2,3,4,5 n0): {[round(x,3) if not np.isnan(x) else None for x in c3]} | n_tr^max(2.01,2.08)=({nt201_3:.2f},{nt208_3:.2f}) n0")
        if m0 == 600:
            # Verify Fig. 5 exact forensic markers at m0=600:
            r485 = [r for r in rows_bug if abs(r["rn"] - 4.85) < 0.03][0]
            r535 = [r for r in rows_bug if abs(r["rn"] - 5.35) < 0.03][0]
            print(f"   [Fig. 5 forensic @m0=600 BUG]: L vanishes by 4.85n0 (Y_L={r485['fracs']['L']:.4f}); "
                  f"@5.35n0 p={r535['fracs']['p']:.3f}, n={r535['fracs']['n']:.3f}, X-={r535['fracs']['X-']:.3f}, "
                  f"X0={r535['fracs']['X0']:.3f}, e={r535['fracs']['e']:.1e}")

    # Hyperon potentials (Table VIII) & unphysical SU(6)-breaking vector ratios needed to fix them:
    print("\nGao Table VIII hyperon potentials at saturation (n0=0.16 fm^-3) & required g_wH/g_wN for U_L=-30, U_Xi=-18 MeV:")
    kF0_g = (1.5 * np.pi**2 * GAO_N0)**(1.0 / 3.0)
    for m0 in [500, 600, 700, 800, 900]:
        p = gao_params_from_tab7(m0, ss0=127.0)
        g1, g2, m1, m2, gw = p["g1"], p["g2"], p["m1"], p["m2"], p["gw"]
        VwN = gw**2 * GAO_N0 / GAO_MW**2
        # Saturation sigma from gap equation in SNM:
        def gap_sat(sv):
            mm, dmm = gao_baryon_masses(sv, m0, g1, g2, m1, m2, 127.0)
            ef = np.sqrt(kF0_g**2 + mm[("N", "+")]**2)
            return (-p["mu2"] * sv + p["l4"] * sv**3 - p["l6"] * sv**5 + 16.0 * p["l8"] * sv**7
                    - GAO_MPI**2 * GAO_FPI + 2.0 * fermi_gas(ef, mm[("N", "+")])[1] * dmm[("N", "+")])
        s_sat = brentq(gap_sat, 10.0, GAO_FPI)
        ms_sat, _ = gao_baryon_masses(s_sat, m0, g1, g2, m1, m2, 127.0)
        ms_vac, _ = gao_baryon_masses(GAO_FPI, m0, g1, g2, m1, m2, 127.0)
        dmL = ms_sat[("Lambda", "+")] - ms_vac[("Lambda", "+")]
        dmX = ms_sat[("Xi", "+")] - ms_vac[("Xi", "+")]
        UL = dmL + (2.0 / 3.0) * VwN
        UX = dmX + (1.0 / 3.0) * VwN
        xwL_req = (-30.0 - dmL) / VwN
        xwX_req = (-18.0 - dmX) / VwN
        print(f"   m0={m0}: VwN={VwN:6.2f} MeV | U_L={UL:+7.2f} (req x_wL={xwL_req:.2f}), U_Xi={UX:+7.2f} (req x_wXi={xwX_req:.2f})")

    # Exact saturation refit sensitivity at m0 = 800 MeV:
    print("\nExact saturation refit sensitivity at m0=800 MeV (ss0=127.9 MeV):")
    refit_c5 = []
    for K0_t, L0_t, S0_t in [(240, 70, 31), (260, 70, 31), (240, 75, 31), (260, 75, 34), (240, 50, 31)]:
        pf = gao_fit_exact(800, K0_t=K0_t, S0_t=S0_t, L0_t=L0_t, ss0=127.9)
        rows_n, _ = solve_pdm_eos(pf, include_hyperons=False, bug_gmn=False)
        eN = np.array([r["eps"] for r in rows_n])
        PN = np.array([r["P"] for r in rows_n])
        mN_a = np.array([r["muB"] for r in rows_n])
        rnN = np.array([r["rn"] for r in rows_n])
        eNm, PNm, _ = maxwell_high_density(eN, PN, mN_a, rnN)
        MmN = attach_crust_and_tov_max(eNm, PNm, use_crust=True)[0]
        c4 = causal_ub_gao(eN, PN, rnN, 4.0, 1.0, use_crust=True)
        c5 = causal_ub_gao(eN, PN, rnN, 5.0, 1.0, use_crust=True)
        refit_c5.append(c5)
        print(f"   (K0={K0_t}, L0={L0_t}, S0={S0_t}): gw={pf['gw']:.3f}, NUC Mmax={MmN:.3f}, Causal(cs2=1) @4n0={c4:.3f}, @5n0={c5:.3f} Msun")

    # -------------------------------------------------------------------------
    # SECTION 2: General Scalar-Potential-Independent PDM Obstruction Theorem
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] General Scalar-Potential-Independent Parity-Doublet Obstruction Theorem")
    print("-" * 88)
    m_cut = np.sqrt((GAO_MNP - 16.0)**2 - kF0_g**2)
    m0_hard = float(brentq(lambda m0: pdm_m_min(m0) - m_cut, 900.0, 960.0))
    print(f"Hard saturation cutoff (Vw_max = 0): m_N,min = {m_cut:.2f} MeV => m0_max = {m0_hard:.2f} MeV")

    rns_env = np.concatenate([np.linspace(0.30, 1.0, 10), np.linspace(1.15, 18.0, 68)])
    e_grid_env = np.geomspace(CRUST_E[-1], 6000.0, 260)
    u_grid_env = np.concatenate([[0.0], np.geomspace(2e-6, 8e-3, 13)])

    # Verify pointwise domination of Gao Table VII nucleonic EOSs AND m_N = m_min dominance over [m_min, m_+]:
    pdm_ub_table = {}
    for m0 in [750, 800, 850, 880, 890, 900]:
        Mm_cc, Rm_cc, m_min, Vw_max, P_env = pdm_ub_tov_mass(m0, e_grid_env, rns_env, u_grid_env, match_at_n0=False)
        Mm_n0, _, _, _, _ = pdm_ub_tov_mass(m0, e_grid_env, rns_env, u_grid_env, match_at_n0=True, P_n0_max=3.8)
        cs2_max = float(np.max(np.gradient(P_env, e_grid_env)))
        gw_max = np.sqrt(Vw_max * GAO_MW**2 / GAO_N0)
        dom_str = ""
        if m0 in gao_nuc_eos:
            eG, PG, rnG = gao_nuc_eos[m0]
            mk = (eG >= e_grid_env[0]) & (eG <= e_grid_env[-1])
            margin = float(np.min(np.interp(eG[mk], e_grid_env, P_env) - PG[mk]))
            dom_str = f" | min(P_env - P_Gao)={margin:+.2f} MeV/fm^3"
            assert margin >= 0.0, f"Pointwise dominance failed for m0={m0}"
        pdm_ub_table[m0] = (Mm_cc, Mm_n0, cs2_max, m_min, Vw_max, gw_max)
        print(f"   m0={m0}: m_min={m_min:6.2f}, Vw_max={Vw_max:6.2f} (gw_max={gw_max:.3f}) | "
              f"Mmax_UB(crust@0.5n0)={Mm_cc:.3f}, (chiEFT@n0)={Mm_n0:.3f} Msun | max(cs2)={cs2_max:.3f}{dom_str}")

    # Verify m_N = m_min dominance at m0 = 900 MeV across m_N in [m_min, 939]:
    m_min_900, Vw_900, Cw_900, P_env_900 = compute_pdm_envelope(900.0, e_grid_env, rns_env, u_grid_env)
    max_excess_2d = 0.0
    for mN_test in [870.0, 900.0, 939.0]:
        for u in u_grid_env:
            es_t, Ps_t = eos_beta_const_u(mN_test, Cw_900, u, rns_env)
            max_excess_2d = max(max_excess_2d, float(np.max(np.interp(e_grid_env, es_t, Ps_t) - P_env_900)))
    print(f"   Verify m_N=m_min dominance at m0=900 over [m_min, 939] x u>=0: max excess = {max_excess_2d:.2e}")

    # Critical m0 values for 2.01 and 2.08 Msun:
    m0_201_cc = float(brentq(lambda x: pdm_ub_tov_mass(x, e_grid_env, rns_env, u_grid_env, False)[0] - 2.01, 882.0, 900.0, xtol=0.25))
    m0_208_cc = float(brentq(lambda x: pdm_ub_tov_mass(x, e_grid_env, rns_env, u_grid_env, False)[0] - 2.08, 875.0, 895.0, xtol=0.25))
    m0_201_n0 = float(brentq(lambda x: pdm_ub_tov_mass(x, e_grid_env, rns_env, u_grid_env, True, 3.8)[0] - 2.01, 870.0, 892.0, xtol=0.25))
    m0_208_n0 = float(brentq(lambda x: pdm_ub_tov_mass(x, e_grid_env, rns_env, u_grid_env, True, 3.8)[0] - 2.08, 865.0, 885.0, xtol=0.25))
    print(f"   Critical m0 (crust@0.5n0):  2.01 Msun -> {m0_201_cc:.1f} MeV, 2.08 Msun -> {m0_208_cc:.1f} MeV")
    print(f"   Critical m0 (chiEFT@1.0n0): 2.01 Msun -> {m0_201_n0:.1f} MeV, 2.08 Msun -> {m0_208_n0:.1f} MeV")

    # -------------------------------------------------------------------------
    # SECTION 3: Zhu, Liu, Wu, Yuan (2026), Phys. Rev. D 113, 043050 (arXiv:2602.07939)
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Zhu et al. (2026), arXiv:2602.07939 — Thermodynamic & Beta-Eq Audit")
    print("-" * 88)

    # 3a. DSE benchmark against Zhu24 Fig. 5 (r=1.0: A2(0) = 0.98041 in EPS) & SNM analytical deficit proof:
    kF_sat = (1.5 * np.pi**2 * ZHU_NB0)**(1.0 / 3.0)
    b0_s, b1_s, b2_s, A2_0_s = solve_dse_zhu(kF_sat, ZHU_MN, ZHU_GSN, ZHU_GWN, ZHU_GRN, 0.5, Nw=24, Nq=18, return_zero_val=True)
    print(f"3a. DSE check at SNM saturation kF0={kF_sat:.2f} MeV: Abar=({b0_s:.5f}, {b1_s:.5f}, {b2_s:.5f}), A2(eps=0)={A2_0_s:.5f} (Zhu24 Fig.5: 0.98041)")

    print("    Exact analytical vs numerical thermodynamic deficit in SNM (central FD dr=1e-4):")
    snm_max_rel_err = 0.0
    snm_r1 = None
    for r in [1.0, 1.5, 2.0]:
        dr = 1e-4
        sm = zhu_snm_point(r - dr, Nw=24, Nq=18)
        s0 = zhu_snm_point(r,      Nw=24, Nq=18)
        sp = zhu_snm_point(r + dr, Nw=24, Nq=18)
        dn = sp["nF"] - sm["nF"]
        P_th_num = s0["nF"]**2 * (sp["eps"] / sp["nF"] - sm["eps"] / sm["nF"]) / dn
        dlnA0 = (np.log(sp["b0"]) - np.log(sm["b0"])) / dn
        dlnA1 = (np.log(sp["b1"]) - np.log(sm["b1"])) / dn
        dA2 = (sp["b2"] - sm["b2"]) / dn
        # Note: in SNM, n_p* = n_n* = nF/2 so nF * d(n_B*)/dnF - n_B* = 0 identically!
        dP_ana = s0["nF"] * (s0["Pk"] * (dlnA0 + 3.0 * dlnA1) + ZHU_MN * s0["ns"] * dA2)
        dP_num = P_th_num - s0["P47"]
        rel_err = abs(dP_num - dP_ana) / abs(dP_ana)
        snm_max_rel_err = max(snm_max_rel_err, rel_err)
        if r == 1.0:
            snm_r1 = (s0["P47"] / HBARC**3, P_th_num / HBARC**3, s0["sig"] * ZHU_GSN, s0["w0"] * ZHU_GWN)
        print(f"      r={r:.1f}: P_Eq47={s0['P47']/HBARC**3:+8.4f}, P_thermo={P_th_num/HBARC**3:+8.4f} | "
              f"dP_num={dP_num/HBARC**3:+8.4f}, dP_ana={dP_ana/HBARC**3:+8.4f} MeV/fm^3 (rel_err={rel_err:.2e})")

    # Find exact shifted SNM thermodynamic saturation point (P_thermo = 0):
    def P_th_snm_fn(r):
        dr = 1e-3
        sm = zhu_snm_point(r - dr, Nw=16, Nq=12)
        s0 = zhu_snm_point(r,      Nw=16, Nq=12)
        sp = zhu_snm_point(r + dr, Nw=16, Nq=12)
        return s0["nF"]**2 * (sp["eps"] / sp["nF"] - sm["eps"] / sm["nF"]) / (sp["nF"] - sm["nF"])

    r_sat_th = float(brentq(P_th_snm_fn, 1.0, 1.8, xtol=1e-4))
    s_sat_th = zhu_snm_point(r_sat_th, Nw=24, Nq=18)
    Eb_sat_th = s_sat_th["eps"] / s_sat_th["nF"] - ZHU_MN
    print(f"    True SNM thermodynamic minimum (P_thermo=0): r_sat={r_sat_th:.4f} (n={r_sat_th*ZHU_NB0_FM3:.4f} fm^-3), "
          f"Eb={Eb_sat_th:.2f} MeV, m*/mN={s_sat_th['ms']/ZHU_MN:.3f}, P_Eq47={s_sat_th['P47']/HBARC**3:+.3f} MeV/fm^3")

    # Secondary parameter bug in Eqs. (21)-(24):
    # From Table I: m*_N / m_N = 0.6462 => m_N - m*_N = 332.22 MeV vs true g_sN*sig = 317.1 MeV!
    # Invert Eqs. (21)-(23) using published (x_sL, x_sS, x_sX) = (0.5969, 0.4223, 0.3105):
    V_sN_inv = (30.0 - (-28.0)) / (0.5969 - 0.4223)
    V_wN_inv = 1.5 * (-28.0 + 0.5969 * V_sN_inv)
    V_Xi_check = (1.0 / 3.0) * V_wN_inv - 0.3105 * V_sN_inv
    print(f"    Eqs. (21)-(24) inversion: V_sN={V_sN_inv:.2f} MeV (= m_N - m_N*={ZHU_MN*(1-0.6462):.2f} MeV, RMFT!), "
          f"V_wN={V_wN_inv:.2f} MeV, check V_Xi={V_Xi_check:.2f} MeV (true DSE g_sN*sig={snm_r1[2]:.2f}, g_wN*w0={snm_r1[3]:.2f} MeV)")

    # 3b. Direct forensic check on published Figs. 2(b) & 5 of arXiv:2602.07939v2 (hL80 at r = 4.0 n_B0):
    print("\n3b. Forensic beta-equilibrium check on published Figs. 2(b) & 5 (hL80 at r = 4.0 n_B0):")
    r_for = 4.0
    nF_for = r_for * ZHU_NB0
    a_rho_80 = 0.1123
    gr_for = ZHU_GRN * np.exp(-a_rho_80 * (r_for - 1.0))
    # Exact EPS-calibrated coordinates from LParticlefrac.eps (Fig. 2b) and MassCompare.eps (Fig. 5) at r=4.0:
    Y_fig2 = {"n": 0.8352, "p": 0.1544, "e": 0.0877, "mu": 0.0622, "L": 0.0059, "X-": 0.0023, "S-": 0.0022}
    m_rat_fig5 = {"n": 0.1985, "p": 0.2846, "L": 0.6545, "S-": 0.7714, "X-": 0.8480}
    m_vac_map = {"n": ZHU_MN, "p": ZHU_MN, "L": ZHU_ML, "S-": ZHU_MS, "X-": ZHU_MX}
    sp_map = {s[0]: s for s in ZHU_SP_HYP}
    sum_B_fig = sum(Y_fig2[b] for b in ["n", "p", "L", "X-", "S-"])
    sum_Q_fig = Y_fig2["p"] - Y_fig2["e"] - Y_fig2["mu"] - Y_fig2["X-"] - Y_fig2["S-"]

    A_for, kF_for, gs_sig_for = {}, {}, {}
    for b in ["n", "p", "L", "S-", "X-"]:
        _, mB, q, I3, xs, xw, xr = sp_map[b]
        nb = Y_fig2[b] * nF_for
        b0 = 1.0
        for _ in range(15):
            kF = (3.0 * np.pi**2 * b0 * nb)**(1.0 / 3.0)
            b0, b1, b2 = solve_dse_zhu(kF, mB, xs * ZHU_GSN, xw * ZHU_GWN, xr * gr_for, I3, Nw=24, Nq=18)
        A_for[b] = (b0, b1, b2)
        kF_for[b] = kF
        m_eff = m_vac_map[b] * m_rat_fig5[b]
        gs_sig_for[b] = (b2 * mB - b0 * m_eff) / xs

    w0_for = sum(sp_map[b][5] * ZHU_GWN * Y_fig2[b] * nF_for for b in sp_map) / ZHU_MW**2
    r0_for = sum(sp_map[b][6] * gr_for * sp_map[b][3] * Y_fig2[b] * nF_for for b in sp_map) / ZHU_MR**2
    SR_for = -(a_rho_80 / ZHU_NB0) * ZHU_MR**2 * r0_for**2
    mue_for = np.sqrt((3.0 * np.pi**2 * Y_fig2["e"] * nF_for)**(2.0 / 3.0) + ZHU_ME**2)
    mumu_for = np.sqrt((3.0 * np.pi**2 * Y_fig2["mu"] * nF_for)**(2.0 / 3.0) + ZHU_MMU**2)
    mus_for = {}
    for b in ["n", "p", "L", "S-", "X-"]:
        _, mB, q, I3, xs, xw, xr = sp_map[b]
        b0, b1, b2 = A_for[b]
        m_eff = mB * m_rat_fig5[b]
        EF_s = np.sqrt((b1 / b0)**2 * kF_for[b]**2 + m_eff**2)
        mus_for[b] = EF_s + xw * ZHU_GWN * w0_for + xr * gr_for * I3 * r0_for + SR_for
    dmu_np = mus_for["n"] - mus_for["p"] - mue_for
    dmu_L = mus_for["L"] - mus_for["n"]
    dmu_X = mus_for["X-"] - (mus_for["n"] + mue_for)
    dmu_S = mus_for["S-"] - (mus_for["n"] + mue_for)
    print(f"    Calibration checks: sum_B={sum_B_fig:.4f}, sum_Q={sum_Q_fig:+.4f}, mu_e={mue_for:.2f}, mu_mu={mumu_for:.2f} (diff={mue_for-mumu_for:+.2f} MeV)")
    print(f"    Inferred g_sN*sig across 5 baryons (MeV): " + ", ".join(f"{b}:{gs_sig_for[b]:.1f}" for b in ["n", "p", "L", "S-", "X-"]))
    print(f"    Eq. (52) residuals: mu_n-mu_p-mu_e={dmu_np:+.2f} MeV | mu_L-mu_n={dmu_L:+.2f} MeV | "
          f"mu_X--(mu_n+mu_e)={dmu_X:+.2f} MeV | mu_S--(mu_n+mu_e)={dmu_S:+.2f} MeV")

    # 3c. Faithful self-consistent solutions of Eqs. (13)-(56) across all models & variants:
    print("\n3c. Faithful self-consistent solutions of Zhu et al. (2026) Eqs. (13)-(56):")
    # Retuned x_sigma_Y using true DSE g_sN*sig = 317.1 MeV, g_wN*w0 = 255.43 MeV:
    xsL_rt = ((2.0 / 3.0) * snm_r1[3] + 28.0) / snm_r1[2]
    xsS_rt = ((2.0 / 3.0) * snm_r1[3] - 30.0) / snm_r1[2]
    xsX_rt = ((1.0 / 3.0) * snm_r1[3] + 18.0) / snm_r1[2]
    SP_HYP_RETUNE = ZHU_SP_NUC + [
        ("L",  ZHU_ML,  0,  0.0, xsL_rt, 2.0 / 3.0, 1.0),
        ("X-", ZHU_MX, -1, -0.5, xsX_rt, 1.0 / 3.0, 1.0),
        ("S-", ZHU_MS, -1, -1.0, xsS_rt, 2.0 / 3.0, 1.0),
    ]

    zhu_cases = [
        ("L60   NUC DSE",        0.4097, ZHU_SP_NUC,    "zhu",            True),
        ("L80   NUC DSE",        0.1123, ZHU_SP_NUC,    "zhu",            True),
        ("L87.6 NUC DSE",        0.0000, ZHU_SP_NUC,    "zhu",            True),
        ("hL60  HYP DSE",        0.4097, ZHU_SP_HYP,    "zhu",            True),
        ("hL80  HYP DSE",        0.1123, ZHU_SP_HYP,    "zhu",            True),
        ("hL87.6 HYP DSE",       0.0000, ZHU_SP_HYP,    "zhu",            True),
        ("hL80  HYP thermo_mu",  0.1123, ZHU_SP_HYP,    "thermo_mu",      True),
        ("hL80  HYP const_grho", 0.1123, ZHU_SP_HYP,    "zhu_const_grho", True),
        ("hL80  HYP retune_UY",  0.1123, SP_HYP_RETUNE, "zhu",            True),
        ("hL80  HYP RMFT(A=1)",  0.1123, ZHU_SP_HYP,    "zhu",            False),
    ]
    zhu_summary = {}
    h80_out = None
    for label, a_r, sp, mode, udse in zhu_cases:
        out = solve_zhu_beta_eos(a_r, sp, mode=mode, use_dse=udse)
        if label == "hL80  HYP DSE":
            h80_out = out
        es = np.array([x["eps"] for x in out])
        p47 = np.array([x["P47"] for x in out])
        pth = np.array([x["Pth"] for x in out])
        Mm47_cr, _, _ = attach_crust_and_tov_max(es, p47, use_crust=True)
        Mm47_nc, _, _ = attach_crust_and_tov_max(es, p47, use_crust=False)
        Mmth_cr, _, _ = attach_crust_and_tov_max(es, pth, use_crust=True)
        r4 = [x for x in out if abs(x["r"] - 4.0) < 0.06][0]
        Yp4 = r4["sp"]["p"]["Y"]
        YL4 = r4["sp"]["L"]["Y"] if "L" in r4["sp"] else 0.0
        YX4 = r4["sp"]["X-"]["Y"] if "X-" in r4["sp"] else 0.0
        # Onset densities & stellar masses for hyperonic DU (kFp+kFe>=kFL) and nucleonic DU (kFp+kFe>=kFn):
        i_ndu = [i for i, x in enumerate(out) if x["nDU"]]
        i_hdu = [i for i, x in enumerate(out) if x["hDU_L"]]
        r_ndu = out[i_ndu[0]]["r"] if i_ndu else np.nan
        r_hdu = out[i_hdu[0]]["r"] if i_hdu else np.nan
        # Compute M at onset pressure using crusted P47 curve:
        mk = (p47 > 0.30) & (es > 40.0)
        ec, pc = es[mk], p47[mk]
        cm = (CRUST_E < ec[0] * 0.98) & (CRUST_P < pc[0] * 0.98)
        e_full, p_full = np.concatenate([CRUST_E[cm], ec]), np.concatenate([CRUST_P[cm], pc])
        M_ndu = tov_star_rk4(out[i_ndu[0]]["P47"], p_full, e_full)[0] if i_ndu else np.nan
        M_hdu = tov_star_rk4(out[i_hdu[0]]["P47"], p_full, e_full)[0] if i_hdu else np.nan
        zhu_summary[label] = dict(Mm47=Mm47_cr, Mm47_nc=Mm47_nc, Mmth=Mmth_cr,
                                  Yp4=Yp4, YL4=YL4, YX4=YX4, r_ndu=r_ndu, M_ndu=M_ndu, r_hdu=r_hdu, M_hdu=M_hdu)
        du_str = f"hDU@{r_hdu:.2f}n0({M_hdu:.2f}Msun), nDU@{r_ndu:.2f}n0({M_ndu:.2f}Msun)" if not np.isnan(r_hdu) else f"nDU@{r_ndu:.2f}n0({M_ndu:.2f}Msun)"
        print(f"   {label:20s}: Mmax(P47)={Mm47_cr:.3f} (nc:{Mm47_nc:.3f}), Mmax(Pth)={Mmth_cr:.3f} Msun | "
              f"@4nB0 Yp={Yp4:.3f}, YL={YL4:.3f}, YX-={YX4:.3f} | {du_str}")

    # Verify exact analytical deficit formula in beta-equilibrium (hL80):
    print("\n    Beta-equilibrium analytical thermodynamic deficit verification (hL80):")
    ns_a = np.array([x["nF"] for x in h80_out])
    dP_ana_a = np.zeros(len(h80_out))
    for b_nm in ["n", "p", "L", "X-", "S-"]:
        nb_a = np.array([x["sp"][b_nm]["nb"] for x in h80_out])
        nsb_a = np.array([x["sp"][b_nm]["nsb"] for x in h80_out])
        Pk_a = np.array([x["sp"][b_nm]["Pk"] for x in h80_out])
        b0_a = np.array([x["sp"][b_nm]["b0"] for x in h80_out])
        b1_a = np.array([x["sp"][b_nm]["b1"] for x in h80_out])
        b2_a = np.array([x["sp"][b_nm]["b2"] for x in h80_out])
        EF_a = np.array([x["sp"][b_nm]["EF"] for x in h80_out])
        mB = h80_out[0]["sp"][b_nm]["mB"]
        dln0 = np.gradient(np.log(b0_a), ns_a, edge_order=2)
        dln1 = np.gradient(np.log(b1_a), ns_a, edge_order=2)
        db2 = np.gradient(b2_a, ns_a, edge_order=2)
        dnb = np.gradient(nb_a, ns_a, edge_order=2)
        dP_ana_a += (ns_a * (Pk_a * (dln0 + 3.0 * dln1) + mB * nsb_a * db2)
                     + (b0_a - 1.0) * EF_a * (ns_a * dnb - nb_a)) / HBARC**3
    beta_def_pct = {}
    for rt in [1.0, 1.5, 2.0, 4.0]:
        idx = int(np.argmin([abs(x["r"] - rt) for x in h80_out]))
        p47_v, pth_v = h80_out[idx]["P47"], h80_out[idx]["Pth"]
        dP_num = pth_v - p47_v
        dP_an = float(dP_ana_a[idx])
        pct = 100.0 * dP_num / p47_v
        beta_def_pct[rt] = pct
        print(f"      r={h80_out[idx]['r']:.1f}: P47={p47_v:7.2f}, Pth={pth_v:7.2f} ({pct:+6.1f}%) | "
              f"dP_num={dP_num:+6.2f}, dP_ana={dP_an:+6.2f} MeV/fm^3 (diff={dP_num-dP_an:+.2e})")

    # -------------------------------------------------------------------------
    # SECTION 4: Exhaustive Assertions
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Running Strict Assertions...")
    # Pillar 1 assertions (Gao 2026):
    assert abs(gao_results[600]["on_bug"]["L"] - 3.15) <= 0.10
    assert abs(gao_results[600]["on_bug"]["X-"] - 3.60) <= 0.10
    assert abs(gao_results[700]["on_bug"]["X-"] - 4.45) <= 0.10
    assert abs(gao_results[700]["on_bug"]["L"] - 5.55) <= 0.10
    assert abs(gao_results[800]["on_bug"]["X-"] - 6.00) <= 0.10
    assert len(gao_results[900]["on_bug"]) == 0
    assert gao_results[800]["on_tru"]["L"] < 3.0 and gao_results[800]["on_tru"]["X-"] < 3.0
    assert gao_results[900]["on_tru"]["X-"] < 4.0 and gao_results[900]["on_tru"]["L"] < 4.5
    for m0 in [500, 600, 700, 800, 900]:
        assert gao_results[m0]["eu_tru"] < 1e-10
        assert gao_results[m0]["MmN"] < 1.60
        assert gao_results[m0]["MmY"] < 1.15
    for m0 in [700, 800, 900]:
        assert gao_results[m0]["c1"][3] < 2.01, f"Causal UB @5n0 exceeded 2.01 for m0={m0}"
        assert gao_results[m0]["nt201_1"] < 4.70
        assert gao_results[m0]["nt201_3"] < 1.80
    assert all(c5 < 1.95 for c5 in refit_c5)

    # Pillar 2 assertions (General Potential-Independent PDM Obstruction Theorem):
    assert 955.0 < m0_hard < 958.0
    assert max_excess_2d < 1e-12
    assert pdm_ub_table[900][0] < 1.95 and pdm_ub_table[900][1] < 1.85
    assert pdm_ub_table[900][2] < 0.55
    assert 888.0 < m0_201_cc < 895.0 and 877.0 < m0_201_n0 < 884.0

    # Pillar 3 assertions (Zhu et al. 2026):
    assert abs(A2_0_s - 0.98041) < 2e-4
    assert snm_max_rel_err < 1e-7, f"SNM analytical deficit rel_err too large: {snm_max_rel_err}"
    assert abs(snm_r1[0]) < 0.15 and snm_r1[1] < -2.40
    assert 1.38 < r_sat_th < 1.44 and Eb_sat_th < -25.0
    assert abs(V_sN_inv - ZHU_MN * (1.0 - 0.6462)) < 0.5
    assert abs(mue_for - mumu_for) < 0.5 and abs(dmu_np) < 10.0
    assert dmu_L < -180.0 and dmu_X < -340.0 and dmu_S < -165.0
    assert abs(zhu_summary["L80   NUC DSE"]["Mm47"] - 2.66) < 0.04
    for lbl in ["hL60  HYP DSE", "hL80  HYP DSE", "hL87.6 HYP DSE",
                "hL80  HYP thermo_mu", "hL80  HYP const_grho", "hL80  HYP retune_UY"]:
        assert zhu_summary[lbl]["Mm47"] < 2.31, f"{lbl} P47 Mmax too high"
        assert zhu_summary[lbl]["Mmth"] < 2.16, f"{lbl} Pth Mmax too high"
        assert zhu_summary[lbl]["Yp4"] > 0.16 and zhu_summary[lbl]["YL4"] > 0.14 and zhu_summary[lbl]["YX4"] > 0.15
    assert zhu_summary["hL80  HYP RMFT(A=1)"]["Mm47"] < 1.90
    assert beta_def_pct[1.0] < -85.0 and beta_def_pct[1.5] < -35.0 and beta_def_pct[2.0] < -18.0

    elapsed = time.time() - t_start
    print(f"ALL ASSERTIONS PASSED in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
