#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-5330 (PC-005330),
revised submission addressing reviewer requests 1 and 2 on issue #14982:
  "Effective pseudo-critical baryon densities and excitation-sensitive signatures
   separating soft and hard deconfinement"

Dependencies: Python 3 stdlib, numpy, scipy only. Zero network calls or external files.
Runtime: ~55-75 seconds (< 5 min limit). Exits with code 0 iff all theoretical theorems,
literature reproductions, thermodynamic identities, mixing-rule audits, percolation
threshold checks, and temperature-ordering checks pass.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy import optimize, interpolate

T_START = time.time()

# Physical constants and standard reference densities
HBARC = 0.1973269804          # GeV * fm
N0 = 0.16 * HBARC**3          # 0.16 fm^-3 in GeV^3 (IdylliQ / 2409.12088 / 2002.11133)
RHO0_FKW = 0.17 * HBARC**3    # 0.17 fm^-3 (Fukushima-Kojo-Weise 2008.08436)
RHO0_QQMC = 0.15 * HBARC**3   # 0.15 fm^-3 (Saito-Miyatsu-Cheoun 2512.04505 / 2603.19839)
ZETA3 = 1.2020569031595942
KB_CGS = 1.380649e-16         # erg / K
HBAR_CGS = 1.054571817e-27    # erg * s
C_CGS = 2.99792458e10         # cm / s
GEV_ERG = 1.602176634e-3      # erg / GeV
KAPPA_GEV2_TO_CGS = (KB_CGS * GEV_ERG**2) / (HBAR_CGS * (HBAR_CGS * C_CGS))

# Shternin & Baldo (2004.14909, Appendix A Table II, Av18+UIX fit, n_B = 0.16 fm^-3;
# variational Eq. (1) without C_kappa=1.2) effective isotropic nucleon transport cross-sections in GeV^-2:
SIGMA_SB_SNM = 874.91         # GeV^-2 (340.7 mb; x_p = 0.50)
SIGMA_SB_PNM = 544.11         # GeV^-2 (211.9 mb; x_p = 0.05)

# 16-point Gauss-Legendre on Fermi-edge split panels (>12-digit accuracy, fast)
GL_X, GL_W = np.polynomial.legendre.leggauss(16)
GL_U = 0.5 * (GL_X + 1.0)
GL_WU = 0.5 * GL_W


def panel_nw(a, b, pts):
    """Vectorized Gauss-Legendre nodes & weights on [a, b] split at breakpoints pts."""
    if b <= a:
        return np.empty(0), np.empty(0)
    edges = np.array([a] + sorted([p for p in pts if a < p < b]) + [b], dtype=float)
    a_e = edges[:-1, None]
    d_e = (edges[1:] - edges[:-1])[:, None]
    x = (a_e + d_e * GL_U[None, :]).ravel()
    w = (d_e * GL_WU[None, :]).ravel()
    return x, w


def quad_gl(func, a, b):
    if b <= a:
        return 0.0
    x = a + (b - a) * GL_U
    return float((b - a) * np.dot(GL_WU, func(x)))


def quad_split(func, a, b, pts):
    x, w = panel_nw(a, b, pts)
    if x.size == 0:
        return 0.0
    return float(np.dot(w, func(x)))


def fermi_pts(kF, That, M, scale=1.0):
    mu = np.sqrt(kF**2 + M**2)
    pts = [kF / scale]
    for m in (-28.0, -10.0, -3.0, 3.0, 10.0, 28.0):
        Ev = mu + m * That
        if Ev > M:
            pts.append(np.sqrt(Ev**2 - M**2) / scale)
    return pts


def emt3d(k1, k2, w):
    """3D Bruggeman / Landauer symmetric Effective Medium Theory.
    Percolation thresholds: w = 1/3 (for k2 >> k1) and w = 2/3 (for k1 >> k2)."""
    b = (2.0 - 3.0 * w) * k1 + (3.0 * w - 1.0) * k2
    return 0.25 * (b + np.sqrt(b**2 + 8.0 * k1 * k2))


def h1_threshold_u(w_target, r_hard_fm=0.50, p_low=0.34, p_high=0.74, width_scale=0.50):
    """Exact analytic density u = n_B / n_0 where w_H^core(n_B) = w_target."""
    p_mid = 0.5 * (p_low + p_high)
    dp = width_scale * (p_high - p_low)
    p_target = p_mid + dp * np.arctanh(2.0 * w_target - 1.0)
    vc_fm3 = (4.0 / 3.0) * np.pi * r_hard_fm**3
    return p_target / (vc_fm3 * 0.16)


# ==============================================================================
# MODEL I: FINITE-T IDYLLIQ (Bluhm-Fujimoto-Nahrgang 2604.00247 + IR regulator)
# ==============================================================================
class FiniteTIdylliQ:
    def __init__(self, Lam=0.30, w=0.05, nu=1.0, Nc=3.0, MN=None, mode='SNM'):
        self.Lam = float(Lam)
        self.w = float(w)
        self.nu = float(nu)
        self.Nc = float(Nc)
        self.MN = (0.94 * self.Nc / 3.0) if MN is None else float(MN)
        self.mode = mode
        self.d = 4.0 if mode == 'SNM' else 2.0
        self.fac_iso = 1.0 if mode == 'SNM' else 2.0 / 3.0
        self.inv_Nc3 = 1.0 / (self.fac_iso * self.Nc**3)
        self.pref = self.d / (2.0 * np.pi**2)

    def EB(self, k):
        return np.sqrt(k**2 + self.MN**2)

    def fFD(self, k, That, muhat):
        return 1.0 / (np.exp(np.clip((self.EB(k) - muhat) / That, -500.0, 500.0)) + 1.0)

    def thermo(self, That, muhat):
        """Evaluate (k_bu, n_B, eps, s, T, mu_B) with exact analytic Appendix-B Jacobians."""
        Nc, Lam, w, nu = self.Nc, self.Lam, self.w, self.nu
        fac_iso, inv_Nc3, pref = self.fac_iso, self.inv_Nc3, self.pref
        kF = np.sqrt(max(muhat**2 - self.MN**2, 0.0))
        E_hi = max(muhat + 40.0 * That, self.MN + 40.0 * That)
        k_top = np.sqrt(max(E_hi**2 - self.MN**2, 0.0))
        q_top = k_top / Nc
        pts_k = fermi_pts(kF, That, self.MN, 1.0)
        pts_q = fermi_pts(kF, That, self.MN, Nc)

        gAll = fac_iso * (Nc**3 / Lam**2) * quad_split(
            lambda p: p * np.exp(-p / Lam) * self.fFD(Nc * p, That, muhat), 0.0, q_top, pts_q
        )
        if gAll <= 1.0:
            kbu = 0.0
            qbu = 0.0
        else:
            def sat_eq(q):
                if q <= 1e-13:
                    return gAll - 1.0
                vbu = (Nc**3 / Lam**2) * quad_split(
                    lambda p: p * np.exp(-p / Lam) * self.fFD(Nc * p, That, muhat), 0.0, q, pts_q
                )
                Dbu = fac_iso * vbu - (1.0 - np.exp(-q / Lam) * (1.0 + q / Lam))
                alp = (1.0 + (w / (Nc * q))**nu) if w > 0.0 else 1.0
                return gAll - alp * Dbu - 1.0
            hi = max(q_top, 0.3)
            while sat_eq(hi) > 0.0 and hi < 30.0:
                hi *= 1.5
            qbu = optimize.brentq(sat_eq, 1e-12, hi, xtol=1e-14, rtol=1e-14)
            kbu = Nc * qbu

        kmax = max(k_top, kbu + 0.1)

        ks, ws = panel_nw(kbu, kmax, pts_k)
        EB_s = np.sqrt(ks**2 + self.MN**2)
        xs = (EB_s - muhat) / That
        f_s = 1.0 / (np.exp(np.clip(xs, -500.0, 500.0)) + 1.0)
        ax_s = np.abs(xs)
        ms = ax_s < 45.0
        ex_s = np.zeros_like(ax_s)
        ex_s[ms] = np.exp(-ax_s[ms])
        f1_s = np.zeros_like(ax_s)
        f1_s[ms] = ex_s[ms] / (1.0 + ex_s[ms])**2
        s_sh_arr = np.zeros_like(ax_s)
        s_sh_arr[ms] = ks[ms]**2 * (np.log1p(ex_s[ms]) + ax_s[ms] * ex_s[ms] / (1.0 + ex_s[ms]))

        k2w_s = ks**2 * ws
        nB = pref * inv_Nc3 * kbu**3 / 3.0 + pref * float(np.dot(k2w_s, f_s))
        eps = pref * inv_Nc3 * quad_gl(lambda k: k**2 * np.sqrt(k**2 + self.MN**2), 0.0, kbu) + pref * float(np.dot(k2w_s, EB_s * f_s))

        if kbu > 0.0:
            kb_n, wb_n = panel_nw(0.0, kbu, pts_k)
            EB_b = np.sqrt(kb_n**2 + self.MN**2)
            xb = (EB_b - muhat) / That
            mm = (xb > -45.0) & (xb < 45.0)
            mh = xb >= 45.0
            s_bu_arr = np.zeros_like(xb)
            ex_b = np.exp(xb[mm])
            ln1p_b = np.log1p(ex_b)
            s_bu_arr[mm] = kb_n[mm]**2 * ((1.0 + ex_b) * ln1p_b - xb[mm] * ex_b)
            s_bu_arr[mh] = kb_n[mh]**2 * (xb[mh] + 1.0)
            s_bulk = pref * inv_Nc3 * float(np.dot(wb_n, s_bu_arr))
        else:
            s_bulk = 0.0
        s = s_bulk + pref * float(np.dot(ws, s_sh_arr))

        k2w_f1 = k2w_s * f1_s
        w_th = float(np.sum(k2w_f1))
        v2_th = float(np.dot(k2w_f1, (ks / EB_s)**2)) / max(w_th, 1e-30)
        E_th = float(np.dot(k2w_f1, EB_s)) / max(w_th, 1e-30)
        kv_th = float(np.dot(k2w_f1, ks**2 / EB_s)) / max(w_th, 1e-30)

        if kbu == 0.0:
            return dict(
                kbu=0.0, kF=kF, nB=nB, eps=eps, s=s, T=That, muB=muhat,
                That=That, muhat=muhat, f=eps - That * s, v2_th=v2_th, E_th=E_th, kv_th=kv_th
            )

        f_kbu = float(self.fFD(kbu, That, muhat))
        qb_n, wqb = panel_nw(0.0, qbu, pts_q)
        EB_qb = np.sqrt((Nc * qb_n)**2 + self.MN**2)
        x_qb = (EB_qb - muhat) / That
        f_qb = 1.0 / (np.exp(np.clip(x_qb, -500.0, 500.0)) + 1.0)
        pe_qb = qb_n * np.exp(-qb_n / Lam) * wqb
        vbu = (Nc**3 / Lam**2) * float(np.dot(pe_qb, f_qb))
        Dbu = fac_iso * vbu - (1.0 - np.exp(-qbu / Lam) * (1.0 + qbu / Lam))
        dD_dq = (qbu / Lam**2) * np.exp(-qbu / Lam) * (fac_iso * Nc**3 * f_kbu - 1.0)
        alp = (1.0 + (w / kbu)**nu) if w > 0.0 else 1.0
        dalp = -(nu / qbu) * (w / kbu)**nu if w > 0.0 else 0.0
        dF_dq = -alp * dD_dq - dalp * Dbu

        c_q = fac_iso * Nc**3 / Lam**2
        qmax = max(q_top, qbu + 0.1)
        qs_n, wqs = panel_nw(qbu, qmax, pts_q)
        EB_qs = np.sqrt((Nc * qs_n)**2 + self.MN**2)
        ax_qs = np.abs((EB_qs - muhat) / That)
        m_qs = ax_qs < 45.0
        f1_qs = np.zeros_like(ax_qs)
        ex_qs = np.exp(-ax_qs[m_qs])
        f1_qs[m_qs] = ex_qs / (1.0 + ex_qs)**2
        pe_qs_f1 = qs_n * np.exp(-qs_n / Lam) * wqs * f1_qs
        ishT = float(np.dot(pe_qs_f1, (EB_qs - muhat) / That**2))
        ishM = float(np.sum(pe_qs_f1)) / That

        if w > 0.0:
            ax_qb = np.abs(x_qb)
            m_qb = ax_qb < 45.0
            f1_qb = np.zeros_like(ax_qb)
            ex_qb = np.exp(-ax_qb[m_qb])
            f1_qb[m_qb] = ex_qb / (1.0 + ex_qb)**2
            pe_qb_f1 = pe_qb * f1_qb
            ibuT = float(np.dot(pe_qb_f1, (EB_qb - muhat) / That**2))
            ibuM = float(np.sum(pe_qb_f1)) / That
        else:
            ibuT = 0.0
            ibuM = 0.0
        dkT = -Nc * c_q * (ishT - (alp - 1.0) * ibuT) / dF_dq
        dkM = -Nc * c_q * (ishM - (alp - 1.0) * ibuM) / dF_dq

        dE_s = EB_s - muhat
        dnT = pref * float(np.dot(k2w_f1, dE_s / That**2)) + pref * kbu**2 * (inv_Nc3 - f_kbu) * dkT
        dnM = pref * w_th / That + pref * kbu**2 * (inv_Nc3 - f_kbu) * dkM
        deT = pref * float(np.dot(k2w_f1, EB_s * dE_s / That**2)) + pref * kbu**2 * self.EB(kbu) * (inv_Nc3 - f_kbu) * dkT
        deM = pref * float(np.dot(k2w_f1, EB_s)) / That + pref * kbu**2 * self.EB(kbu) * (inv_Nc3 - f_kbu) * dkM

        dsbu_fac = np.zeros_like(xb)
        dsbu_fac[mm] = kb_n[mm]**2 * ex_b * (xb[mm] - ln1p_b)
        dsbu_fac[mh] = -kb_n[mh]**2
        dsbu_w = dsbu_fac * wb_n
        x_kbu = (self.EB(kbu) - muhat) / That
        ax_kbu = abs(x_kbu)
        s_sh_kbu = kbu**2 * (np.log1p(np.exp(-ax_kbu)) + ax_kbu / (np.exp(ax_kbu) + 1.0)) if ax_kbu < 45.0 else 0.0
        if -45.0 < x_kbu < 45.0:
            ex_k = np.exp(x_kbu)
            s_bu_kbu = kbu**2 * ((1.0 + ex_k) * np.log1p(ex_k) - x_kbu * ex_k)
        elif x_kbu >= 45.0:
            s_bu_kbu = kbu**2 * (x_kbu + 1.0)
        else:
            s_bu_kbu = 0.0
        ds_dkbu = (pref * inv_Nc3) * s_bu_kbu - pref * s_sh_kbu
        dsT = (pref * inv_Nc3) * float(np.dot(dsbu_w, (EB_b - muhat) / That**2)) \
            + pref * float(np.dot(k2w_f1, dE_s**2 / That**3)) + ds_dkbu * dkT
        dsM = (pref * inv_Nc3) * float(np.sum(dsbu_w)) / That \
            + pref * float(np.dot(k2w_f1, dE_s / That**2)) + ds_dkbu * dkM

        Jen = deT * dnM - dnT * deM
        Jsn = dsT * dnM - dnT * dsM
        Jes = dsT * deM - deT * dsM
        T = Jen / Jsn
        muB = Jes / Jsn
        return dict(
            kbu=kbu, kF=kF, nB=nB, eps=eps, s=s, T=T, muB=muB,
            That=That, muhat=muhat, f=eps - T * s, v2_th=v2_th, E_th=E_th, kv_th=kv_th
        )

    def solve(self, T_t, nB_t, guess=None):
        kF0 = (6.0 * np.pi**2 * nB_t / self.d)**(1.0 / 3.0)
        if guess is None:
            guess = [T_t, np.sqrt(kF0**2 + self.MN**2)]

        def res(x):
            if x[0] <= 1e-7:
                return [1e5, 1e5]
            r = self.thermo(x[0], x[1])
            return [(r['T'] - T_t) / T_t, (r['nB'] - nB_t) / nB_t]

        sol = optimize.root(res, guess, method='hybr', tol=1e-11)
        if sol.success and max(abs(v) for v in res(sol.x)) < 1e-7:
            return self.thermo(sol.x[0], sol.x[1])

        def mu_of_Th(Th):
            lo = self.MN - 15.0 * Th
            hi = max(self.EB(self.Nc * kF0) + 5.0 * Th, self.MN + 0.5)
            while self.thermo(Th, hi)['nB'] < nB_t:
                hi += 0.5
            while self.thermo(Th, lo)['nB'] > nB_t:
                lo -= 0.2
            return optimize.brentq(lambda m: self.thermo(Th, m)['nB'] - nB_t, lo, hi, xtol=1e-13)

        r0 = self.thermo(T_t, mu_of_Th(T_t))
        if r0['kbu'] == 0.0:
            return r0
        lo = T_t * 0.8
        hi = max(guess[0] * 1.5, T_t * 2.0)
        while self.thermo(hi, mu_of_Th(hi))['T'] < T_t:
            hi *= 1.5
        while self.thermo(lo, mu_of_Th(lo))['T'] > T_t:
            lo *= 0.6
        Th = optimize.brentq(lambda th: self.thermo(th, mu_of_Th(th))['T'] - T_t, lo, hi, xtol=1e-10)
        return self.thermo(Th, mu_of_Th(Th))


def ZT_analytic_T0(nB, Lam=0.30, w=0.0, nu=1.0, Nc=3.0, MN=None, mode='SNM'):
    """Exact closed-form T->0 Sommerfeld temperature-renormalization theorem Z_T(n_B; w, nu)."""
    MN = (0.94 * Nc / 3.0) if MN is None else MN
    d = 4.0 if mode == 'SNM' else 2.0
    fac = 1.0 if mode == 'SNM' else 2.0 / 3.0
    inv_Nc3 = 1.0 / (fac * Nc**3)
    kF0 = (6.0 * np.pi**2 * nB / d)**(1.0 / 3.0)

    def g_yuk(k):
        q = k / Nc
        return 1.0 - np.exp(-q / Lam) * (1.0 + q / Lam)

    if fac * Nc**3 * g_yuk(kF0) <= 1.0:
        Esh = np.sqrt(kF0**2 + MN**2)
        return dict(kbu=0.0, ksh=kF0, R_w=0.0, ZT=1.0, sT=(d / 6.0) * kF0 * Esh / HBARC**2, Tsh=0.0)

    def ksh_of(kbu):
        return (kF0**3 + (1.0 - inv_Nc3) * kbu**3)**(1.0 / 3.0)

    if w == 0.0:
        def sat_eq(kbu):
            ksh = ksh_of(kbu)
            qbu, qsh = kbu / Nc, ksh / Nc
            return fac * Nc**3 * (1.0 + qsh / Lam) * np.exp(-(qsh - qbu) / Lam) - (fac * Nc**3 - 1.0) * (1.0 + qbu / Lam)
        kbu = optimize.brentq(sat_eq, 1e-10, Nc * kF0, xtol=1e-14)
        ksh = ksh_of(kbu)
        qbu, qsh = kbu / Nc, ksh / Nc
        Ebu, Esh = np.sqrt(kbu**2 + MN**2), np.sqrt(ksh**2 + MN**2)
        R_w = (kbu / ksh) * np.exp(-(qsh - qbu) / Lam)
    else:
        def sat_eq(kbu):
            ksh = ksh_of(kbu)
            alp = 1.0 + (w / kbu)**nu
            return fac * Nc**3 * g_yuk(ksh) - alp * (fac * Nc**3 - 1.0) * g_yuk(kbu) - 1.0
        kbu = optimize.brentq(sat_eq, 1e-10, Nc * kF0, xtol=1e-14)
        ksh = ksh_of(kbu)
        qbu, qsh = kbu / Nc, ksh / Nc
        Ebu, Esh = np.sqrt(kbu**2 + MN**2), np.sqrt(ksh**2 + MN**2)
        alp = 1.0 + (w / kbu)**nu
        denom_fac = alp - (nu * Lam**2 / qbu**2) * (w / kbu)**nu * np.exp(qbu / Lam) * g_yuk(kbu)
        R_w = (kbu / ksh) * np.exp(-(qsh - qbu) / Lam) / denom_fac

    ZT = 1.0 - (R_w / (1.0 - R_w)) * (Esh - Ebu) * (Esh / ksh) * (1.0 / ksh + 1.0 / (Nc * Lam))
    sT = (d / 6.0) * (ksh * Esh / ZT) / HBARC**2
    Tsh = ZT * (Esh - Ebu)
    return dict(kbu=kbu, ksh=ksh, R_w=R_w, ZT=ZT, sT=sT, Tsh=Tsh)


# ==============================================================================
# DECONFINED QUARK PHASE & HARD-DECONFINEMENT MECHANISMS (H1 Core, H2 Debye)
# ==============================================================================
def quark_thermo(T, nB, mq=0.005, Nc=3.0, mode='SNM', B_bag=0.0):
    fr_l = (0.5, 0.5) if mode == 'SNM' else (1.0 / 3.0, 2.0 / 3.0)
    eps_t = B_bag
    s_t = 0.0
    muq_l = []
    qF_l = []
    for fr in fr_l:
        nfc = fr * nB
        qF0 = (3.0 * np.pi**2 * nfc)**(1.0 / 3.0)
        qF_l.append(qF0)
        Eq = lambda q: np.sqrt(q**2 + mq**2)
        mu0 = Eq(qF0)
        qmax = np.sqrt(max((mu0 + 38.0 * T)**2 - mq**2, 0.0))
        pts = fermi_pts(qF0, T, mq, 1.0)
        mu_s = mu0 - (np.pi**2 / 6.0) * T**2 * (2.0 * qF0**2 + mq**2) / (qF0**2 * mu0)
        def n_of_m(m):
            return (1.0 / np.pi**2) * quad_split(
                lambda q: q**2 / (np.exp(np.clip((Eq(q) - m) / T, -500.0, 500.0)) + 1.0), 0.0, qmax, pts
            ) - nfc
        lo_m = max(mq - 15.0 * T, mu_s - 0.05)
        hi_m = mu0 + 0.05
        if n_of_m(lo_m) * n_of_m(hi_m) > 0.0:
            lo_m, hi_m = mq - 15.0 * T, mu0 + 10.0 * T
        mu = optimize.brentq(n_of_m, lo_m, hi_m, xtol=1e-13)
        muq_l.append(mu)
        fq = lambda q: 1.0 / (np.exp(np.clip((Eq(q) - mu) / T, -500.0, 500.0)) + 1.0)

        def si(q):
            x = np.abs((Eq(q) - mu) / T)
            out = np.zeros_like(x)
            m = x < 45.0
            xm = x[m]
            out[m] = q[m]**2 * (np.log1p(np.exp(-xm)) + xm / (np.exp(xm) + 1.0))
            return out

        eps_t += (Nc / np.pi**2) * quad_split(lambda q: q**2 * Eq(q) * fq(q), 0.0, qmax, pts)
        s_t += (Nc / np.pi**2) * quad_split(si, 0.0, qmax, pts)
    return dict(eps=eps_t, s=s_t, f=eps_t - T * s_t, mu_q=float(np.mean(muq_l)), qF_list=qF_l)


def wH_core(nB, r_hard_fm=0.50, p_low=0.34, p_high=0.74, width_scale=0.50):
    v_c = (4.0 / 3.0) * np.pi * (r_hard_fm / HBARC)**3
    p_mid = 0.5 * (p_low + p_high)
    dp = width_scale * (p_high - p_low)
    return float(0.5 * (1.0 + np.tanh((nB * v_c - p_mid) / dp))), 0.0


def wH_debye(T, mu_q, dmuq2_dT=0.0, Nc=3.0, Nf=2.0, Tc=0.158, delta_D=0.15):
    c_mu = 3.0 * Nf / (np.pi**2 * (2.0 * Nc + Nf))
    xD = np.sqrt((T / Tc)**2 + c_mu * (mu_q / Tc)**2)
    z = (xD - 1.0) / delta_D
    wH = float(0.5 * (1.0 + np.tanh(z)))
    sech2 = 1.0 / np.cosh(np.clip(z, -20.0, 20.0))**2
    dxD_dT = (T + 0.5 * c_mu * dmuq2_dT) / (xD * Tc**2)
    dwH_dT = float(0.5 * sech2 / delta_D * dxD_dT)
    return wH, dwH_dT


# ==============================================================================
# SECTION 1: PUBLISHED LITERATURE ANCHORS & MICROSCOPIC TRANSPORT SCALES
# ==============================================================================
print("=" * 80)
print("SECTION 1: PUBLISHED LITERATURE BENCHMARKS & MICROSCOPIC TRANSPORT ANCHORS")
print("=" * 80)

v_soft = (4.0 / 3.0) * np.pi * 0.70**3
v_hard = (4.0 / 3.0) * np.pi * 0.50**3
rho_soft_cl_fm3 = 0.34 / v_soft
rho_soft_qm_fm3 = 1.3 * rho_soft_cl_fm3
rho_hard_cl_fm3 = 0.34 / v_hard
rho_hard_mid_fm3 = 0.54 / v_hard
rho_hard_max_fm3 = 0.74 / v_hard
print(f"[2008.08436] r_soft=0.70 fm: rho_soft^cl={rho_soft_cl_fm3:.3f} fm^-3 ({rho_soft_cl_fm3/0.17:.2f} rho0), "
      f"quantum(1.3x)={rho_soft_qm_fm3:.3f} fm^-3 ({rho_soft_qm_fm3/0.17:.2f} rho0)")
print(f"[2008.08436] r_hard=0.50 fm: p=0.34 -> {rho_hard_cl_fm3:.3f} fm^-3 ({rho_hard_cl_fm3/0.16:.2f} n0), "
      f"p=0.54 -> {rho_hard_mid_fm3:.3f} fm^-3 ({rho_hard_mid_fm3/0.16:.2f} n0), "
      f"p=0.74 -> {rho_hard_max_fm3:.3f} fm^-3 ({rho_hard_max_fm3/0.17:.2f} rho0 / {rho_hard_max_fm3/0.16:.2f} n0)")
assert abs(rho_soft_cl_fm3 / 0.17 - 1.39) < 0.02
assert abs(rho_hard_max_fm3 / 0.17 - 8.31) < 0.02

m_bfn = FiniteTIdylliQ(Lam=0.30, w=0.0, Nc=3.0, MN=0.94, mode='SNM')
def gAll_bfn(Th, mh):
    kF = np.sqrt(max(mh**2 - 0.94**2, 0.0))
    q_top = np.sqrt(max((max(mh, 0.94) + 40.0 * Th)**2 - 0.94**2, 0.0)) / 3.0
    pts_q = fermi_pts(kF, Th, 0.94, 3.0)
    return (27.0 / 0.30**2) * quad_split(lambda p: p * np.exp(-p / 0.30) * m_bfn.fFD(3.0 * p, Th, mh), 0.0, q_top, pts_q)

mu_sat_10 = optimize.brentq(lambda m: gAll_bfn(0.010, m) - 1.0, 0.94, 1.05, xtol=1e-13)
T_sat_MN = optimize.brentq(lambda t: gAll_bfn(t, 0.94) - 1.0, 0.01, 0.15, xtol=1e-13)
m_reg = FiniteTIdylliQ(Lam=0.30, w=0.05, nu=1.0, Nc=3.0, MN=0.94, mode='SNM')
r_an = m_reg.thermo(0.015, 1.05)
h = 1e-7
rTp, rTm = m_reg.thermo(0.015 + h, 1.05), m_reg.thermo(0.015 - h, 1.05)
rMp, rMm = m_reg.thermo(0.015, 1.05 + h), m_reg.thermo(0.015, 1.05 - h)
T_fd = ((rTp['eps'] - rTm['eps']) * (rMp['nB'] - rMm['nB']) - (rTp['nB'] - rTm['nB']) * (rMp['eps'] - rMm['eps'])) / \
       ((rTp['s'] - rTm['s']) * (rMp['nB'] - rMm['nB']) - (rTp['nB'] - rTm['nB']) * (rMp['s'] - rMm['s']))
mu_fd = ((rTp['s'] - rTm['s']) * (rMp['eps'] - rMm['eps']) - (rTp['eps'] - rTm['eps']) * (rMp['s'] - rMm['s'])) / \
        ((rTp['s'] - rTm['s']) * (rMp['nB'] - rMm['nB']) - (rTp['nB'] - rTm['nB']) * (rMp['s'] - rMm['s']))
dn = 1e-3 * N0
dT_m = 1e-4
r_np, r_nm = m_reg.solve(0.010, 3.0 * N0 + dn), m_reg.solve(0.010, 3.0 * N0 - dn)
r_tp, r_tm = m_reg.solve(0.010 + dT_m, 3.0 * N0), m_reg.solve(0.010 - dT_m, 3.0 * N0)
lhs_max = (r_np['s'] - r_nm['s']) / (2.0 * dn)
rhs_max = -(r_tp['muB'] - r_tm['muB']) / (2.0 * dT_m)
rel_max = abs(lhs_max - rhs_max) / abs(lhs_max)
print(f"[2604.00247] Fig.1: mu_sat(That=10 MeV)={mu_sat_10:.6f} GeV (paper: 0.9784), "
      f"T_sat(muhat=MN)={T_sat_MN:.6f} GeV (paper: 0.0621)")
print(f"[2604.00247] Analytical Jacobian err: |dT|={abs(r_an['T']-T_fd):.2e}, |dmuB|={abs(r_an['muB']-mu_fd):.2e}; "
      f"Maxwell rel err at (10 MeV, 3 n0)={rel_max:.2e}")
assert abs(mu_sat_10 - 0.9784) < 1e-4
assert abs(T_sat_MN - 0.0621) < 1e-4
assert abs(r_an['T'] - T_fd) < 1e-9 and abs(r_an['muB'] - mu_fd) < 1e-9
assert rel_max < 1e-4

M_SIG, M_OMG, M_RHO = 0.550, 0.783, 0.770
QQMC_PARAMS = {
    0.6: dict(g_sig=11.00, g_omg=7.47, g_rho=4.36, g2=22.78 * HBARC),
    0.7: dict(g_sig=10.49, g_omg=7.56, g_rho=4.36, g2=23.81 * HBARC),
    0.8: dict(g_sig=10.11, g_omg=7.65, g_rho=4.35, g2=24.65 * HBARC),
}

def setup_qqmc_vac(rp_fm, m=0.300, MN=0.939):
    rp = rp_fm / HBARC
    eps = optimize.brentq(lambda e: (11 * e + m) / ((3 * e + m) * (e**2 - m**2)) - rp**2, m + 1e-4, 5.0)
    a = np.sqrt(3.0 / (eps**2 - m**2))
    c = (eps - m)**2 * (eps + m) / 9.0
    Ecm = (77 * eps + 31 * m) / (3.0 * a**2 * (3 * eps + m)**2)
    Espin = MN - 3 * eps + Ecm
    Vs_g = np.linspace(-0.01, 0.70, 500)
    MN_g, a_g, lam_g, Gs_g = [], [], [], []
    for Vs in Vs_g:
        ms = m - Vs
        rhs = 3.0 * np.sqrt(c)
        es = optimize.brentq(lambda e: np.sqrt(e + ms) * (e - ms) - rhs, abs(ms) + 1e-10, 5.0, xtol=1e-14)
        ast = np.sqrt(3.0 / (es**2 - ms**2))
        lst = es + ms
        Ecms = (77 * es + 31 * ms) / (3.0 * ast**2 * (3 * es + ms)**2)
        MNs = 3 * es + Espin - Ecms
        Sst = (es + 3 * ms) / (3 * es + ms)
        dEcm = (1.0 / 27.0) * (
            2 * (es * Sst - ms) * (77 * es + 31 * ms) / (3 * es + ms)**2
            + (es**2 - ms**2) * (77 * Sst + 31) / (3 * es + ms)**2
            - 2 * (es**2 - ms**2) * (77 * es + 31 * ms) * (3 * Sst + 1) / (3 * es + ms)**3
        )
        MN_g.append(MNs); a_g.append(ast); lam_g.append(lst); Gs_g.append(Sst - dEcm)
    return dict(
        m=m, eps=eps, a=a, c=c, Espin=Espin,
        MN_spl=interpolate.CubicSpline(Vs_g, MN_g),
        a_spl=interpolate.CubicSpline(Vs_g, a_g),
        lam_spl=interpolate.CubicSpline(Vs_g, lam_g),
        Gs_spl=interpolate.CubicSpline(Vs_g, Gs_g),
    )

def phi_gauss_k(k, a, lam):
    kb = a * k / 3.0
    lb = a * lam
    return (a / 3.0) * (27.0 / np.sqrt(np.pi)) * (8.0 / (2.0 * lb**2 + 3.0)) * kb**2 * (lb**2 + kb**2) * np.exp(-kb**2)

print("[2512.04505/2603.19839] QQMC/GQ Tables 1-3 reproduction (rho0=0.15 fm^-3):")
qqmc_vacs = {}
for rp_fm, exp_MN0, exp_gq_snm, exp_qq_snm in [(0.6, 0.7765, 4.175, 3.594), (0.7, 0.7738, 2.526, 2.212), (0.8, 0.7711, 1.634, 1.459)]:
    vac = setup_qqmc_vac(rp_fm)
    qqmc_vacs[rp_fm] = vac
    par = QQMC_PARAMS[rp_fm]
    kF0 = (6.0 * np.pi**2 * RHO0_QQMC / 4.0)**(1.0 / 3.0)
    def sig_eq_T0(sig, kF, d_deg=4.0):
        Vs = (par['g_sig'] / 3.0) * sig
        MNs, Gs = float(vac['MN_spl'](Vs)), float(vac['Gs_spl'](Vs))
        rhos = (d_deg / (2.0 * np.pi**2)) * quad_gl(lambda k: k**2 * MNs / np.sqrt(k**2 + MNs**2), 0.0, kF)
        return (M_SIG**2 + par['g2'] * sig) * sig - par['g_sig'] * Gs * rhos
    s0 = optimize.brentq(lambda s: sig_eq_T0(s, kF0), 0.0, 0.15, xtol=1e-13)
    MN0 = float(vac['MN_spl']((par['g_sig'] / 3.0) * s0))
    lam0 = vac['eps'] + vac['m']
    k_gq_s = optimize.brentq(lambda kF: quad_gl(lambda k: phi_gauss_k(k, vac['a'], lam0), 0.0, kF) - 1.0, 0.05, 1.5, xtol=1e-13)
    k_gq_p = optimize.brentq(lambda kF: (2.0 / 3.0) * quad_gl(lambda k: phi_gauss_k(k, vac['a'], lam0), 0.0, kF) - 1.0, 0.05, 1.5, xtol=1e-13)
    rho_gq_s = (4.0 * k_gq_s**3 / (6.0 * np.pi**2)) / RHO0_QQMC
    rho_gq_p = (2.0 * k_gq_p**3 / (6.0 * np.pi**2)) / RHO0_QQMC
    def sat_qqmc(kF, d_deg, fac):
        sig = optimize.brentq(lambda s: sig_eq_T0(s, kF, d_deg), 0.0, 0.25, xtol=1e-12)
        Vs = (par['g_sig'] / 3.0) * sig
        ast, lst = float(vac['a_spl'](Vs)), float(vac['lam_spl'](Vs))
        return fac * quad_gl(lambda k: phi_gauss_k(k, ast, lst), 0.0, kF) - 1.0
    k_qq_s = optimize.brentq(lambda kF: sat_qqmc(kF, 4.0, 1.0), 0.10, 1.2, xtol=1e-12)
    k_qq_p = optimize.brentq(lambda kF: sat_qqmc(kF, 2.0, 2.0 / 3.0), 0.10, 1.4, xtol=1e-12)
    rho_qq_s = (4.0 * k_qq_s**3 / (6.0 * np.pi**2)) / RHO0_QQMC
    rho_qq_p = (2.0 * k_qq_p**3 / (6.0 * np.pi**2)) / RHO0_QQMC
    print(f"  rp={rp_fm:.1f} fm: MN*(rho0)={MN0*1000:.1f} MeV (paper:{exp_MN0*1000:.1f}), "
          f"GQ rho_sat/rho0={rho_gq_s:.3f}(SNM)/{rho_gq_p:.3f}(PNM), "
          f"QQMC rho_sat*/rho0={rho_qq_s:.3f}(SNM; paper:{exp_qq_snm:.3f})/{rho_qq_p:.3f}(PNM)")
    assert abs(MN0 - exp_MN0) < 0.001
    assert abs(rho_gq_s - exp_gq_snm) < 0.01
    assert abs(rho_qq_s - exp_qq_snm) < 0.01

kF_n0 = (6.0 * np.pi**2 * N0 / 4.0)**(1.0 / 3.0)
EF_n0 = np.sqrt(kF_n0**2 + 0.94**2)
T10 = 0.010
cV_n0 = (4.0 / 6.0) * kF_n0 * EF_n0 * T10
kap_N_n0 = (1.0 / 3.0) * cV_n0 * (kF_n0 / EF_n0)**2 / ((8.0 / 15.0) * EF_n0 * T10**2 * SIGMA_SB_SNM)
qF_5n0 = (3.0 * np.pi**2 * 0.5 * 5.0 * N0)**(1.0 / 3.0)
kap_Q_5n0 = (1.0 / 3.0) * (2.0 * qF_5n0**2 * T10) / ((4.0 * ZETA3 / np.pi**2) * 0.45 * T10)
print(f"[2004.14909] SNM kappa_N(n0, 10 MeV)={kap_N_n0:.6f} GeV^2 = {kap_N_n0*KAPPA_GEV2_TO_CGS:.2e} erg/(s cm K) "
      f"(sigma_eff={SIGMA_SB_SNM:.2f} GeV^-2 = {SIGMA_SB_SNM*HBARC**2*10:.1f} mb)")
print(f"[hep-ph/9401300] Massless 2-flavor quark kappa_Q(5 n0, alpha_s=0.45)={kap_Q_5n0:.4f} GeV^2 "
      f"= {kap_Q_5n0*KAPPA_GEV2_TO_CGS:.2e} erg/(s cm K) (T-independent for T << q_D)")


# ==============================================================================
# SECTION 2: EXACT THEOREMS FOR FINITE-T IDYLLIQ (2604.00247)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 2: ANALYTICAL FINITE-T IDYLLIQ THEOREMS (Z_T RENORMALIZATION, Nc SCALING, NON-ANALYTICITY)")
print("=" * 80)

print("Theorem 1: Generalized Sommerfeld temperature renormalization Z_T(n_B; w, nu=1) at T=0.05 MeV:")
for w_chk in (0.0, 0.05, 0.15):
    mc = FiniteTIdylliQ(Lam=0.30, w=w_chk, nu=1.0, Nc=3.0)
    errs = []
    for u in (1.5, 3.0, 6.0):
        r_num = mc.solve(0.00005, u * N0)
        r_an0 = ZT_analytic_T0(u * N0, Lam=0.30, w=w_chk, nu=1.0, Nc=3.0)
        ZT_num = r_num['T'] / r_num['That']
        rel = abs(ZT_num - r_an0['ZT']) / r_an0['ZT']
        errs.append((u, ZT_num, r_an0['ZT'], rel))
        assert rel < 2e-4
    print(f"  w={w_chk:.2f} GeV: " + ", ".join([f"u={u:.1f}: num={zn:.6f} vs thm={za:.6f} (rel={re:.1e})" for u, zn, za, re in errs]))

print("\nTheorem 1 (Asymptotic limit & Large-Nc separation scaling, Lam=0.30 GeV, Tc=158 MeV):")
for Nc_v in (3, 5, 7):
    ZT_inf = 1.0 + (Nc_v**3 - 1.0) * np.log(1.0 - 1.0 / Nc_v**3)
    n_big = (4.0 / (6.0 * np.pi**2)) * 1000.0**3
    ZT_big = ZT_analytic_T0(n_big, Lam=0.30, w=0.0, Nc=float(Nc_v))['ZT']
    x_sat = optimize.brentq(lambda x: Nc_v**3 * (1.0 - np.exp(-x) * (1.0 + x)) - 1.0, 1e-6, 5.0)
    n_sat_v = (4.0 / (6.0 * np.pi**2)) * (Nc_v * 0.30 * x_sat)**3
    muq_dec = 0.158 * np.sqrt(np.pi**2 * (2.0 * Nc_v + 2.0) / 6.0)
    n_deb_v = (4.0 / (6.0 * np.pi**2)) * muq_dec**3
    print(f"  Nc={Nc_v}: ZT(inf)={ZT_inf:.8f} (num@kF=1000:{ZT_big:.8f}), "
          f"s_Id/s_Q(inf)={Nc_v/ZT_inf:7.2f} (~2Nc^4={2*Nc_v**4}), "
          f"n_sat={n_sat_v/N0:.4f} n0, n_deb={n_deb_v/N0:.2f} n0, ratio={n_deb_v/n_sat_v:5.1f} (ratio/Nc^3={(n_deb_v/n_sat_v)/Nc_v**3:.3f})")
    assert abs(ZT_big - ZT_inf) < 2e-5

n_sat_10 = m_bfn.thermo(0.010, mu_sat_10)['nB']
r_b1 = m_bfn.solve(0.010, n_sat_10 - 2e-4 * N0)
r_b2 = m_bfn.solve(0.010, n_sat_10 - 4e-4 * N0)
ds_below_10 = ((r_b1['s'] - r_b2['s']) / (2e-4 * N0)) * (N0 / (0.010 * HBARC**2))
cV_below_10 = (0.010 * (m_bfn.solve(0.010 + 1e-5, n_sat_10 - 2e-4 * N0)['s'] - m_bfn.solve(0.010 - 1e-5, n_sat_10 - 2e-4 * N0)['s']) / 2e-5) / (0.010 * HBARC**2)
dn_lin = np.array([1e-5, 1e-4]) * N0
kbu_lin, dsT_lin, cV_lin = [], [], []
for dn_v in dn_lin:
    nB_v = n_sat_10 + dn_v
    r0 = m_bfn.solve(0.010, nB_v)
    rp = m_bfn.solve(0.010, nB_v + 0.05 * dn_v)
    rm = m_bfn.solve(0.010, nB_v - 0.05 * dn_v)
    rt_p = m_bfn.solve(0.010 + 1e-7, nB_v)
    rt_m = m_bfn.solve(0.010 - 1e-7, nB_v)
    kbu_lin.append(r0['kbu'])
    dsT_lin.append(((rp['s'] - rm['s']) / (0.10 * dn_v)) * (N0 / (0.010 * HBARC**2)))
    cV_lin.append((0.010 * (rt_p['s'] - rt_m['s']) / 2e-7) / (0.010 * HBARC**2))
p_kbu_lin = np.log(kbu_lin[1] / kbu_lin[0]) / np.log(10.0)
p_cV_lin = np.log(cV_lin[1] / cV_lin[0]) / np.log(10.0)

def gAll_1MeV(mh):
    kF = np.sqrt(max(mh**2 - 0.94**2, 0.0))
    q_top = np.sqrt(max((max(mh, 0.94) + 40.0 * 0.001)**2 - 0.94**2, 0.0)) / 3.0
    pts_q = fermi_pts(kF, 0.001, 0.94, 3.0)
    return (27.0 / 0.30**2) * quad_split(lambda p: p * np.exp(-p / 0.30) * m_bfn.fFD(3.0 * p, 0.001, mh), 0.0, q_top, pts_q)
mu_sat_1 = optimize.brentq(lambda mh: gAll_1MeV(mh) - 1.0, 0.94, 1.05, xtol=1e-13)
n_sat_1 = m_bfn.thermo(0.001, mu_sat_1)['nB']
dn_sq = np.array([1e-4, 1e-3, 1e-2]) * N0
kbu_sq, dsT_sq = [], []
for dn_v in dn_sq:
    nB_v = n_sat_1 + dn_v
    r0 = m_bfn.solve(0.001, nB_v)
    rp = m_bfn.solve(0.001, nB_v + 0.05 * dn_v)
    rm = m_bfn.solve(0.001, nB_v - 0.05 * dn_v)
    kbu_sq.append(r0['kbu'])
    dsT_sq.append(((rp['s'] - rm['s']) / (0.10 * dn_v)) * (N0 / (0.001 * HBARC**2)))
p_kbu_sq = np.polyfit(np.log(dn_sq / N0), np.log(kbu_sq), 1)[0]
p_dsT_sq = np.polyfit(np.log(dn_sq / N0), np.log(dsT_sq), 1)[0]
cV_reg_10 = (0.010 * (m_reg.solve(0.010 + 1e-5, n_sat_10 + 1e-3 * N0)['s'] - m_reg.solve(0.010 - 1e-5, n_sat_10 + 1e-3 * N0)['s']) / 2e-5) / (0.010 * HBARC**2)

print(f"\nTheorem 2 (Finite-T non-analyticity & Z_T self-regularization of unregularized 2604.00247):")
print(f"  T=10 MeV (n_sat={n_sat_10/N0:.5f} n0, dn << dn_cross ~ T^4): d(s/T)/du jumps {ds_below_10:.3f} -> {dsT_lin[0]:.2f} fm^-2;")
print(f"    k_bu ~ dn^{p_kbu_lin:+.3f} (theory +1), c_V/T drops {cV_below_10:.3f} -> {cV_lin[0]:.4f} (at 1e-5 n0) ~ dn^{p_cV_lin:+.3f} -> 0+ (theory +1)")
print(f"  T=1 MeV  (n_sat={n_sat_1/N0:.5f} n0, dn=1e-4..1e-2 >> dn_cross): k_bu ~ dn^{p_kbu_sq:+.3f} (theory +0.5), d(s/T)/du ~ dn^{p_dsT_sq:+.3f} (theory -0.5)")
print(f"  IR regulator w=0.05 GeV restores strictly positive c_V/T={cV_reg_10:.3f} fm^-2 at n_sat+1e-3 n0 (no c_V -> 0 collapse)")
assert abs(p_kbu_lin - 1.0) < 0.05 and abs(p_cV_lin - 1.0) < 0.05
assert cV_lin[0] < 0.02 and dsT_lin[0] > 10.0 * ds_below_10
assert abs(p_kbu_sq - 0.5) < 0.03 and abs(p_dsT_sq + 0.45) < 0.08
assert cV_reg_10 > 3.0


# ==============================================================================
# FAST 3-TEMPERATURE STENCIL ENGINE (EXACT 2ND-ORDER TRUE d(c_V)/dT & CACHING)
# ==============================================================================
GRID_CACHE = {}


def get_thermo_grids(model, T, us, mq=0.005, mode='SNM', fixed_bg_s=False):
    key = (model.Lam, model.w, model.nu, model.Nc, model.MN, model.mode, round(T, 8), mq, fixed_bg_s, len(us), round(float(us[0]), 4), round(float(us[-1]), 4))
    if key in GRID_CACHE:
        return GRID_CACHE[key]
    dT = 0.02 * T
    Ts = [T - dT, T, T + dT]
    gs = [None, None, None]
    rc_grid, rq_grid = [], []

    def solve_conf(T_ev, nB, g_hint=None):
        if not fixed_bg_s:
            return model.solve(T_ev, nB, g_hint)
        kF0 = (6.0 * np.pi**2 * nB / model.d)**(1.0 / 3.0)
        mh = optimize.brentq(
            lambda m: model.thermo(T_ev, m)['nB'] - nB,
            model.MN - 15.0 * T_ev, model.EB(model.Nc * kF0) + 2.0, xtol=1e-13
        )
        r = model.thermo(T_ev, mh)
        r['f'] = r['eps'] - T_ev * r['s']
        r['T'] = T_ev
        return r

    for u in us:
        nB = u * N0
        rcs = []
        for j, Tj in enumerate(Ts):
            r = solve_conf(Tj, nB, gs[j])
            gs[j] = [r['That'], r['muhat']]
            rcs.append(r)
        rqs = [quark_thermo(Tj, nB, mq=mq, Nc=model.Nc, mode=mode, B_bag=0.0) for Tj in Ts]
        rc_grid.append(rcs)
        rq_grid.append(rqs)
    GRID_CACHE[key] = (Ts, dT, rc_grid, rq_grid)
    return Ts, dT, rc_grid, rq_grid


def run_idylliq_two_stage(
    label, model, T, us, hard_mode='core', r_hard_fm=0.50, width_scale=0.50,
    mq=0.005, alpha_s=0.45, mode='SNM', Tc=0.158, delta_D=0.15,
    tau_T_mode='physT', fixed_bg_s=False, verbose_table=False, quiet=False
):
    Ts, dT, rc_grid, rq_grid = get_thermo_grids(model, T, us, mq=mq, mode=mode, fixed_bg_s=fixed_bg_s)
    nB_arr = us * N0
    Nc = model.Nc
    sigma_eff = SIGMA_SB_SNM if mode == 'SNM' else SIGMA_SB_PNM

    if hard_mode == 'core':
        v_c = (4.0 / 3.0) * np.pi * (r_hard_fm / HBARC)**3
        n_mid = 0.54 / v_c
    else:
        muq_c = Tc * np.sqrt(np.pi**2 * (2.0 * Nc + 2.0) / 6.0 * max(1.0 - (T / Tc)**2, 0.01))
        n_mid = (model.d / (6.0 * np.pi**2)) * max(muq_c**2 - mq**2, 0.01)**1.5
    idx_m = int(np.argmin(np.abs(nB_arr - n_mid)))
    B_bag = rc_grid[idx_m][1]['f'] - rq_grid[idx_m][1]['f']

    f_arr, sT_arr, cVT_arr, ZTeff_arr, as_arr = [], [], [], [], []
    wH_grid = []
    for i, u in enumerate(us):
        nB = u * N0
        rcs, rqs = rc_grid[i], rq_grid[i]
        if hard_mode == 'core':
            wH0, _ = wH_core(nB, r_hard_fm=r_hard_fm, width_scale=width_scale)
            wHs, dwHs = [wH0, wH0, wH0], [0.0, 0.0, 0.0]
        else:
            wHs, dwHs = [], []
            dmuq2_mid = (rqs[2]['mu_q']**2 - rqs[0]['mu_q']**2) / (2.0 * dT)
            for j, Tj in enumerate(Ts):
                # Since mu_q(T)^2 = mu_q(0)^2 - c*T^2 + O(T^4) at fixed n_B, d(mu_q^2)/dT scales linearly with T
                dmuq2_j = (Tj / T) * dmuq2_mid
                wh, dwh = wH_debye(Tj, rqs[j]['mu_q'], dmuq2_dT=dmuq2_j, Nc=Nc, Tc=Tc, delta_D=delta_D)
                wHs.append(wh)
                dwHs.append(dwh)
            # Check exact fixed-nB thermodynamic consistency s = -(df/dT)_nB on the 3-point stencil
            f_m = (1.0 - wHs[0]) * rcs[0]['f'] + wHs[0] * (rqs[0]['f'] + B_bag)
            f_p = (1.0 - wHs[2]) * rcs[2]['f'] + wHs[2] * (rqs[2]['f'] + B_bag)
            s_fd = -(f_p - f_m) / (2.0 * dT)
            s_an = (1.0 - wHs[1]) * rcs[1]['s'] + wHs[1] * rqs[1]['s'] - dwHs[1] * (rqs[1]['f'] + B_bag - rcs[1]['f'])
            assert abs(s_an - s_fd) / max(abs(s_fd), 1e-12) < 2.0e-3, f"Debye H2 Maxwell mismatch at u={u}: {s_an} vs {s_fd}"
        wH_grid.append(wHs)
        s_tots = [(1.0 - wHs[j]) * rcs[j]['s'] + wHs[j] * rqs[j]['s'] - dwHs[j] * (rqs[j]['f'] + B_bag - rcs[j]['f']) for j in range(3)]
        f_tot = (1.0 - wHs[1]) * rcs[1]['f'] + wHs[1] * (rqs[1]['f'] + B_bag)
        cV_tot = T * (s_tots[2] - s_tots[0]) / (2.0 * dT)
        f_arr.append(f_tot)
        sT_arr.append((s_tots[1] / T) / HBARC**2)
        cVT_arr.append((cV_tot / T) / HBARC**2)
        ZTeff_arr.append(rcs[1]['T'] / rcs[1]['That'])
        as_arr.append(cV_tot / s_tots[1])

    f_arr = np.array(f_arr); sT_arr = np.array(sT_arr); cVT_arr = np.array(cVT_arr)
    ZTeff_arr = np.array(ZTeff_arr); as_arr = np.array(as_arr)
    muB_arr = np.gradient(f_arr, nB_arr)
    P_arr = nB_arr * muB_arr - f_arr
    cs2_T = (nB_arr / muB_arr) * np.gradient(muB_arr, nB_arr)

    k_emt, k_par, k_mat = [], [], []
    a_k, a_k_par, a_k_mat = [], [], []
    DBh, DBh_par, DBh_mat = [], [], []
    DBein, DBein_par, DBein_mat = [], [], []
    DBkin, DBkin_par, DBkin_mat = [], [], []
    wH_arr, fq_par_arr, hfac_arr, efac_arr = [], [], [], []
    for i in range(len(us)):
        rcs, rqs, wHs = rc_grid[i], rq_grid[i], wH_grid[i]
        cVc_0 = T * (rcs[2]['s'] - rcs[0]['s']) / (2.0 * dT)
        dcVc_dT = (rcs[2]['s'] - rcs[0]['s']) / (2.0 * dT) + T * (rcs[2]['s'] - 2.0 * rcs[1]['s'] + rcs[0]['s']) / dT**2
        cVc = [cVc_0 - dT * dcVc_dT, cVc_0, cVc_0 + dT * dcVc_dT]
        cVq_0 = T * (rqs[2]['s'] - rqs[0]['s']) / (2.0 * dT)
        dcVq_dT = (rqs[2]['s'] - rqs[0]['s']) / (2.0 * dT) + T * (rqs[2]['s'] - 2.0 * rqs[1]['s'] + rqs[0]['s']) / dT**2
        cVq = [cVq_0 - dT * dcVq_dT, cVq_0, cVq_0 + dT * dcVq_dT]

        def eval_k(j):
            Tj = Ts[j]
            rc, rq, wH = rcs[j], rqs[j], wHs[j]
            Tc_ev = Tj if tau_T_mode == 'physT' else rc['That']
            itk_c = (8.0 / 15.0) * rc['E_th'] * Tc_ev**2 * sigma_eff
            itD_c = (2.0 / 9.0) * rc['E_th'] * Tc_ev**2 * sigma_eff
            kc = (1.0 / 3.0) * cVc[j] * rc['v2_th'] / itk_c
            Dc = (1.0 / 3.0) * rc['v2_th'] / itD_c
            qF = float(np.mean(rq['qF_list']))
            Eq = np.sqrt(qF**2 + mq**2)
            vq = qF / Eq
            qD = np.sqrt(4.0 * alpha_s / np.pi) * rq['mu_q']
            itk_q = (4.0 * ZETA3 / np.pi**2) * alpha_s * Tj
            itD_q = (16.0 / (3.0 * np.pi)) * alpha_s**2 * Tj * (1.81 * (Tj / qD)**(2.0 / 3.0) + (np.pi**3 / 12.0) * (Tj / qD))
            kq = (1.0 / 3.0) * cVq[j] * vq**2 / itk_q
            Dq = (1.0 / 3.0) * vq**2 / itD_q
            kE = emt3d(kc, kq, wH)
            kP = (1.0 - wH) * kc + wH * kq
            kM = (1.0 / 3.0) * ((1.0 - wH) * cVc[j] + wH * cVq[j]) * ((1.0 - wH) * rc['v2_th'] + wH * vq**2) / ((1.0 - wH) * itk_c + wH * itk_q)
            DkE = emt3d(Dc, Dq, wH)
            DkP = (1.0 - wH) * Dc + wH * Dq
            DkM = (1.0 / 3.0) * ((1.0 - wH) * rc['v2_th'] + wH * vq**2) / ((1.0 - wH) * itD_c + wH * itD_q)
            pv_eff = (1.0 - wH) * rc['kv_th'] + wH * qF * vq
            efac = 3.0 * muB_arr[i] * max(cs2_T[i], 1e-6) / pv_eff
            fq_par = (wH * kq) / kP
            return kE, kP, kM, DkE, DkP, DkM, efac, fq_par

        kEm, kPm, kMm, *_ = eval_k(0)
        kE0, kP0, kM0, DkE0, DkP0, DkM0, efac0, fq_par0 = eval_k(1)
        kEp, kPp, kMp, *_ = eval_k(2)
        ak = -(T / kE0) * (kEp - kEm) / (2.0 * dT)
        akP = -(T / kP0) * (kPp - kPm) / (2.0 * dT)
        akM = -(T / kM0) * (kMp - kMm) / (2.0 * dT)
        eps_tot = f_arr[i] + T * (sT_arr[i] * T * HBARC**2)
        w_enth = eps_tot + P_arr[i]
        hfac = (max(cs2_T[i], 1e-8) / w_enth) * T * HBARC
        wH_arr.append(wHs[1]); fq_par_arr.append(fq_par0)
        hfac_arr.append(hfac); efac_arr.append(efac0)
        k_emt.append(kE0); k_par.append(kP0); k_mat.append(kM0)
        a_k.append(ak); a_k_par.append(akP); a_k_mat.append(akM)
        DBh.append(hfac * kE0); DBh_par.append(hfac * kP0); DBh_mat.append(hfac * kM0)
        DBein.append(DkE0 * efac0 * HBARC); DBein_par.append(DkP0 * efac0 * HBARC); DBein_mat.append(DkM0 * efac0 * HBARC)
        DBkin.append(DkE0 * HBARC); DBkin_par.append(DkP0 * HBARC); DBkin_mat.append(DkM0 * HBARC)

    k_emt = np.array(k_emt); k_par = np.array(k_par); k_mat = np.array(k_mat)
    a_k = np.array(a_k); a_k_par = np.array(a_k_par); a_k_mat = np.array(a_k_mat)
    DBh = np.array(DBh); DBh_par = np.array(DBh_par); DBh_mat = np.array(DBh_mat)
    DBein = np.array(DBein); DBein_par = np.array(DBein_par); DBein_mat = np.array(DBein_mat)
    DBkin = np.array(DBkin); DBkin_par = np.array(DBkin_par); DBkin_mat = np.array(DBkin_mat)
    wH_arr = np.array(wH_arr); fq_par_arr = np.array(fq_par_arr)
    hfac_arr = np.array(hfac_arr); efac_arr = np.array(efac_arr)

    dsT = np.gradient(sT_arr, us); dcVT = np.gradient(cVT_arr, us)
    dlnk = np.gradient(np.log(k_emt), us); dlnkP = np.gradient(np.log(k_par), us); dlnkM = np.gradient(np.log(k_mat), us)
    dak = -np.gradient(a_k, us); dakP = -np.gradient(a_k_par, us); dakM = -np.gradient(a_k_mat, us)
    dlnDBh = np.gradient(np.log(DBh), us); dlnDBhP = np.gradient(np.log(DBh_par), us); dlnDBhM = np.gradient(np.log(DBh_mat), us)
    dlnDBe = np.gradient(np.log(DBein), us); dlnDBeP = np.gradient(np.log(DBein_par), us); dlnDBeM = np.gradient(np.log(DBein_mat), us)
    dlnDBk = np.gradient(np.log(DBkin), us); dlnDBkP = np.gradient(np.log(DBkin_par), us); dlnDBkM = np.gradient(np.log(DBkin_mat), us)
    dlnhfac = np.gradient(np.log(hfac_arr), us); dlnefac = np.gradient(np.log(efac_arr), us)

    mask = (us >= 1.05) & (us <= us[-4])
    idx = np.where(mask)[0]
    lm = lambda y: [(round(float(us[j]), 2), round(float(y[j]), 3)) for j in idx if y[j] > y[j - 1] and y[j] >= y[j + 1]]
    ln = lambda y: [(round(float(us[j]), 2), round(float(y[j]), 3)) for j in idx if y[j] < y[j - 1] and y[j] <= y[j + 1]]

    if not quiet:
        print(f"\n[{label}] cs2_T=[{cs2_T[3:-3].min():.3f}, {cs2_T[3:-3].max():.3f}] B={B_bag*1000/HBARC**3:+.1f} MeV/fm^3")
        print(f"  d(s/T)/du       MAX={lm(dsT)}  MIN={ln(dsT)}")
        print(f"  d(cV/T)/du      MAX={lm(dcVT)}  MIN={ln(dcVT)}")
        print(f"  dlnk(EMT)/du    MAX={lm(dlnk)}  MIN={ln(dlnk)}")
        print(f"  dlnk(par)/du    MAX={lm(dlnkP)}  MIN={ln(dlnkP)}")
        print(f"  dlnk(Mat)/du    MAX={lm(dlnkM)}  MIN={ln(dlnkM)}")
        print(f"  -d(a_k)/du      EMT={sorted(lm(dak), key=lambda z: -z[1])[:2]}  par={sorted(lm(dakP), key=lambda z: -z[1])[:2]}  Mat={sorted(lm(dakM), key=lambda z: -z[1])[:2]}")
        print(f"  dln(DBh)/du     EMT={lm(dlnDBh)}  par={lm(dlnDBhP)}  Mat={lm(dlnDBhM)}")
        print(f"  dln(DBEin)/du   EMT={lm(dlnDBe)}  par={lm(dlnDBeP)}  Mat={lm(dlnDBeM)}")
        print(f"  dln(DBkin)/du   EMT={lm(dlnDBk)}  par={lm(dlnDBkP)}  Mat={lm(dlnDBkM)}")

    if verbose_table:
        print(f"  Thermo factors  dln(cs2/w_enth) MAX={lm(dlnhfac)} | dln(3muB*cs2/<kv>) MAX={lm(dlnefac)}")
        print("\n  Detailed benchmark profile — Table 1 (u = n_B/n_0):")
        print("    u    Z_Teff  s/T    cV/T   a_s   k_EMT    k_par    k_Mat    a_k    DB_hyd   DB_Ein   DB_kin   cs2_T")
        for u_p in (0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 3.0, 4.0, 5.0, 5.8, 6.4, 7.2, 8.0, 10.0):
            j = int(np.argmin(np.abs(us - u_p)))
            print(f"  {us[j]:4.1f}  {ZTeff_arr[j]:6.3f} {sT_arr[j]:6.2f} {cVT_arr[j]:6.2f} {as_arr[j]:5.3f} "
                  f"{k_emt[j]:8.5f} {k_par[j]:8.5f} {k_mat[j]:8.5f} {a_k[j]:6.3f} "
                  f"{DBh[j]:8.5f} {DBein[j]:8.4f} {DBkin[j]:8.4f} {cs2_T[j]:6.3f}")
        print("\n  Detailed parallel-mixing profile — Table 1B (u = n_B/n_0):")
        print("    u     w_H   wH*kQ/kP  dlnk_par  dlnk_EMT  a_k,par  DBh_par   DBe_par   DBk_par  dlnDBh_P dlnDBe_P dlnDBk_P")
        for u_p in (0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 3.0, 4.0, 5.0, 5.6, 6.4, 7.2, 8.0, 10.0):
            j = int(np.argmin(np.abs(us - u_p)))
            print(f"  {us[j]:4.1f}  {wH_arr[j]:6.4f}   {fq_par_arr[j]:6.4f}  {dlnkP[j]:+8.4f}  {dlnk[j]:+8.4f}  "
                  f"{a_k_par[j]:7.4f}  {DBh_par[j]:8.5f} {DBein_par[j]:9.4f} {DBkin_par[j]:8.4f} "
                  f"{dlnDBhP[j]:+8.4f} {dlnDBeP[j]:+8.4f} {dlnDBkP[j]:+8.4f}")

    return dict(
        us=us, wH=wH_arr, sT=sT_arr, cVT=cVT_arr, k_emt=k_emt, k_par=k_par, k_mat=k_mat,
        a_k=a_k, a_k_par=a_k_par, DBh=DBh, DBh_par=DBh_par, DBein=DBein, DBein_par=DBein_par,
        DBkin=DBkin, DBkin_par=DBkin_par, cs2_T=cs2_T,
        dlnk=dlnk, dlnkP=dlnkP, dlnkM=dlnkM, dak=dak,
        lm_dsT=lm(dsT), ln_dsT=ln(dsT), lm_dlnk=lm(dlnk), ln_dlnk=ln(dlnk),
        lm_dlnkP=lm(dlnkP), ln_dlnkP=ln(dlnkP), lm_dlnkM=lm(dlnkM), ln_dlnkM=ln(dlnkM),
        lm_dak=sorted(lm(dak), key=lambda z: -z[1])[:2],
        lm_DBh=lm(dlnDBh), lm_DBhP=lm(dlnDBhP), lm_DBe=lm(dlnDBe), lm_DBeP=lm(dlnDBeP),
        lm_DBk=lm(dlnDBk), lm_DBkP=lm(dlnDBkP), lm_DBkM=lm(dlnDBkM),
    )


# ==============================================================================
# SECTION 3: BENCHMARK TWO-STAGE PROFILES, PARALLEL-MIXING AUDIT & EMT THRESHOLDS
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 3: BENCHMARK TWO-STAGE PROFILES, PARALLEL-MIXING AUDIT & w_H = 1/3, 2/3 THRESHOLDS")
print("=" * 80)

m_std = FiniteTIdylliQ(Lam=0.30, w=0.05, nu=1.0, Nc=3.0, mode='SNM')
us_bench = np.concatenate([np.arange(0.6, 2.65, 0.1), np.arange(2.8, 10.65, 0.2)])
res_bench = run_idylliq_two_stage(
    "BENCHMARK Core H1 T=10 MeV (Lam=0.30, w=0.05, rH=0.50, ws=0.50, SNM)",
    m_std, 0.010, us_bench, hard_mode='core', r_hard_fm=0.50, width_scale=0.50, verbose_table=True
)
assert res_bench['cs2_T'][3:-3].min() > 0.0 and res_bench['cs2_T'][3:-3].max() < 1.0
# Verify parallel-mixing behavior at T=10 MeV benchmark (Request 1):
assert len(res_bench['lm_dlnkP']) == 1 and abs(res_bench['lm_dlnkP'][0][0] - 1.4) < 0.05
assert len(res_bench['lm_DBkP']) == 0
assert [p[0] for p in res_bench['lm_DBhP'][:2]] == [1.2, 4.6]
assert [p[0] for p in res_bench['lm_DBeP'][:2]] == [1.2, 4.6]

print("\nAnalytical Bruggeman EMT thresholds in H1 tanh window (w_H=1/3: quark percolation; w_H=2/3: confined disconnection):")
for ws_val in (0.50, 0.60):
    dp_val = ws_val * (0.74 - 0.34)
    p13 = 0.54 - dp_val * 0.5 * np.log(2.0)
    p23 = 0.54 + dp_val * 0.5 * np.log(2.0)
    print(f"  Delta_p={dp_val:.2f}: p(w_H=1/3)={p13:.6f}, p_mid={0.54:.6f}, p(w_H=2/3)={p23:.6f}")
    for rH in (0.50, 0.45, 0.55):
        u13 = h1_threshold_u(1.0 / 3.0, r_hard_fm=rH, width_scale=ws_val)
        u12 = h1_threshold_u(0.5, r_hard_fm=rH, width_scale=ws_val)
        u23 = h1_threshold_u(2.0 / 3.0, r_hard_fm=rH, width_scale=ws_val)
        print(f"    r_hard={rH:.2f} fm: n(w_H=1/3)={u13:.2f} n0, n_H(w_H=1/2)={u12:.2f} n0, n(w_H=2/3)={u23:.2f} n0")

assert abs(h1_threshold_u(1.0 / 3.0, 0.50, width_scale=0.50) - 5.6184) < 1e-3
assert abs(h1_threshold_u(1.0 / 3.0, 0.45, width_scale=0.50) - 7.7070) < 1e-3
assert abs(h1_threshold_u(1.0 / 3.0, 0.55, width_scale=0.50) - 4.2212) < 1e-3
assert abs(h1_threshold_u(2.0 / 3.0, 0.50, width_scale=0.50) - 7.2732) < 1e-3

print("\nFine-grid (du=0.02 n0) verification of T=10 MeV kappa_EMT & alpha_kappa hard peaks vs w_H=1/3:")
for rH, lo_u, hi_u in ((0.50, 5.2, 6.0), (0.45, 7.3, 8.1), (0.55, 3.8, 4.6)):
    us_f = np.arange(lo_u, hi_u + 1e-9, 0.02)
    rf = run_idylliq_two_stage(f"Fine rH={rH:.2f}", m_std, 0.010, us_f, r_hard_fm=rH, width_scale=0.50, quiet=True)
    j_k = 2 + int(np.argmax(rf['dlnk'][2:-2]))
    j_a = 2 + int(np.argmax(rf['dak'][2:-2]))
    u13 = h1_threshold_u(1.0 / 3.0, r_hard_fm=rH, width_scale=0.50)
    print(f"  r_hard={rH:.2f} fm: exact n(w_H=1/3)={u13:.2f} n0 | fine dlnk_EMT max={us_f[j_k]:.2f} n0 (w_H={rf['wH'][j_k]:.4f}) | fine -da_k max={us_f[j_a]:.2f} n0 (w_H={rf['wH'][j_a]:.4f})")
    assert abs(us_f[j_k] - u13) < 0.05
    assert abs(us_f[j_a] - u13) < 0.03

nH_std = 0.54 / ((4.0 / 3.0) * np.pi * (0.50 / HBARC)**3)
def log_k_ratio(T_MeV, alpha_s=0.45):
    T_v = T_MeV * 1e-3
    dT_v = 0.02 * T_v
    rc, rcp, rcm = m_std.solve(T_v, nH_std), m_std.solve(T_v + dT_v, nH_std), m_std.solve(T_v - dT_v, nH_std)
    cVc = T_v * (rcp['s'] - rcm['s']) / (2.0 * dT_v)
    kc = (1.0 / 3.0) * cVc * rc['v2_th'] / ((8.0 / 15.0) * rc['E_th'] * T_v**2 * SIGMA_SB_SNM)
    rq, rqp, rqm = quark_thermo(T_v, nH_std), quark_thermo(T_v + dT_v, nH_std), quark_thermo(T_v - dT_v, nH_std)
    cVq = T_v * (rqp['s'] - rqm['s']) / (2.0 * dT_v)
    qF = float(np.mean(rq['qF_list']))
    vq = qF / np.sqrt(qF**2 + 0.005**2)
    kq = (1.0 / 3.0) * cVq * vq**2 / ((4.0 * ZETA3 / np.pi**2) * alpha_s * T_v)
    return np.log(kc / kq)

Tcross_030 = optimize.brentq(lambda t: log_k_ratio(t, 0.30), 0.05, 5.0, xtol=1e-4)
Tcross_045 = optimize.brentq(lambda t: log_k_ratio(t, 0.45), 0.05, 5.0, xtol=1e-4)
Tcross_060 = optimize.brentq(lambda t: log_k_ratio(t, 0.60), 0.05, 5.0, xtol=1e-4)
print(f"\nThermal-conductivity sign-reversal blind spot T_cross^(kappa) at n_H={nH_std/N0:.2f} n0:")
print(f"  alpha_s=0.30 -> {Tcross_030:.4f} MeV | alpha_s=0.45 -> {Tcross_045:.4f} MeV | alpha_s=0.60 -> {Tcross_060:.4f} MeV")


# ==============================================================================
# SECTION 4: TEMPERATURE SWEEP (CORE H1) & OPPOSITE THERMAL DRIFT (DEBYE H2)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 4: TEMPERATURE REGIMES (CORE H1, ORDERING INVERSION AUDIT) & OPPOSITE THERMAL DRIFT (DEBYE H2)")
print("=" * 80)

nH_u = nH_std / N0
t_results = {}
for T_MeV in (0.05, 0.2, 0.356, 0.5, 1.0, 2.0, 5.0, 20.0):
    rT = run_idylliq_two_stage(f"Core H1 T={T_MeV} MeV", m_std, T_MeV * 1e-3, us_bench, hard_mode='core', width_scale=0.50)
    assert rT['cs2_T'][3:-3].min() > 0.0 and rT['cs2_T'][3:-3].max() < 1.0
    t_results[T_MeV] = rT

# Verify Request 2 ordering inversion explicitly:
# For T = 0.05 and 0.2 MeV (< T_cross^kappa): kappa_EMT and alpha_kappa lie ABOVE n_H = 6.45 n0, while D_B remains BELOW n_H:
assert t_results[0.05]['ln_dlnk'][0][0] == 7.4 and t_results[0.05]['ln_dlnk'][0][0] > nH_u
assert t_results[0.2]['ln_dlnk'][0][0] == 8.0 and t_results[0.2]['ln_dlnk'][0][0] > nH_u
assert t_results[0.05]['lm_dak'][0][0] == 7.2 and t_results[0.05]['lm_dak'][0][0] > nH_u
assert t_results[0.2]['lm_dak'][0][0] == 6.8 and t_results[0.2]['lm_dak'][0][0] > nH_u
assert t_results[0.05]['lm_DBh'][1][0] < nH_u and t_results[0.05]['lm_DBe'][1][0] < nH_u
assert t_results[0.2]['lm_DBh'][1][0] < nH_u and t_results[0.2]['lm_DBe'][1][0] < nH_u
# In the blind-spot band T in [0.356, 1.0] MeV: dlnk_EMT has NO interior hard extremum, while alpha_kappa crosses n_H (~6.4 at 0.356 -> 6.2 at 0.5 -> 5.8 at 1.0):
for Tb in (0.356, 0.5, 1.0):
    assert len(t_results[Tb]['lm_dlnk']) == 1 and len(t_results[Tb]['ln_dlnk']) == 0
    assert len(t_results[Tb]['lm_dlnkP']) == 1 and len(t_results[Tb]['ln_dlnkP']) == 0
assert t_results[0.356]['lm_dak'][0][0] == 6.4
assert t_results[0.5]['lm_dak'][0][0] == 6.2 < nH_u
assert t_results[1.0]['lm_dak'][0][0] == 5.8 < nH_u
# For T >= 2.0 MeV: kappa_EMT, alpha_kappa, and D_B all lie strictly BELOW n_H = 6.45 n0, while kappa_par has NO hard max:
for Tw in (2.0, 5.0, 20.0):
    assert t_results[Tw]['lm_dlnk'][1][0] < nH_u
    assert t_results[Tw]['lm_dak'][0][0] < nH_u
    assert t_results[Tw]['lm_DBh'][1][0] < nH_u and t_results[Tw]['lm_DBe'][1][0] < nH_u
    assert len(t_results[Tw]['lm_dlnkP']) == 1
# Fine blind-spot boundary check for kappa_EMT hard extremum (T in [0.20, 1.9] MeV)
bs_scan = {}
for T_chk in (0.21, 0.25, 0.30, 1.5, 1.8, 1.9):
    rc_chk = run_idylliq_two_stage(f"Blind-spot check T={T_chk} MeV", m_std, T_chk * 1e-3, us_bench, hard_mode='core', width_scale=0.50, quiet=True)
    bs_scan[T_chk] = (rc_chk['lm_dlnk'], rc_chk['ln_dlnk'], rc_chk['lm_dak'])
print(f"\nTemperature-dependent ordering inversion & blind-spot audit around T_cross^(kappa)={Tcross_045:.3f} MeV (n_H={nH_u:.2f} n0):")
print("  T < T_cross (0.05, 0.20 MeV): n_hard(D_B) < n_H < n_hard(alpha_k=7.2, 6.8) < n_hard(k_EMT=7.4, 8.0) [w_H -> 2/3 at 7.27 n0]")
print(f"  Fine cold-to-warm boundary:   T=0.21 MIN={bs_scan[0.21][1]}, T=0.25 MIN={bs_scan[0.25][1]}, T=0.30 MIN={bs_scan[0.30][1]} | "
      f"T=1.5 MAX={bs_scan[1.5][0]}, T=1.8 MAX={bs_scan[1.8][0]}, T=1.9 MAX={bs_scan[1.9][0]}")
print("  T in [0.356, 1.8] MeV:        k_EMT has no interior hard extremum (negative min already reaches 0 at T=0.21, vanishes above 0.30; warm hard max returns at T=1.9 MeV)")
print("  T >= 1.9 MeV (2..20 MeV):     n_hard(k_EMT, alpha_k, D_B) < n_H (locking to w_H=1/3 at 5.62 n0 for T >= 5 MeV)")

us_deb = np.concatenate([np.arange(0.6, 2.65, 0.1), np.arange(2.8, 14.25, 0.2)])
deb_soft, deb_hard, deb_hard_val = [], [], []
for T_MeV in (5.0, 10.0, 20.0, 30.0):
    rD = run_idylliq_two_stage(f"Debye H2 T={T_MeV} MeV (Tc=158)", m_std, T_MeV * 1e-3, us_deb, hard_mode='debye', Tc=0.158, delta_D=0.15)
    assert rD['cs2_T'][3:-3].min() > 0.0 and rD['cs2_T'][3:-3].max() < 1.0
    assert len(rD['lm_dlnkP']) == 1  # Parallel mixing lacks hard peak in Debye H2 as well
    u13_deb = float(np.interp(1.0 / 3.0, rD['wH'], us_deb))
    u12_deb = float(np.interp(0.5, rD['wH'], us_deb))
    print(f"    Debye H2 w_H thresholds: u(w_H=1/3)={u13_deb:.2f} n0, u(w_H=1/2)={u12_deb:.2f} n0")
    deb_soft.append(rD['lm_dlnk'][0][0])
    deb_hard.append(rD['ln_dsT'][-1][0])
    deb_hard_val.append(rD['ln_dsT'][-1][1])
assert deb_soft[-1] > deb_soft[0] and deb_hard[-1] < deb_hard[0]
print(f"\nOpposite thermal drift confirmed (Debye H2, exact fixed-nB dwH/dT, T=5->30 MeV): "
      f"soft {deb_soft[0]}->{deb_soft[-1]} n0 (UP), hard(s/T) min {deb_hard[0]} ({deb_hard_val[0]:+.3f})->{deb_hard[-1]} ({deb_hard_val[-1]:+.3f}) n0 (DOWN; flips positive at T>=20 MeV)")


# ==============================================================================
# SECTION 5: PHYSICAL-INPUT SENSITIVITY, SMEARING BOUNDARY & CONTROLS (T=10 MeV)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 5: PHYSICAL INPUTS, SMEARING THRESHOLDS & STRUCTURAL CONTROLS (T=10 MeV)")
print("=" * 80)

for Lam in (0.35, 0.40):
    rL = run_idylliq_two_stage(f"Lam={Lam:.2f} GeV (w=0.05, rH=0.50)", FiniteTIdylliQ(Lam=Lam, w=0.05), 0.010, us_bench, width_scale=0.50)
    assert rL['cs2_T'][3:-3].min() > 0.0 and rL['cs2_T'][3:-3].max() < 1.0

for w_reg, ws_use in ((0.10, 0.50), (0.15, 0.50), (0.25, 0.60), (0.30, 0.60)):
    rW = run_idylliq_two_stage(f"w={w_reg:.2f} GeV (Lam=0.30, ws={ws_use:.2f})", FiniteTIdylliQ(Lam=0.30, w=w_reg), 0.010, us_bench, width_scale=ws_use)
    assert rW['cs2_T'][3:-3].min() > 0.0 and rW['cs2_T'][3:-3].max() < 1.0

us_r45 = np.concatenate([np.arange(0.6, 2.65, 0.1), np.arange(2.8, 13.45, 0.2)])
rR45 = run_idylliq_two_stage("r_hard=0.45 fm (Lam=0.30, w=0.05)", m_std, 0.010, us_r45, r_hard_fm=0.45, width_scale=0.50)
assert rR45['cs2_T'][3:-3].min() > 0.0 and rR45['cs2_T'][3:-3].max() < 1.0
assert len(rR45['lm_dlnkP']) == 1 and len(rR45['lm_DBkP']) == 0
rR55 = run_idylliq_two_stage("r_hard=0.55 fm (Lam=0.30, w=0.05)", m_std, 0.010, us_bench, r_hard_fm=0.55, width_scale=0.50)
assert rR55['cs2_T'][3:-3].min() > 0.0 and rR55['cs2_T'][3:-3].max() < 1.0
assert len(rR55['lm_dlnkP']) == 1 and all(p[0] < 2.0 for p in rR55['lm_DBkP'])
for als in (0.30, 0.60):
    run_idylliq_two_stage(f"alpha_s={als:.2f} (Lam=0.30, w=0.05)", m_std, 0.010, us_bench, alpha_s=als, width_scale=0.50)

r_pnm = run_idylliq_two_stage("PNM (Lam=0.35, w=0.05, rH=0.50)", FiniteTIdylliQ(Lam=0.35, w=0.05, mode='PNM'), 0.010, us_bench, mode='PNM', width_scale=0.50)
assert r_pnm['cs2_T'][3:-3].min() > 0.0 and r_pnm['cs2_T'][3:-3].max() < 1.0

run_idylliq_two_stage("Control A: No-ZT (That=T, Lam=0.30, w=0.05)", m_std, 0.010, us_bench, fixed_bg_s=True, width_scale=0.50)
run_idylliq_two_stage("Control B: Constituent mq=313 MeV (ws=0.60)", m_std, 0.010, us_bench, mq=0.94 / 3.0, width_scale=0.60)
run_idylliq_two_stage("Control C: tau(That) relaxation variant", m_std, 0.010, us_bench, tau_T_mode='That', width_scale=0.50)


# ==============================================================================
# SECTION 6: INDEPENDENT INTERACTING MODEL — FINITE-T REGULATED QQMC (2603.19839 / 2611.40584)
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 6: RELATIVISTIC INTERACTING FINITE-T QQMC + CORE PERCOLATION (QMC VECTOR COUPLING)")
print("=" * 80)

def qqmc_eval(nB, That, vac, par, w, nu, mode, st_g=None):
    d_deg = 4.0 if mode == 'SNM' else 2.0
    fac_iso = 1.0 if mode == 'SNM' else 2.0 / 3.0
    inv_Nc3 = 1.0 / (fac_iso * 27.0)
    pref = d_deg / (2.0 * np.pi**2)
    kF0 = (6.0 * np.pi**2 * nB / d_deg)**(1.0 / 3.0)
    MN_spl, a_spl, lam_spl, Gs_spl = vac['MN_spl'], vac['a_spl'], vac['lam_spl'], vac['Gs_spl']
    gs3 = par['g_sig'] / 3.0

    def nm_fast(sig):
        Vs = gs3 * sig
        return float(MN_spl(Vs)), float(a_spl(Vs)), float(lam_spl(Vs)), float(Gs_spl(Vs))

    def res_unsat(x):
        sig, mu = x
        if sig < -1e-4 or sig > 0.18:
            return [1e5, 1e5]
        MNs, _, _, Gs = nm_fast(max(sig, 0.0))
        Est = lambda k: np.sqrt(k**2 + MNs**2)
        fFD = lambda k: 1.0 / (np.exp(np.clip((Est(k) - mu) / That, -500.0, 500.0)) + 1.0)
        kF = np.sqrt(max(mu**2 - MNs**2, 0.0))
        ktop = np.sqrt(max((max(mu, MNs) + 34.0 * That)**2 - MNs**2, 0.0))
        pts = fermi_pts(kF, That, MNs, 1.0)
        nb_v = pref * quad_split(lambda k: k**2 * fFD(k), 0.0, ktop, pts)
        rhos = pref * quad_split(lambda k: k**2 * (MNs / Est(k)) * fFD(k), 0.0, ktop, pts)
        return [(nb_v - nB) / nB, ((M_SIG**2 + par['g2'] * sig) * sig - par['g_sig'] * Gs * rhos) * 100.0]

    def gAll_of(sig, mu):
        MNs, ast, lst, _ = nm_fast(sig)
        Est = lambda k: np.sqrt(k**2 + MNs**2)
        fFD = lambda k: 1.0 / (np.exp(np.clip((Est(k) - mu) / That, -500.0, 500.0)) + 1.0)
        kF = np.sqrt(max(mu**2 - MNs**2, 0.0))
        ktop = np.sqrt(max((max(mu, MNs) + 34.0 * That)**2 - MNs**2, 0.0))
        pts = fermi_pts(kF, That, MNs, 1.0)
        return fac_iso * quad_split(lambda k: phi_gauss_k(k, ast, lst) * fFD(k), 0.0, ktop, pts)

    sig0, mu0, kb0 = st_g if st_g is not None else (0.025, np.sqrt(kF0**2 + 0.78**2), 0.0)
    if kb0 <= 1e-6:
        su = optimize.root(res_unsat, [sig0, mu0], method='hybr', tol=1e-11)
        if su.success and max(abs(v) for v in res_unsat(su.x)) < 1e-8:
            if gAll_of(su.x[0], su.x[1]) <= 1.0:
                return _qqmc_pack(nB, That, float(su.x[0]), float(su.x[1]), 0.0, vac, par, mode)
            sig0, mu0 = float(su.x[0]), float(su.x[1])

    def res_sat(x):
        sig, mu, lkb = x
        if sig < 0.0 or sig > 0.18 or lkb < -14.0 or lkb > 2.5:
            return [1e5, 1e5, 1e5]
        kb = np.exp(lkb)
        MNs, ast, lst, Gs = nm_fast(sig)
        Est = lambda k: np.sqrt(k**2 + MNs**2)
        fFD = lambda k: 1.0 / (np.exp(np.clip((Est(k) - mu) / That, -500.0, 500.0)) + 1.0)
        kF = np.sqrt(max(mu**2 - MNs**2, 0.0))
        ktop = np.sqrt(max((max(mu, MNs) + 34.0 * That)**2 - MNs**2, 0.0))
        kmax = max(ktop, kb + 0.05)
        pts = fermi_pts(kF, That, MNs, 1.0)
        gAll = fac_iso * quad_split(lambda k: phi_gauss_k(k, ast, lst) * fFD(k), 0.0, ktop, pts)
        dbu = fac_iso * quad_split(lambda k: phi_gauss_k(k, ast, lst) * (fFD(k) - inv_Nc3), 0.0, kb, pts)
        alp = 1.0 + (w / kb)**nu if w > 0.0 else 1.0
        nb_v = pref * inv_Nc3 * kb**3 / 3.0 + pref * quad_split(lambda k: k**2 * fFD(k), kb, kmax, pts)
        rhos = pref * inv_Nc3 * quad_gl(lambda k: k**2 * (MNs / Est(k)), 0.0, kb) \
             + pref * quad_split(lambda k: k**2 * (MNs / Est(k)) * fFD(k), kb, kmax, pts)
        return [(nb_v - nB) / nB, ((M_SIG**2 + par['g2'] * sig) * sig - par['g_sig'] * Gs * rhos) * 100.0, gAll - alp * dbu - 1.0]

    s3 = optimize.root(res_sat, [sig0, mu0, np.log(max(kb0, 0.03))], method='hybr', tol=1e-11)
    if s3.success and max(abs(v) for v in res_sat(s3.x)) < 1e-7:
        return _qqmc_pack(nB, That, float(s3.x[0]), float(s3.x[1]), float(np.exp(s3.x[2])), vac, par, mode)
    su = optimize.root(res_unsat, [sig0, mu0], method='hybr', tol=1e-11)
    if su.success and max(abs(v) for v in res_unsat(su.x)) < 1e-8 and gAll_of(su.x[0], su.x[1]) <= 1.0:
        return _qqmc_pack(nB, That, float(su.x[0]), float(su.x[1]), 0.0, vac, par, mode)
    for ltry in (-4.0, -2.0, -1.0, -0.3):
        s3 = optimize.root(res_sat, [sig0, mu0, ltry], method='hybr', tol=1e-10)
        if s3.success and max(abs(v) for v in res_sat(s3.x)) < 1e-6:
            return _qqmc_pack(nB, That, float(s3.x[0]), float(s3.x[1]), float(np.exp(s3.x[2])), vac, par, mode)
    raise RuntimeError(f"QQMC failed at u={nB/N0:.2f}, That={That:.5f}")

def _qqmc_pack(nB, That, sig, mu, kb, vac, par, mode):
    d_deg = 4.0 if mode == 'SNM' else 2.0
    fac_iso = 1.0 if mode == 'SNM' else 2.0 / 3.0
    inv_Nc3 = 1.0 / (fac_iso * 27.0)
    pref = d_deg / (2.0 * np.pi**2)
    MNs = float(vac['MN_spl']((par['g_sig'] / 3.0) * sig))
    Est = lambda k: np.sqrt(k**2 + MNs**2)
    fFD = lambda k: 1.0 / (np.exp(np.clip((Est(k) - mu) / That, -500.0, 500.0)) + 1.0)
    def f1mf(k):
        x = np.abs((Est(k) - mu) / That); out = np.zeros_like(x); m = x < 45.0; ex = np.exp(-x[m]); out[m] = ex / (1.0 + ex)**2; return out
    def s_sh(k):
        x = np.abs((Est(k) - mu) / That); out = np.zeros_like(x); m = x < 45.0; xm = x[m]
        out[m] = k[m]**2 * (np.log1p(np.exp(-xm)) + xm / (np.exp(xm) + 1.0)); return out
    def s_bu(k):
        x = (Est(k) - mu) / That; out = np.zeros_like(x); mm = (x > -45.0) & (x < 45.0); mh = x >= 45.0
        ex = np.exp(x[mm]); out[mm] = k[mm]**2 * ((1.0 + ex) * np.log1p(ex) - x[mm] * ex); out[mh] = k[mh]**2 * (x[mh] + 1.0); return out
    kF = np.sqrt(max(mu**2 - MNs**2, 0.0))
    ktop = np.sqrt(max((max(mu, MNs) + 34.0 * That)**2 - MNs**2, 0.0))
    kmax = max(ktop, kb + 0.05)
    pts = fermi_pts(kF, That, MNs, 1.0)
    eps_kin = pref * inv_Nc3 * quad_gl(lambda k: k**2 * Est(k), 0.0, kb) + pref * quad_split(lambda k: k**2 * Est(k) * fFD(k), kb, kmax, pts)
    s = (pref * inv_Nc3 * quad_split(s_bu, 0.0, kb, pts) if kb > 0.0 else 0.0) + pref * quad_split(s_sh, kb, kmax, pts)
    w_th = quad_split(lambda k: k**2 * f1mf(k), kb, kmax, pts)
    v2_th = quad_split(lambda k: k**2 * (k / Est(k))**2 * f1mf(k), kb, kmax, pts) / max(w_th, 1e-30)
    E_th = quad_split(lambda k: k**2 * Est(k) * f1mf(k), kb, kmax, pts) / max(w_th, 1e-30)
    kv_th = quad_split(lambda k: k**2 * (k**2 / Est(k)) * f1mf(k), kb, kmax, pts) / max(w_th, 1e-30)
    eps_vec = 0.5 * (par['g_omg'] / M_OMG)**2 * nB**2 + (0.5 * (par['g_rho'] / M_RHO)**2 * nB**2 if mode == 'PNM' else 0.0)
    eps_tot = eps_kin + 0.5 * M_SIG**2 * sig**2 + (1.0 / 3.0) * par['g2'] * sig**3 + eps_vec
    return dict(nB=nB, That=That, mu=mu, sig=sig, kb=kb, kF=kF, eps=eps_tot, s=s, MN_st=MNs, v2_th=v2_th, E_th=E_th, kv_th=kv_th)

def qqmc_T(nB, That, vac, par, w, nu, mode, st_g=None):
    r0 = qqmc_eval(nB, That, vac, par, w, nu, mode, st_g)
    if r0['kb'] == 0.0:
        r0['T'] = That
        return r0
    hT = max(1e-5, 2e-3 * That)
    g0 = (r0['sig'], r0['mu'], r0['kb'])
    rp = qqmc_eval(nB, That + hT, vac, par, w, nu, mode, g0)
    rm = qqmc_eval(nB, That - hT, vac, par, w, nu, mode, g0)
    r0['T'] = (rp['eps'] - rm['eps']) / (rp['s'] - rm['s'])
    return r0

def run_qqmc_two_stage(rp_fm, w, mode='SNM', T=0.010, r_hard_fm=0.50, alpha_s=0.45):
    vac = qqmc_vacs[rp_fm]
    par = QQMC_PARAMS[rp_fm]
    dT = 0.025 * T
    Ts = [T - dT, T, T + dT]
    us = np.linspace(0.8, 10.0, 38)
    nB_arr = us * N0
    sigma_eff = SIGMA_SB_SNM if mode == 'SNM' else SIGMA_SB_PNM
    eps_vec_fn = lambda nB: 0.5 * (par['g_omg'] / M_OMG)**2 * nB**2 + (0.5 * (par['g_rho'] / M_RHO)**2 * nB**2 if mode == 'PNM' else 0.0)

    def solve_grid(T_ev, prev_grid=None):
        out = []
        Th_g = T_ev
        st_g = None
        for idx_n, nB in enumerate(nB_arr):
            if prev_grid is not None:
                pr = prev_grid[idx_n]
                st_g = (pr['sig'], pr['mu'], pr['kb'])
                Th_g = pr['That'] * (T_ev / pr['T'])
            r_chk = qqmc_T(nB, T_ev, vac, par, w, 2.0, mode, st_g)
            if r_chk['kb'] == 0.0:
                r = r_chk
                Th_s = T_ev
            else:
                st_cur = (r_chk['sig'], r_chk['mu'], r_chk['kb'])
                lo = max(T_ev * 0.85, Th_g * 0.90)
                hi = max(Th_g * 1.12, T_ev * 1.25)
                for _ in range(20):
                    if qqmc_T(nB, hi, vac, par, w, 2.0, mode, st_cur)['T'] >= T_ev:
                        break
                    hi *= 1.35
                for _ in range(20):
                    if qqmc_T(nB, lo, vac, par, w, 2.0, mode, st_cur)['T'] <= T_ev:
                        break
                    lo *= 0.75
                Th_s = optimize.brentq(lambda th: qqmc_T(nB, th, vac, par, w, 2.0, mode, st_cur)['T'] - T_ev, lo, hi, xtol=1e-6)
                r = qqmc_T(nB, Th_s, vac, par, w, 2.0, mode, st_cur)
            r['f'] = r['eps'] - T_ev * r['s']
            Th_g = Th_s
            st_g = (r['sig'], r['mu'], r['kb'])
            out.append(r)
        return out

    g_mid = solve_grid(Ts[1])
    g_p1 = solve_grid(Ts[2], g_mid)
    g_m1 = solve_grid(Ts[0], g_mid)
    grids = [g_m1, g_mid, g_p1]

    idx_m = int(np.argmin(np.abs(us - 6.45)))
    rq_m0 = quark_thermo(T, nB_arr[idx_m], mode=mode)
    B_bag = g_mid[idx_m]['f'] - (rq_m0['f'] + eps_vec_fn(nB_arr[idx_m]))
    qgrids = [[quark_thermo(Tj, nB, mode=mode, B_bag=B_bag) for nB in nB_arr] for Tj in Ts]
    for j in range(3):
        for i, nB in enumerate(nB_arr):
            ev = eps_vec_fn(nB)
            qgrids[j][i]['f'] += ev
            qgrids[j][i]['eps'] += ev

    wH_arr = np.array([wH_core(nB, r_hard_fm=r_hard_fm, width_scale=0.50)[0] for nB in nB_arr])
    f_arr = np.array([(1.0 - wH_arr[i]) * g_mid[i]['f'] + wH_arr[i] * qgrids[1][i]['f'] for i in range(len(us))])
    sT_arr = np.array([((1.0 - wH_arr[i]) * g_mid[i]['s'] + wH_arr[i] * qgrids[1][i]['s']) / T / HBARC**2 for i in range(len(us))])
    muB_arr = np.gradient(f_arr, nB_arr)
    P_arr = nB_arr * muB_arr - f_arr
    cs2_T = (nB_arr / muB_arr) * np.gradient(muB_arr, nB_arr)

    k_emt, k_par, k_mat, a_k, cVT_arr = [], [], [], [], []
    DBh, DBh_par, DBein, DBein_par, DBkin, DBkin_par, DBkin_mat = [], [], [], [], [], [], []
    for i in range(len(us)):
        wH = wH_arr[i]
        cVc_0 = T * (grids[2][i]['s'] - grids[0][i]['s']) / (2.0 * dT)
        dcVc = (grids[2][i]['s'] - grids[0][i]['s']) / (2.0 * dT) + T * (grids[2][i]['s'] - 2.0 * grids[1][i]['s'] + grids[0][i]['s']) / dT**2
        cVc = [cVc_0 - dT * dcVc, cVc_0, cVc_0 + dT * dcVc]
        cVq_0 = T * (qgrids[2][i]['s'] - qgrids[0][i]['s']) / (2.0 * dT)
        dcVq = (qgrids[2][i]['s'] - qgrids[0][i]['s']) / (2.0 * dT) + T * (qgrids[2][i]['s'] - 2.0 * qgrids[1][i]['s'] + qgrids[0][i]['s']) / dT**2
        cVq = [cVq_0 - dT * dcVq, cVq_0, cVq_0 + dT * dcVq]

        def eval_k(j):
            Tj = Ts[j]
            rc, rq = grids[j][i], qgrids[j][i]
            itk_c = (8.0 / 15.0) * rc['E_th'] * Tj**2 * sigma_eff
            itD_c = (2.0 / 9.0) * rc['E_th'] * Tj**2 * sigma_eff
            kc = (1.0 / 3.0) * cVc[j] * rc['v2_th'] / itk_c
            Dc = (1.0 / 3.0) * rc['v2_th'] / itD_c
            qF = float(np.mean(rq['qF_list']))
            Eq = np.sqrt(qF**2 + 0.005**2)
            vq = qF / Eq
            qD = np.sqrt(4.0 * alpha_s / np.pi) * rq['mu_q']
            itk_q = (4.0 * ZETA3 / np.pi**2) * alpha_s * Tj
            kq = (1.0 / 3.0) * cVq[j] * vq**2 / itk_q
            itDq = (16.0 / (3.0 * np.pi)) * alpha_s**2 * Tj * (1.81 * (Tj / qD)**(2.0 / 3.0) + (np.pi**3 / 12.0) * (Tj / qD))
            Dq = (1.0 / 3.0) * vq**2 / itDq
            kE = emt3d(kc, kq, wH)
            kP = (1.0 - wH) * kc + wH * kq
            kM = (1.0 / 3.0) * ((1.0 - wH) * cVc[j] + wH * cVq[j]) * ((1.0 - wH) * rc['v2_th'] + wH * vq**2) / ((1.0 - wH) * itk_c + wH * itk_q)
            DkE = emt3d(Dc, Dq, wH)
            DkP = (1.0 - wH) * Dc + wH * Dq
            DkM = (1.0 / 3.0) * ((1.0 - wH) * rc['v2_th'] + wH * vq**2) / ((1.0 - wH) * itD_c + wH * itDq)
            pv = (1.0 - wH) * rc['kv_th'] + wH * qF * vq
            ef = 3.0 * muB_arr[i] * max(cs2_T[i], 1e-6) / pv
            return kE, kP, kM, DkE, DkP, DkM, ef

        km, *_ = eval_k(0)
        k0, kP0, kM0, DkE0, DkP0, DkM0, ef0 = eval_k(1)
        kp, *_ = eval_k(2)
        ak = -(T / k0) * (kp - km) / (2.0 * dT)
        eps_t = f_arr[i] + T * (sT_arr[i] * T * HBARC**2)
        hfac = (max(cs2_T[i], 1e-8) / (eps_t + P_arr[i])) * T * HBARC
        k_emt.append(k0); k_par.append(kP0); k_mat.append(kM0); a_k.append(ak)
        DBh.append(hfac * k0); DBh_par.append(hfac * kP0)
        DBein.append(DkE0 * ef0 * HBARC); DBein_par.append(DkP0 * ef0 * HBARC)
        DBkin.append(DkE0 * HBARC); DBkin_par.append(DkP0 * HBARC); DBkin_mat.append(DkM0 * HBARC)
        cVT_arr.append(((1.0 - wH) * cVc_0 + wH * cVq_0) / T / HBARC**2)

    k_emt = np.array(k_emt); k_par = np.array(k_par); k_mat = np.array(k_mat)
    a_k = np.array(a_k); cVT_arr = np.array(cVT_arr)
    DBh = np.array(DBh); DBh_par = np.array(DBh_par)
    DBein = np.array(DBein); DBein_par = np.array(DBein_par)
    DBkin = np.array(DBkin); DBkin_par = np.array(DBkin_par); DBkin_mat = np.array(DBkin_mat)

    dsT = np.gradient(sT_arr, us); dcVT = np.gradient(cVT_arr, us)
    dlnk = np.gradient(np.log(k_emt), us); dlnkP = np.gradient(np.log(k_par), us); dlnkM = np.gradient(np.log(k_mat), us)
    dak = -np.gradient(a_k, us)
    dlnDBh = np.gradient(np.log(DBh), us); dlnDBhP = np.gradient(np.log(DBh_par), us)
    dlnDBe = np.gradient(np.log(DBein), us); dlnDBeP = np.gradient(np.log(DBein_par), us)
    dlnDBk = np.gradient(np.log(DBkin), us); dlnDBkP = np.gradient(np.log(DBkin_par), us); dlnDBkM = np.gradient(np.log(DBkin_mat), us)
    idx = np.where((us >= 1.2) & (us <= 9.2))[0]
    lm = lambda y: [(round(float(us[j]), 2), round(float(y[j]), 3)) for j in idx if y[j] > y[j - 1] and y[j] >= y[j + 1]]
    ln = lambda y: [(round(float(us[j]), 2), round(float(y[j]), 3)) for j in idx if y[j] < y[j - 1] and y[j] <= y[j + 1]]
    print(f"\n[QQMC(rp={rp_fm:.1f} fm, w={w:.1f} GeV, {mode}) + Core(rH={r_hard_fm}) T=10 MeV] "
          f"cs2_T=[{cs2_T[2:-2].min():.3f}, {cs2_T[2:-2].max():.3f}] B={B_bag*1000/HBARC**3:+.1f} MeV/fm^3")
    print(f"  d(s/T)/du       MAX={lm(dsT)}  MIN={ln(dsT)}")
    print(f"  d(cV/T)/du      MAX={lm(dcVT)}  MIN={ln(dcVT)}")
    print(f"  dlnk(EMT)/du    MAX={lm(dlnk)}  MIN={ln(dlnk)}")
    print(f"  dlnk(par/Mat)   parMAX={lm(dlnkP)}  MatMAX={lm(dlnkM)}")
    print(f"  -d(a_k)/du      MAX={sorted(lm(dak), key=lambda z: -z[1])[:2]}")
    print(f"  dln(DBh)/du     EMT={lm(dlnDBh)}  par={lm(dlnDBhP)}")
    print(f"  dln(DBEin)/du   EMT={lm(dlnDBe)}  par={lm(dlnDBeP)}")
    print(f"  dln(DBkin)/du   EMT={lm(dlnDBk)}  par={lm(dlnDBkP)}  Mat={lm(dlnDBkM)}")
    assert cs2_T[2:-2].min() > 0.0
    if rp_fm == 0.7 and w == 0.2 and mode == 'SNM':
        assert len(lm(dlnkP)) == 1 and lm(dlnkP)[0][0] == 2.29  # No hard peak under parallel mixing in QQMC either!
        assert len(lm(dlnDBkP)) == 1 and lm(dlnDBkP)[0][0] == 2.54

for rp, w_q, mode_q in (
    (0.8, 0.2, 'SNM'),
    (0.8, 0.4, 'SNM'),  # 2611.40584 L287 HIC flow-favored parameter point
    (0.7, 0.2, 'SNM'),
    (0.7, 0.3, 'SNM'),
    (0.7, 0.4, 'SNM'),
    (0.6, 0.2, 'SNM'),
    (0.7, 0.2, 'PNM'),
):
    run_qqmc_two_stage(rp, w_q, mode=mode_q)


# ==============================================================================
# SECTION 7: SINGLE-STAGE CONTROL — SEN & WARRINGTON (2002.11133) EXCLUDED VOLUME
# ==============================================================================
print("\n" + "=" * 80)
print("SECTION 7: SINGLE-STAGE CONTROL MODEL — SEN & WARRINGTON (2002.11133, T=10 MeV)")
print("=" * 80)

def _fd_free_en_and_s(n_part, T, M, deg):
    if n_part <= 1e-18:
        return 0.0, 0.0
    kF0 = (6.0 * np.pi**2 * n_part / deg)**(1.0 / 3.0)
    E = lambda k: np.sqrt(k**2 + M**2)
    mu0 = E(kF0)
    kmax = np.sqrt(max((mu0 + 35.0 * T)**2 - M**2, 0.0))
    pts = [p for p in (kF0, max(0.0, kF0 - 8.0 * T), kF0 + 8.0 * T) if 0.0 < p < kmax]
    pref = deg / (2.0 * np.pi**2)
    lo = M - 40.0 * T
    hi = mu0 + 5.0 * T
    while pref * quad_split(lambda k: k**2 / (np.exp(np.clip((E(k) - lo) / T, -500.0, 500.0)) + 1.0), 0.0, kmax, pts) > n_part:
        lo -= 20.0 * T
    mu = optimize.brentq(
        lambda m: pref * quad_split(lambda k: k**2 / (np.exp(np.clip((E(k) - m) / T, -500.0, 500.0)) + 1.0), 0.0, kmax, pts) - n_part,
        lo, hi, xtol=1e-13
    )
    fFD = lambda k: 1.0 / (np.exp(np.clip((E(k) - mu) / T, -500.0, 500.0)) + 1.0)
    eps = pref * quad_split(lambda k: k**2 * E(k) * fFD(k), 0.0, kmax, pts)

    def si(k):
        x = np.abs((E(k) - mu) / T)
        out = np.zeros_like(x)
        m = x < 45.0
        xm = x[m]
        out[m] = k[m]**2 * (np.log1p(np.exp(-xm)) + xm / (np.exp(xm) + 1.0))
        return out

    s = pref * quad_split(si, 0.0, kmax, pts)
    return eps - T * s, s


def run_sen_warrington_control(T=0.010, n_hc_ratio=2.5, MN=0.939, mq=0.313):
    """Exact Sen-Warrington (2002.11133) finite-T excluded-volume quarkyonic momentum-shell model."""
    n_hc = n_hc_ratio * N0
    d_deg = 4.0
    us = np.linspace(0.6, 6.0, 55)
    sT_arr, nQ_frac_arr = [], []
    for u in us:
        nB = u * N0
        def free_en(q_frac):
            nQ = q_frac * nB
            nN = (1.0 - q_frac) * nB
            if nN >= 0.999999 * n_hc:
                return 1e10
            excl = max(1.0 - nN / n_hc, 1e-12)
            kQ = (6.0 * np.pi**2 * nQ / d_deg)**(1.0 / 3.0) if nQ > 0 else 0.0
            kFN = ((3.0 * kQ)**3 + 6.0 * np.pi**2 * (nN / excl) / d_deg)**(1.0 / 3.0) if nN > 0 else 3.0 * kQ
            eN0 = excl * (d_deg / (2.0 * np.pi**2)) * quad_gl(lambda k: k**2 * np.sqrt(k**2 + MN**2), 3.0 * kQ, kFN)
            sN = excl * (d_deg / 6.0) * kFN * np.sqrt(kFN**2 + MN**2) * T if nN > 0 else 0.0
            fN = eN0 - 0.5 * T * sN
            fQ, _ = _fd_free_en_and_s(3.0 * nQ, T, mq, 3.0 * d_deg)
            return fN + fQ
        lo_q = max(0.0, 1.0 - 0.999 * n_hc / nB)
        res_opt = optimize.minimize_scalar(free_en, bounds=(lo_q, 1.0), method='bounded', options={'xatol': 1e-9})
        qf = res_opt.x
        nQ = qf * nB; nN = (1.0 - qf) * nB
        excl = max(1.0 - nN / n_hc, 1e-12)
        kQ = (6.0 * np.pi**2 * nQ / d_deg)**(1.0 / 3.0) if nQ > 0 else 0.0
        kFN = ((3.0 * kQ)**3 + 6.0 * np.pi**2 * (nN / excl) / d_deg)**(1.0 / 3.0) if nN > 0 else 3.0 * kQ
        sN = excl * (d_deg / 6.0) * kFN * np.sqrt(kFN**2 + MN**2) * T if nN > 0 else 0.0
        _, sQ = _fd_free_en_and_s(3.0 * nQ, T, mq, 3.0 * d_deg)
        sT_arr.append(((sN + sQ) / T) / HBARC**2)
        nQ_frac_arr.append(qf)
    sT_arr = np.array(sT_arr); nQ_frac_arr = np.array(nQ_frac_arr)
    dsT = np.gradient(sT_arr, us)
    u_on = float(us[np.argmax(nQ_frac_arr > 0.01)])
    idx = np.where((us >= 1.0) & (us <= 5.5))[0]
    lm = [(round(float(us[j]), 2), round(float(dsT[j]), 3)) for j in idx if dsT[j] > dsT[j - 1] and dsT[j] >= dsT[j + 1]]
    ln = [(round(float(us[j]), 2), round(float(dsT[j]), 3)) for j in idx if dsT[j] < dsT[j - 1] and dsT[j] <= dsT[j + 1]]
    print(f"[2002.11133] n_hc={n_hc_ratio:.1f} n0, T=10 MeV: quark onset u_on={u_on:.2f} n0 (paper: ~0.863*2.5=2.16 n0), "
          f"s/T dip={sT_arr[idx].min():.3f} fm^-2 at u={us[idx[np.argmin(sT_arr[idx])]]:.2f} n0")
    print(f"  d(s/T)/du MAX={lm}  MIN={ln} (strictly ONE onset peak, zero false-positive second peak)")
    assert abs(u_on - 2.16) < 0.15 and len(lm) == 1

run_sen_warrington_control()

ELAPSED = time.time() - T_START
print("\n" + "=" * 80)
print(f"ALL ASSERTIONS PASSED. Total verification runtime: {ELAPSED:.2f} s")
print("=" * 80)
assert ELAPSED < 300.0
