#!/usr/bin/env python3
"""
Standalone verification script for OpenRSI Physics Commons PC-4625 (Revision 1):
"Nucleation-limited conversion of neutron stars to ud quark stars and
 two-family compact-star coexistence"

Dependencies: Python 3 standard library, numpy, scipy only (no network access).
Reproduces every analytical identity, thermodynamic check, TOV/tidal benchmark,
cold quantum tunneling rate (including HM1 and HM2 with/without large lepton
fraction from arXiv:2006.09604), hot proto-neutron star (PNS) thermal nucleation
rate, hot-PNS vs cold-accretion 2.0 Msun channel comparison, critical PNS birth
mass M_birth^crit(sigma_s), pQCD (a4 <= 1) full-(a4, B_eff) phase diagram and
global minimum sigma_min^PNS(1.4 Msun), genuine 2 Msun-supporting hyperonic EOS
tests (SFHoY, SFHo-c, DD2Y of arXiv:1711.09427; BHB Lambda phi of arXiv:1404.6173),
conversion remnants & GW170817/NICER checks, and systematic sensitivity budget
reported in SOLUTION.md and CHANGES.md.
"""
import time
import numpy as np
from scipy import optimize, integrate

# ---------------------------------------------------------------------------
# Fundamental Constants & Unit Conversions
# ---------------------------------------------------------------------------
HBARC = 197.3269631       # MeV fm
MN_EXP = 939.565346       # MeV
MP_EXP = 938.272013       # MeV
ME = 0.51099895           # MeV
MMU = 105.6583755         # MeV
ALPHA_EM = 1.0 / 137.035999084
G_MSUN_KM = 1.47662503805 # G M_sun / c^2 [km]
MEVFM3_TO_KM2 = 1.32378986e-6
MSUN_MEV = 1.115413e60    # M_sun c^2 [MeV]
MB_UNIT_MEV = 931.0       # baryonic mass unit [MeV] (Guerrini et al. 2026)
FM3_TO_KM3 = 1.0e54
C_FM_S = 2.99792458e23    # speed of light [fm / s]
T_UNIV_S = 4.35e17        # 13.8 Gyr [s]
T_YR_S = 3.15576e7        # 1 yr [s]
V_CORE_FM3 = (4.0 * np.pi / 3.0) * (100.0e15)**3  # sphere of radius 100 m [fm^3]
XI_Q_FM = 0.7             # quark correlation length [fm]
M_SV_MEV = 548.0          # Holdom-Ren-Zhang (2018) constituent strange mass [MeV]

# Gauss-Legendre quadrature nodes on [0, 1]
_GL16_X, _GL16_W = np.polynomial.legendre.leggauss(16)
_U48 = 0.5 * (_GL16_X + 1.0)
_W48 = 0.5 * _GL16_W

_GL64_X, _GL64_W = np.polynomial.legendre.leggauss(64)
_U64 = 0.5 * (_GL64_X + 1.0)
_W64 = 0.5 * _GL64_W


# ---------------------------------------------------------------------------
# 1. Relativistic Fermi-Dirac, Photon, and Lepton Thermodynamics (fm^-1 units)
# ---------------------------------------------------------------------------
def fermi_dirac_T0(mu, M, g=2.0):
    if mu <= M:
        return 0.0, 0.0, 0.0, 0.0, 0.0
    kF = np.sqrt(mu * mu - M * M)
    EF = mu
    pref = g / (2.0 * np.pi * np.pi)
    n = pref * (kF**3) / 3.0
    if M > 1e-12:
        logt = np.arcsinh(kF / M)
        ns = pref * 0.5 * M * (kF * EF - M * M * logt)
        eps = pref * 0.125 * (kF * EF * (2.0 * kF * kF + M * M) - (M**4) * logt)
        P = pref * (1.0 / 24.0) * (kF * EF * (2.0 * kF * kF - 3.0 * M * M) + 3.0 * (M**4) * logt)
    else:
        ns = 0.0
        eps = pref * 0.25 * (kF**4)
        P = pref * (1.0 / 12.0) * (kF**4)
    return n, ns, eps, P, 0.0


def fermi_dirac_massless(mu, T, g=2.0):
    if T <= 1e-12:
        if mu <= 0.0:
            n, ns, eps, P, s = fermi_dirac_T0(-mu, 0.0, g)
            return -n, ns, eps, P, s
        return fermi_dirac_T0(mu, 0.0, g)
    pi2 = np.pi * np.pi
    n = (g / (6.0 * pi2)) * (mu**3 + pi2 * T * T * mu)
    P = (g / (24.0 * pi2)) * (mu**4 + 2.0 * pi2 * T * T * mu * mu + (7.0 * pi2 * pi2 / 15.0) * T**4)
    eps = 3.0 * P
    s = (g / 6.0) * (T * mu * mu + (7.0 * pi2 / 15.0) * T**3)
    return n, 0.0, eps, P, s


def fermi_dirac_massive(mu, M, T, g=2.0, include_anti=True):
    if T <= 1e-10:
        if mu >= 0.0:
            return fermi_dirac_T0(mu, M, g)
        if include_anti:
            n, ns, eps, P, s = fermi_dirac_T0(-mu, M, g)
            return -n, ns, eps, P, s
        return 0.0, 0.0, 0.0, 0.0, 0.0
    if M <= 1e-10:
        return fermi_dirac_massless(mu, T, g)
    if (M - mu) > 42.0 * T and (not include_anti or (M + mu) > 42.0 * T):
        return 0.0, 0.0, 0.0, 0.0, 0.0

    pref = g / (2.0 * np.pi * np.pi)
    E_max_p = max(M, mu) + 38.0 * T
    k_max = np.sqrt(max(E_max_p * E_max_p - M * M, (38.0 * T)**2))
    if include_anti:
        E_max_m = max(M, -mu) + 38.0 * T
        k_max = max(k_max, np.sqrt(max(E_max_m * E_max_m - M * M, (38.0 * T)**2)))

    pts = [0.0]
    amu = abs(mu)
    if amu > M:
        kF = np.sqrt(amu * amu - M * M)
        E_lo = max(M, amu - 12.0 * T)
        E_hi = amu + 12.0 * T
        k_lo = np.sqrt(max(0.0, E_lo * E_lo - M * M))
        k_hi = np.sqrt(max(0.0, E_hi * E_hi - M * M))
        for pt in (k_lo, kF, k_hi):
            if pt > pts[-1] + 1e-12:
                pts.append(pt)
    else:
        k_mid = np.sqrt((M + 8.0 * T)**2 - M * M)
        if k_mid < k_max:
            pts.append(k_mid)
    if k_max > pts[-1] + 1e-12:
        pts.append(k_max)

    pts_arr = np.asarray(pts)
    a = pts_arr[:-1, None]
    d = (pts_arr[1:] - pts_arr[:-1])[:, None]
    k = (a + d * _U48[None, :]).ravel()
    w = (d * _W48[None, :]).ravel()
    k2 = k * k
    E = np.sqrt(k2 + M * M)
    invT = 1.0 / T
    xp = np.clip((E - mu) * invT, -500.0, 500.0)
    fp = 1.0 / (np.exp(xp) + 1.0)
    if include_anti:
        xm = np.clip((E + mu) * invT, -500.0, 500.0)
        fm = 1.0 / (np.exp(xm) + 1.0)
        fsum = fp + fm
        fdiff = fp - fm
    else:
        fsum = fp
        fdiff = fp

    wk2 = w * k2
    n = pref * float(np.dot(wk2, fdiff))
    invE = 1.0 / E
    wf = wk2 * fsum
    ns = pref * M * float(np.dot(wf, invE))
    eps = pref * float(np.dot(wf, E))
    P = (pref / 3.0) * float(np.dot(wf, k2 * invE))
    s = (eps + P - mu * n) * invT
    return n, ns, eps, P, s


def invert_mu_for_n(n_target, M, T, g=2.0, include_anti=True):
    if T <= 1e-10:
        if n_target == 0.0:
            return 0.0
        sgn = 1.0 if n_target > 0 else -1.0
        kF = (6.0 * np.pi * np.pi * abs(n_target) / g)**(1.0 / 3.0)
        return sgn * np.sqrt(kF * kF + M * M)
    if M <= 1e-10:
        q = 6.0 * np.pi * np.pi * n_target / g
        p = np.pi * np.pi * T * T
        disc = np.sqrt(0.25 * q * q + (p / 3.0)**3)
        return np.cbrt(0.5 * q + disc) + np.cbrt(0.5 * q - disc)
    if n_target == 0.0 and include_anti:
        return 0.0
    kF_est = (6.0 * np.pi * np.pi * abs(n_target) / g)**(1.0 / 3.0)
    mu0 = np.sign(n_target) * np.sqrt(kF_est * kF_est + M * M)
    lo = min(-M - 5.0 * T, mu0 - 5.0 * T) if n_target < 0 else 0.0
    hi = max(M + 5.0 * T, mu0 + 5.0 * T) if n_target > 0 else 0.0
    def f(mu):
        return fermi_dirac_massive(mu, M, T, g, include_anti)[0] - n_target
    while f(lo) > 0.0:
        lo -= max(5.0 * T, 1.0)
    while f(hi) < 0.0:
        hi += max(5.0 * T, 1.0)
    return optimize.brentq(f, lo, hi, xtol=1e-13, rtol=1e-13)


def photon_thermo(T):
    if T <= 0.0:
        return 0.0, 0.0, 0.0
    P = (np.pi**2 / 45.0) * (T**4)
    return 3.0 * P, P, (4.0 * np.pi**2 / 45.0) * (T**3)


def lepton_thermo(mu_e, mu_nu, T, include_muons=False):
    if T > 2.0 / HBARC and abs(mu_e) + T > 5.0 * (ME / HBARC):
        ne, _, ee, Pe, se = fermi_dirac_massless(mu_e, T, g=2.0)
    else:
        ne, _, ee, Pe, se = fermi_dirac_massive(mu_e, ME / HBARC, T, g=2.0, include_anti=True)
    if include_muons:
        nmu, _, emu, Pmu, smu = fermi_dirac_massive(mu_e, MMU / HBARC, T, g=2.0, include_anti=True)
    else:
        nmu = emu = Pmu = smu = 0.0
    if mu_nu is not None:
        nnu, _, enu, Pnu, snu = fermi_dirac_massless(mu_nu, T, g=1.0)
    else:
        nnu = enu = Pnu = snu = 0.0
    eg, Pg, sg = photon_thermo(T)
    return dict(ne=ne, nmu=nmu, nnu=nnu,
                eps=ee + emu + enu + eg, P=Pe + Pmu + Pnu + Pg, s=se + smu + snu + sg)


# ---------------------------------------------------------------------------
# 2. Published Covariant RMF Hadronic EOSs + SLy/BPS Crust + HM1/HM2
# ---------------------------------------------------------------------------
def solve_gm1_couplings():
    """Exact Glendenning & Moszkowski (1991) GM1 saturation fit."""
    M = 939.0 / HBARC
    n0 = 0.153
    EA_target = -16.3 / HBARC
    K_target = 300.0 / HBARC
    J_target = 32.5 / HBARC
    kF = (1.5 * np.pi**2 * n0)**(1.0 / 3.0)
    Ms = 0.70 * M
    EF = np.sqrt(kF**2 + Ms**2)
    X0 = M - Ms
    W0 = M + EA_target - EF
    cw2 = W0 / n0
    _, nsn, en, _, _ = fermi_dirac_T0(EF, Ms, g=2.0)
    ns0, e_kin = 2.0 * nsn, 2.0 * en
    V0 = n0 * (M + EA_target) - e_kin - 0.5 * W0 * n0
    Vp0 = ns0
    dns_dMs = 3.0 * (ns0 / Ms - n0 / EF)
    Vpp0 = 9.0 * n0 * (Ms / EF)**2 / (9.0 * n0 * cw2 + 3.0 * kF**2 / EF - K_target) - dns_dMs
    mat = np.array([
        [0.5 * X0**2, X0**3 / 3.0, 0.25 * X0**4],
        [X0,          X0**2,       X0**3],
        [1.0,         2.0 * X0,    3.0 * X0**2]
    ])
    A, B, C = np.linalg.solve(mat, np.array([V0, Vp0, Vpp0]))
    cr = np.sqrt(8.0 * (J_target - kF**2 / (6.0 * EF)) / n0)
    return dict(cs=1.0 / np.sqrt(A), cw=np.sqrt(cw2), cr=cr, b=B / M, c=C)


class RMFModel:
    """Published covariant RMF models:
       Nucleonic: SFHo, SFHx, DD2, GM1.
       2 Msun-supporting hyperonic: SFHoY, SFHo-c, DD2Y (Fortin et al. 1711.09427),
                                    BHBLp (Banik et al. 1404.6173).
       Non-2 Msun diagnostic only:  SFHoY* (1711.09427 Table 1, Mmax=1.75 Msun).
    """
    def __init__(self, name):
        self.name = name
        base_map = {
            'SFHo': 'SFHo', 'SFHx': 'SFHx', 'DD2': 'DD2', 'GM1': 'GM1',
            'SFHoY': 'SFHo', 'SFHo-c': 'SFHo', 'SFHoY*': 'SFHo',
            'DD2Y': 'DD2', 'BHBLp': 'DD2',
        }
        self.base = base_map[name]
        self.is_dd = (self.base == 'DD2')
        self.has_hyperons = name in ('SFHoY', 'SFHo-c', 'SFHoY*', 'DD2Y', 'BHBLp')

        if self.base == 'SFHo':
            # Steiner, Hempel, Fischer, ApJ 774, 17 (2013) [arXiv:1207.2184] (O2scl published SFHo)
            self.Mn, self.Mp, self.Mref = MN_EXP / HBARC, MP_EXP / HBARC, 939.0 / HBARC
            self.cs, self.cw, self.cr = 3.1791606374, 2.2752188529, 2.4062374629
            self.b, self.c = 0.0073536466626, -0.0038202821956
            self.zeta, self.xi = -0.0016155896062, 0.0041286242877
            self.a = [-0.19308602647, 0.56150318121, 0.28617603774, 2.7717729776, 1.2307286924, 0.61480060734]
            self.bf = [5.5118461115, -1.8007283681, 426.10479708]
            self.ms, self.mw, self.mr = 467.45827979 / HBARC, 763.0 / HBARC, 782.501 / HBARC
            self.gs, self.gw, self.gr = self.cs * self.ms, self.cw * self.mw, self.cr * self.mr
            self.mphi = 1020.0 / HBARC
        elif self.base == 'SFHx':
            # Steiner, Hempel, Fischer, ApJ 774, 17 (2013) [arXiv:1207.2184] (O2scl published SFHx)
            self.Mn, self.Mp, self.Mref = MN_EXP / HBARC, MP_EXP / HBARC, 939.0 / HBARC
            self.cs, self.cw, self.cr = 3.3605130313, 2.5151573504, 2.5893990817
            self.b, self.c = 0.005385701747, -0.0048762560852
            self.zeta, self.xi = 0.0026479100754, 0.0036825861956
            self.a = [-0.38554026296, 1.4284675301, 0.068486092024, 14.515937104, 1.6870597672, 0.93007383981]
            self.bf = [9.1912563717, -3.2295119608, 532.23009538]
            self.ms, self.mw, self.mr = 481.21376808 / HBARC, 763.0 / HBARC, 782.501 / HBARC
            self.gs, self.gw, self.gr = self.cs * self.ms, self.cw * self.mw, self.cr * self.mr
            self.mphi = 1020.0 / HBARC
        elif self.base == 'GM1':
            g = solve_gm1_couplings()
            self.Mn = self.Mp = self.Mref = 939.0 / HBARC
            self.cs, self.cw, self.cr, self.b, self.c = g['cs'], g['cw'], g['cr'], g['b'], g['c']
            self.zeta = self.xi = 0.0
            self.a, self.bf = [0.0] * 6, [0.0] * 3
            self.ms, self.mw, self.mr = 510.0 / HBARC, 783.0 / HBARC, 770.0 / HBARC
            self.gs, self.gw, self.gr = self.cs * self.ms, self.cw * self.mw, self.cr * self.mr
            self.mphi = 1020.0 / HBARC
        elif self.base == 'DD2':
            # Typel et al., PRC 81, 015803 (2010) [arXiv:0908.2344]
            self.Mn, self.Mp = 939.56536 / HBARC, 938.27203 / HBARC
            self.Mref = 0.5 * (self.Mn + self.Mp)
            self.ms, self.mw, self.mr, self.mphi = 546.212459 / HBARC, 783.0 / HBARC, 763.0 / HBARC, 1020.0 / HBARC
            self.nsat_dd = 0.149065
            self.Gs0, self.as_, self.bs, self.cs_d, self.ds = 10.686681, 1.357630, 0.634442, 1.005358, 0.575810
            self.Gw0, self.aw, self.bw, self.cw_d, self.dw = 13.342362, 1.369718, 0.496475, 0.817753, 0.638452
            self.Gr0, self.ar = 2.0 * 3.626940, 0.518903
        else:
            raise ValueError(name)

        self.baryons = [
            dict(name='n', M=self.Mn, Q=0, S=0, t3=-0.5, Rs=1.0, Rw=1.0, Rp=0.0, Rr=1.0),
            dict(name='p', M=self.Mp, Q=1, S=0, t3=+0.5, Rs=1.0, Rw=1.0, Rp=0.0, Rr=1.0),
        ]
        # Universal SU(2) isospin rho-coupling g_{rho,N} I_3 with t3 = I_3 = +-1 for Sigma^+- (Rr = 1.0).
        if name == 'SFHoY':
            # Fortin, Oertel, Providencia, PASA 35, e044 (2018) [arXiv:1711.09427] Table 1 (SFHoY, Mmax=1.99 Msun)
            hyps = [
                ('Lambda', 1116.0,  0, 1,  0.0, 0.85, 1.0,  -0.71, 0.0),
                ('Sigma-', 1197.0, -1, 1, -1.0, 0.58, 1.0,  -0.71, 1.0),
                ('Sigma0', 1193.0,  0, 1,  0.0, 0.58, 1.0,  -0.71, 1.0),
                ('Sigma+', 1189.0, +1, 1, +1.0, 0.58, 1.0,  -0.71, 1.0),
                ('Xi-',    1321.0, -1, 2, -0.5, 0.51, 0.62, -1.77, 1.0),
                ('Xi0',    1315.0,  0, 2, +0.5, 0.51, 0.62, -1.77, 1.0),
            ]
        elif name == 'SFHo-c':
            # Fortin, Oertel, Providencia (2018) [arXiv:1711.09427] Sec. 3.2 (SFHo-c, Mmax=2.03 Msun):
            # R_omega=1 for all hyperons, R_phi_L=R_phi_S=-0.707, R_phi_Xi=-1.77, R_sigma_L=0.870 (Table 2),
            # and Sigma/Xi scalar couplings fitted to U_Sigma=+30 MeV, U_Xi=-14 MeV at n_sat=0.1583 fm^-3.
            hyps = [
                ('Lambda', 1116.0,  0, 1,  0.0, 0.870,  1.0, -0.707, 0.0),
                ('Sigma-', 1197.0, -1, 1, -1.0, 0.5870, 1.0, -0.707, 1.0),
                ('Sigma0', 1193.0,  0, 1,  0.0, 0.5870, 1.0, -0.707, 1.0),
                ('Sigma+', 1189.0, +1, 1, +1.0, 0.5870, 1.0, -0.707, 1.0),
                ('Xi-',    1321.0, -1, 2, -0.5, 0.7829, 1.0, -1.77,  1.0),
                ('Xi0',    1315.0,  0, 2, +0.5, 0.7829, 1.0, -1.77,  1.0),
            ]
        elif name == 'SFHoY*':
            # Fortin, Oertel, Providencia (2018) [arXiv:1711.09427] Table 1 (SFHoY*, SU(6), Mmax=1.75 Msun)
            hyps = [
                ('Lambda', 1116.0,  0, 1,  0.0, 0.61, 2.0 / 3.0, -0.47, 0.0),
                ('Sigma-', 1197.0, -1, 1, -1.0, 0.35, 2.0 / 3.0, -0.47, 1.0),
                ('Sigma0', 1193.0,  0, 1,  0.0, 0.35, 2.0 / 3.0, -0.47, 1.0),
                ('Sigma+', 1189.0, +1, 1, +1.0, 0.35, 2.0 / 3.0, -0.47, 1.0),
                ('Xi-',    1321.0, -1, 2, -0.5, 0.30, 1.0 / 3.0, -0.94, 1.0),
                ('Xi0',    1315.0,  0, 2, +0.5, 0.30, 1.0 / 3.0, -0.94, 1.0),
            ]
        elif name == 'DD2Y':
            # Fortin, Oertel, Providencia (2018) [arXiv:1711.09427] Table 1 (DD2Y, Mmax=2.04 Msun)
            hyps = [
                ('Lambda', 1115.683,  0, 1,  0.0, 0.62, 2.0 / 3.0, -0.47, 0.0),
                ('Sigma-', 1190.0,   -1, 1, -1.0, 0.48, 2.0 / 3.0, -0.47, 1.0),
                ('Sigma0', 1190.0,    0, 1,  0.0, 0.48, 2.0 / 3.0, -0.47, 1.0),
                ('Sigma+', 1190.0,   +1, 1, +1.0, 0.48, 2.0 / 3.0, -0.47, 1.0),
                ('Xi-',    1321.68,  -1, 2, -0.5, 0.32, 1.0 / 3.0, -0.94, 1.0),
                ('Xi0',    1314.83,   0, 2, +0.5, 0.32, 1.0 / 3.0, -0.94, 1.0),
            ]
        elif name == 'BHBLp':
            # Banik, Hempel, Bandyopadhyay, ApJS 214, 22 (2014) [arXiv:1404.6173] (DD2 + Lambda + phi, Mmax=2.10 Msun)
            hyps = [
                ('Lambda', 1115.683,  0, 1,  0.0, 0.62, 2.0 / 3.0, -np.sqrt(2.0) / 3.0, 0.0),
            ]
        else:
            hyps = []
        for nm, m_mev, Q, S, t3, Rs, Rw, Rp, Rr in hyps:
            self.baryons.append(dict(name=nm, M=m_mev / HBARC, Q=Q, S=S, t3=t3, Rs=Rs, Rw=Rw, Rp=Rp, Rr=Rr))

    def _dd_couplings(self, nB):
        x = nB / self.nsat_dd
        s_den = 1.0 + self.cs_d * (x + self.ds)**2
        gs = self.Gs0 * self.as_ * (1.0 + self.bs * (x + self.ds)**2) / s_den
        dgs = self.Gs0 * self.as_ * 2.0 * (self.bs - self.cs_d) * (x + self.ds) / (s_den * s_den) / self.nsat_dd
        w_den = 1.0 + self.cw_d * (x + self.dw)**2
        gw = self.Gw0 * self.aw * (1.0 + self.bw * (x + self.dw)**2) / w_den
        dgw = self.Gw0 * self.aw * 2.0 * (self.bw - self.cw_d) * (x + self.dw) / (w_den * w_den) / self.nsat_dd
        gr = self.Gr0 * np.exp(-self.ar * (x - 1.0))
        dgr = -(self.ar / self.nsat_dd) * gr
        return gs, gw, gr, dgs, dgw, dgr

    def _f_and_derivs(self, sig, omg):
        fval = dfds = dfdw = 0.0
        sp = 1.0
        for i, ai in enumerate(self.a, 1):
            dfds += i * ai * sp
            sp *= sig
            fval += ai * sp
        w2 = omg * omg
        wp = 1.0
        for j, bj in enumerate(self.bf, 1):
            dfdw += (2 * j) * bj * wp * omg
            wp *= w2
            fval += bj * wp
        return fval, dfds, dfdw

    def solve_state(self, nB, T_mev, YL=None, include_muons=False, guess=None, root_tol=1e-12):
        T = T_mev / HBARC
        nB = float(nB)
        if self.is_dd:
            gs, gw, gr, dgs, dgw, dgr = self._dd_couplings(nB)
        else:
            gs, gw, gr = self.gs, self.gw, self.gr
            dgs = dgw = dgr = 0.0

        has_phi = self.has_hyperons
        has_nu = YL is not None

        if guess is None:
            sig0 = min(0.45 * self.Mn / gs, 0.25 * (nB / 0.16)**0.5 * self.Mn / gs)
            omg0 = gw * nB / (self.mw**2)
            if not self.is_dd and self.zeta != 0:
                omg0 = min(omg0, 2.0 / gw)
            rho0 = (-0.1 if has_nu else -0.3) * gr * nB / (self.mr**2)
            kF_n = (3.0 * np.pi**2 * nB)**(1.0 / 3.0)
            mun0 = np.sqrt(kF_n**2 + (self.Mn - gs * sig0)**2) + gw * omg0 - 0.5 * gr * rho0
            if has_nu:
                Ye_est = max(0.05, 0.78 * YL)
                Ynu_est = max(0.01, YL - Ye_est)
                mue0 = (3.0 * np.pi**2 * Ye_est * nB)**(1.0 / 3.0)
                munu0 = (6.0 * np.pi**2 * Ynu_est * nB)**(1.0 / 3.0)
            else:
                mue0, munu0 = min(1.5, 0.5 * (nB / 0.16)**0.6), 0.0
            x0 = [sig0, omg0, rho0, mun0, mue0]
            if has_phi:
                x0.append(0.0)
            if has_nu:
                x0.append(munu0)
            x0 = np.array(x0, dtype=float)
        else:
            x0 = np.array(guess, dtype=float)

        def unpack(x):
            sig, omg, rho, mun, mue = x[0], x[1], x[2], x[3], x[4]
            idx = 5
            phi = x[idx] if has_phi else 0.0
            if has_phi:
                idx += 1
            munu = x[idx] if has_nu else 0.0
            return sig, omg, rho, phi, mun, mue, munu

        def residuals(x):
            sig, omg, rho, phi, mun_eff, mue, munu = unpack(x)
            if sig < -1e-4:
                return np.ones_like(x) * 1e6
            for b in self.baryons:
                if b['M'] - b['Rs'] * gs * sig <= 1e-4:
                    return np.ones_like(x) * 1e6
            n_tot = Q_b = src_s = src_w = src_p = src_r = 0.0
            for b in self.baryons:
                Mst = b['M'] - b['Rs'] * gs * sig
                must = mun_eff - b['Q'] * (mue - munu) - b['Rw'] * gw * omg - b['Rp'] * gw * phi - b['Rr'] * gr * b['t3'] * rho
                nb_i, ns_i, _, _, _ = fermi_dirac_massive(must, Mst, T, g=2.0, include_anti=True)
                n_tot += nb_i
                Q_b += b['Q'] * nb_i
                src_s += b['Rs'] * gs * ns_i
                src_w += b['Rw'] * gw * nb_i
                src_p += b['Rp'] * gw * nb_i
                src_r += b['Rr'] * gr * b['t3'] * nb_i
            lep = lepton_thermo(mue, munu if has_nu else None, T, include_muons=(include_muons and not has_nu))
            if self.is_dd:
                r_s = self.ms**2 * sig - src_s
                r_w = self.mw**2 * omg - src_w
                r_r = self.mr**2 * rho - src_r
            else:
                X = gs * sig
                duds = (self.b * self.Mref * X**2 + self.c * X**3) * gs
                fval, dfds, dfdw = self._f_and_derivs(sig, omg)
                gr2 = gr * gr
                r_s = self.ms**2 * sig - src_s + duds - gr2 * rho * rho * dfds
                r_w = self.mw**2 * omg - src_w + (self.zeta / 6.0) * (gw**4) * (omg**3) + gr2 * rho * rho * dfdw
                r_r = self.mr**2 * rho - src_r + (self.xi / 6.0) * (gr**4) * (rho**3) + 2.0 * gr2 * rho * fval
            res = [r_s, r_w, r_r, n_tot - nB, Q_b - lep['ne'] - lep['nmu']]
            if has_phi:
                res.append(self.mphi**2 * phi - src_p)
            if has_nu:
                res.append((lep['ne'] + lep['nnu']) - YL * nB)
            return np.array(res, dtype=float)

        sol = optimize.root(residuals, x0, method='hybr', tol=root_tol)
        if not sol.success or np.max(np.abs(residuals(sol.x))) > 1e-8:
            sol = optimize.root(residuals, x0, method='lm', tol=1e-12)
        if np.max(np.abs(residuals(sol.x))) > 1e-7:
            raise RuntimeError(f"RMF failed for {self.name} at nB={nB}, T={T_mev}, YL={YL}")

        sig, omg, rho, phi, mun_eff, mue, munu = unpack(sol.x)
        eps_b = P_b = s_b = src_s_dd = src_w_dd = src_p_dd = src_r_dd = 0.0
        fracs = {}
        for b in self.baryons:
            Mst = b['M'] - b['Rs'] * gs * sig
            must = mun_eff - b['Q'] * (mue - munu) - b['Rw'] * gw * omg - b['Rp'] * gw * phi - b['Rr'] * gr * b['t3'] * rho
            nb_i, ns_i, eb_i, Pb_i, sb_i = fermi_dirac_massive(must, Mst, T, g=2.0, include_anti=True)
            eps_b += eb_i
            P_b += Pb_i
            s_b += sb_i
            fracs[b['name']] = nb_i / nB
            if self.is_dd:
                src_s_dd += b['Rs'] * dgs * sig * ns_i
                src_w_dd += b['Rw'] * dgw * omg * nb_i
                src_p_dd += b['Rp'] * dgw * phi * nb_i
                src_r_dd += b['Rr'] * dgr * b['t3'] * rho * nb_i

        SigmaR = (src_w_dd + src_p_dd + src_r_dd - src_s_dd) if self.is_dd else 0.0
        mun = mun_eff + SigmaR
        mup = mun - mue + munu
        lep = lepton_thermo(mue, munu if has_nu else None, T, include_muons=(include_muons and not has_nu))
        fracs['e'], fracs['mu'], fracs['nu'] = lep['ne'] / nB, lep['nmu'] / nB, lep['nnu'] / nB

        if self.is_dd:
            eps_m = 0.5 * (self.ms**2 * sig**2 + self.mw**2 * omg**2 + self.mr**2 * rho**2 + self.mphi**2 * phi**2)
            P_m = 0.5 * (-self.ms**2 * sig**2 + self.mw**2 * omg**2 + self.mr**2 * rho**2 + self.mphi**2 * phi**2) + nB * SigmaR
        else:
            X = gs * sig
            us = self.b * self.Mref * (X**3) / 3.0 + self.c * (X**4) / 4.0
            fval, _, dfdw = self._f_and_derivs(sig, omg)
            gr2 = gr * gr
            eps_m = (us + 0.5 * (self.ms**2 * sig**2 + self.mw**2 * omg**2 + self.mr**2 * rho**2 + self.mphi**2 * phi**2)
                     + (self.zeta / 8.0) * (gw * omg)**4 + (self.xi / 8.0) * (gr * rho)**4
                     + gr2 * rho * rho * (fval + omg * dfdw))
            P_m = (-us + 0.5 * (-self.ms**2 * sig**2 + self.mw**2 * omg**2 + self.mr**2 * rho**2 + self.mphi**2 * phi**2)
                   + (self.zeta / 24.0) * (gw * omg)**4 + (self.xi / 24.0) * (gr * rho)**4
                   + gr2 * rho * rho * fval)

        eps_tot = eps_b + eps_m + lep['eps']
        P_tot = P_b + P_m + lep['P']
        s_tot = s_b + lep['s']
        g_H = (eps_tot + P_tot - T * s_tot) / nB
        YL_actual = fracs['e'] + fracs['mu'] + fracs['nu']
        g_H_check = mun + (YL_actual * munu if has_nu else 0.0)

        qmap = {'n': (1, 2, 0), 'p': (2, 1, 0), 'Lambda': (1, 1, 1),
                'Sigma-': (0, 2, 1), 'Sigma0': (1, 1, 1), 'Sigma+': (2, 0, 1),
                'Xi-': (0, 1, 2), 'Xi0': (1, 0, 2)}
        Yu = sum(qmap[k][0] * fracs.get(k, 0.0) for k in qmap)
        Yd = sum(qmap[k][1] * fracs.get(k, 0.0) for k in qmap)
        Ys = sum(qmap[k][2] * fracs.get(k, 0.0) for k in qmap)

        return dict(
            nB=nB, T=T_mev, P=P_tot * HBARC, eps=eps_tot * HBARC, s=s_tot, S_per_B=s_tot / nB,
            mu_n=mun * HBARC, mu_p=mup * HBARC, mu_e=mue * HBARC, mu_nu=munu * HBARC,
            g_H=g_H * HBARC, g_H_euler_err=abs(g_H - g_H_check) * HBARC,
            fracs=fracs, Yu=Yu, Yd=Yd, Ys=Ys, YC=(2.0 * Yu - Yd - Ys) / 3.0,
            Ye=fracs['e'], Ymu=fracs['mu'], Ynu=fracs['nu'], YL=YL_actual, sol=sol.x,
        )

    def solve_isentrope_T(self, nB, S_target, YL=None, T_guess=20.0, guess=None):
        def f(T_mev):
            try:
                st = self.solve_state(nB, T_mev, YL=YL, include_muons=False, guess=guess, root_tol=1e-10)
            except RuntimeError:
                st = self.solve_state(nB, T_mev, YL=YL, include_muons=False, guess=None, root_tol=1e-10)
            return st['S_per_B'] - S_target
        T_lo = 1.0 if guess is None else max(1.0, 0.72 * T_guess)
        T_hi = max(60.0, 2.0 * T_guess) if guess is None else max(T_lo + 5.0, 1.38 * T_guess)
        while f(T_lo) > 0.0:
            T_lo *= 0.5
        while f(T_hi) < 0.0:
            T_hi *= 1.5
        T_sol = optimize.brentq(f, T_lo, T_hi, xtol=5e-4, rtol=5e-4)
        return self.solve_state(nB, T_sol, YL=YL, include_muons=False, guess=guess, root_tol=1e-11)


def build_sly_crust(P_match_mevfm3):
    """Published Read et al. (2009) [arXiv:0812.2163] Table II SLy/BPS 4-piece crust."""
    C2_CGS = 8.987551787368176e20
    MEVFM3_TO_DYNE = 1.602176634e33
    MB_G = 1.6605390666e-24
    segs = [
        (6.80110e-09, 1.58425, 2.44034e+07),
        (1.06186e-06, 1.28733, 3.78358e+11),
        (5.32697e+01, 0.62223, 2.62780e+12),
        (3.99874e-08, 1.35692, 2.50000e+14),
    ]
    a_list = [0.0]
    for i in range(len(segs) - 1):
        K_i, G_i, rho_b = segs[i]
        K_n, G_n, _ = segs[i + 1]
        eps_b_over_rho = 1.0 + a_list[-1] + (K_i / (G_i - 1.0)) * (rho_b**(G_i - 1.0))
        a_list.append(eps_b_over_rho - 1.0 - (K_n / (G_n - 1.0)) * (rho_b**(G_n - 1.0)))
    n_pts, e_pts, P_pts = [], [], []
    rho_lo = 1.0e5
    for idx, (K_i, G_i, rho_hi) in enumerate(segs):
        for rho in np.geomspace(rho_lo, rho_hi, 25, endpoint=(idx == len(segs) - 1)):
            P_mev = (C2_CGS * K_i * (rho**G_i)) / MEVFM3_TO_DYNE
            if P_mev >= P_match_mevfm3:
                return np.array(n_pts), np.array(e_pts), np.array(P_pts)
            e_cgs = C2_CGS * ((1.0 + a_list[idx]) * rho + (K_i / (G_i - 1.0)) * (rho**G_i))
            n_pts.append(rho / (MB_G * 1.0e39))
            e_pts.append(e_cgs / MEVFM3_TO_DYNE)
            P_pts.append(P_mev)
        rho_lo = rho_hi
    return np.array(n_pts), np.array(e_pts), np.array(P_pts)


def build_hm1_ren_zhang():
    """Ren & Zhang (2020) [arXiv:2006.09604] Eq. (23) literal HM1 analytic parameterization."""
    a, b, c, d, f = 0.4, 0.0019, 0.4, 0.3, 0.04
    def n_of_P(P):
        return (a + b * P) * (1.0 - np.exp(-c * (P**d))) - f
    P_match = optimize.brentq(lambda P: n_of_P(P) - 0.08, 0.01, 5.0)
    n_c, e_c, P_c = build_sly_crust(P_match)
    mu_match = (e_c[-1] + P_c[-1]) / n_c[-1]
    P_grid = np.geomspace(P_match * 1.05, 500.0, 90)
    states = []
    for P in P_grid:
        integral, _ = integrate.quad(lambda p: 1.0 / n_of_P(p), P_match, P)
        mu = mu_match + integral
        nB = n_of_P(P)
        eps = mu * nB - P
        states.append(dict(
            nB=nB, T=0.0, P=P, eps=eps, s=0.0, S_per_B=0.0,
            mu_n=mu, mu_p=mu, mu_e=0.0, mu_nu=0.0, g_H=mu,
            fracs={'n': 1.0, 'p': 0.0, 'e': 0.0, 'mu': 0.0, 'nu': 0.0},
            Yu=1.0, Yd=2.0, Ys=0.0, YC=0.0, Ye=0.0, Ymu=0.0, Ynu=0.0, YL=0.0
        ))
    P_all = np.concatenate([P_c, [s['P'] for s in states]])
    e_all = np.concatenate([e_c, [s['eps'] for s in states]])
    n_all = np.concatenate([n_c, [s['nB'] for s in states]])
    Pcs = np.geomspace(20.0, 480.0, 32)
    stars = [solve_tov_star(pc, P_all, e_all, n_all, compute_tidal=False) for pc in Pcs]
    Ms = np.array([s['M'] for s in stars])
    imax = int(np.argmax(Ms))
    return dict(states=states, P_all=P_all, e_all=e_all, n_all=n_all,
                stars=stars[:imax + 1], Mmax=Ms[imax], MBmax=stars[imax]['MB'])


def build_piecewise_nP_benchmark(P_knots, n_knots, fe_fn=None):
    """Exact analytic-integral EOS from piecewise-linear n(P) knots (for 2006.09604 Fig. 6 HM1/HM2)."""
    P_k = np.asarray(P_knots, dtype=float)
    n_k = np.asarray(n_knots, dtype=float)
    P_match = P_k[0]
    n_c, e_c, P_c = build_sly_crust(P_match)
    mu_match = (e_c[-1] + P_c[-1]) / n_c[-1]

    def exact_int_inv_n(P_hi):
        acc = 0.0
        for i in range(len(P_k) - 1):
            p0, p1 = P_k[i], P_k[i + 1]
            if P_hi <= p0:
                break
            pb = min(P_hi, p1)
            n0 = n_k[i]
            n1 = n_k[i] + (n_k[i + 1] - n_k[i]) * (pb - p0) / (p1 - p0)
            if abs(n1 - n0) < 1e-12:
                acc += (pb - p0) / n0
            else:
                acc += (pb - p0) * np.log(n1 / n0) / (n1 - n0)
        return acc

    P_grid = np.geomspace(P_match * 1.01, P_k[-1], 65)
    states = []
    for P in P_grid:
        mu = mu_match + exact_int_inv_n(P)
        nB = float(np.interp(P, P_k, n_k))
        eps = mu * nB - P
        fe = float(fe_fn(P)) if fe_fn is not None else 0.0
        states.append(dict(
            nB=nB, T=0.0, P=P, eps=eps, s=0.0, S_per_B=0.0,
            mu_n=mu, mu_p=mu, mu_e=0.0, mu_nu=0.0, g_H=mu,
            fracs={'n': 1.0 - fe, 'p': fe, 'e': fe, 'mu': 0.0, 'nu': 0.0},
            Yu=1.0 + fe, Yd=2.0 - fe, Ys=0.0, YC=fe, Ye=fe, Ymu=0.0, Ynu=0.0, YL=fe
        ))
    P_all = np.concatenate([P_c, [s['P'] for s in states]])
    e_all = np.concatenate([e_c, [s['eps'] for s in states]])
    n_all = np.concatenate([n_c, [s['nB'] for s in states]])
    Pcs = np.geomspace(20.0, 220.0, 16)
    stars = [solve_tov_star(pc, P_all, e_all, n_all, compute_tidal=False) for pc in Pcs]
    Ms = np.array([s['M'] for s in stars])
    imax = int(np.argmax(Ms))
    return dict(states=states, P_all=P_all, e_all=e_all, n_all=n_all,
                stars=stars[:imax + 1], Mmax=Ms[imax], MBmax=stars[imax]['MB'])


# ---------------------------------------------------------------------------
# 3. Finite-T, pQCD-Corrected udQM EOS (with m_sv = 548 MeV for inherited s)
# ---------------------------------------------------------------------------
class udQMModel:
    def __init__(self, B_eff, a4=1.0, include_gluons=True, m_s_mev=M_SV_MEV):
        self.B_eff = float(B_eff)
        self.B_fm4 = self.B_eff / HBARC
        self.a4 = float(a4)
        self.alpha_s_over_pi = 0.5 * (1.0 - self.a4)
        self.include_gluons = include_gluons
        self.m_s = m_s_mev / HBARC

    def bulk_eps_min_mev(self):
        chi0 = (2.0 / 3.0)**(4.0 / 3.0) + (1.0 / 3.0)**(4.0 / 3.0)
        return 3.0 * np.sqrt(2.0 * np.pi) * (chi0**0.75) * ((self.B_eff * (HBARC**3) / self.a4)**0.25)

    def bulk_n0(self):
        return 4.0 * self.B_eff / self.bulk_eps_min_mev()

    def _quark_single_flavor(self, mu, T):
        pi2 = np.pi * np.pi
        c0 = 1.0 - (50.0 / 21.0) * self.alpha_s_over_pi
        if T <= 1e-12:
            mu = max(mu, 0.0)
            P = (self.a4 / (4.0 * pi2)) * (mu**4)
            return (self.a4 / pi2) * (mu**3), 3.0 * P, P, 0.0
        P = (self.a4 / (4.0 * pi2)) * (mu**4) + 0.5 * self.a4 * (T**2) * (mu**2) + (7.0 * pi2 / 60.0) * c0 * (T**4)
        n = (self.a4 / pi2) * (mu**3) + self.a4 * (T**2) * mu
        s = self.a4 * T * (mu**2) + (7.0 * pi2 / 15.0) * c0 * (T**3)
        return n, -P + T * s + mu * n, P, s

    def _gluon_thermo(self, T):
        if not self.include_gluons or T <= 1e-12:
            return 0.0, 0.0, 0.0
        cg = max(0.0, 1.0 - (15.0 / 4.0) * self.alpha_s_over_pi)
        P = (8.0 * np.pi**2 / 45.0) * cg * (T**4)
        return 3.0 * P, P, (32.0 * np.pi**2 / 45.0) * cg * (T**3)

    def _invert_mu_q(self, n_q, T):
        if T <= 1e-12:
            return np.cbrt(np.pi**2 * max(n_q, 0.0) / self.a4)
        q = np.pi**2 * n_q / self.a4
        p = np.pi**2 * T * T
        disc = np.sqrt(0.25 * q * q + (p / 3.0)**3)
        return np.cbrt(0.5 * q + disc) + np.cbrt(0.5 * q - disc)

    def frozen_flavor_state_at_nB(self, nB, T_mev, Yu, Yd, Ys, Ye, Ymu, Ynu, has_nu=False):
        T = T_mev / HBARC
        mu_u = self._invert_mu_q(Yu * nB, T)
        mu_d = self._invert_mu_q(Yd * nB, T)
        _, eu, Pu, su = self._quark_single_flavor(mu_u, T)
        _, ed, Pd, sd = self._quark_single_flavor(mu_d, T)
        if Ys > 1e-12:
            mu_s = invert_mu_for_n((Ys * nB) / self.a4, self.m_s, T, g=6.0, include_anti=True)
            _, _, es_i, Ps_i, ss_i = fermi_dirac_massive(mu_s, self.m_s, T, g=6.0, include_anti=True)
            es, Ps, ss = self.a4 * es_i, self.a4 * Ps_i, self.a4 * ss_i
        else:
            mu_s = es = Ps = ss = 0.0
        eg_gl, Pg_gl, sg_gl = self._gluon_thermo(T)
        if T > 2.0 / HBARC:
            mu_e = invert_mu_for_n(Ye * nB, 0.0, T, g=2.0, include_anti=True)
            _, _, ee, Pe, se = fermi_dirac_massless(mu_e, T, g=2.0)
        else:
            mu_e = invert_mu_for_n(Ye * nB, ME / HBARC, T, g=2.0, include_anti=True)
            _, _, ee, Pe, se = fermi_dirac_massive(mu_e, ME / HBARC, T, g=2.0, include_anti=True)
        if Ymu > 1e-12:
            mu_mu = invert_mu_for_n(Ymu * nB, MMU / HBARC, T, g=2.0, include_anti=True)
            _, _, emu, Pmu, smu = fermi_dirac_massive(mu_mu, MMU / HBARC, T, g=2.0, include_anti=True)
        else:
            mu_mu = emu = Pmu = smu = 0.0
        if has_nu:
            mu_nu = invert_mu_for_n(Ynu * nB, 0.0, T, g=1.0, include_anti=True)
            _, _, enu, Pnu, snu = fermi_dirac_massless(mu_nu, T, g=1.0)
        else:
            mu_nu = enu = Pnu = snu = 0.0
        eg_ph, Pg_ph, sg_ph = photon_thermo(T)
        eps = eu + ed + es + eg_gl + ee + emu + enu + eg_ph + self.B_fm4
        P = Pu + Pd + Ps + Pg_gl + Pe + Pmu + Pnu + Pg_ph - self.B_fm4
        s = su + sd + ss + sg_gl + se + smu + snu + sg_ph
        g_Q = (eps + P - T * s) / nB
        return dict(nB=nB, P=P * HBARC, eps=eps * HBARC, s=s, g_Q=g_Q * HBARC,
                    mu_u=mu_u * HBARC, mu_d=mu_d * HBARC, w=(eps + P) * HBARC)

    def frozen_flavor_at_P(self, P_target, T_mev, h_state):
        has_nu = (h_state['mu_nu'] != 0.0 or h_state['Ynu'] > 1e-12)
        def f(nB):
            return self.frozen_flavor_state_at_nB(
                nB, T_mev, h_state['Yu'], h_state['Yd'], h_state['Ys'],
                h_state['Ye'], h_state['Ymu'], h_state['Ynu'], has_nu=has_nu)['P'] - P_target
        lo, hi = 0.05, 4.0
        while f(lo) > 0.0:
            lo *= 0.5
        while f(hi) < 0.0:
            hi *= 1.5
        n_sol = optimize.brentq(f, lo, hi, xtol=1e-11, rtol=1e-11)
        return self.frozen_flavor_state_at_nB(
            n_sol, T_mev, h_state['Yu'], h_state['Yd'], h_state['Ys'],
            h_state['Ye'], h_state['Ymu'], h_state['Ynu'], has_nu=has_nu)

    def frozen_flavor_at_g(self, g_target, T_mev, h_state):
        has_nu = (h_state['mu_nu'] != 0.0 or h_state['Ynu'] > 1e-12)
        st0 = self.frozen_flavor_at_P(0.0, T_mev, h_state)
        if g_target <= st0['g_Q']:
            return None
        def f(nB):
            return self.frozen_flavor_state_at_nB(
                nB, T_mev, h_state['Yu'], h_state['Yd'], h_state['Ys'],
                h_state['Ye'], h_state['Ymu'], h_state['Ynu'], has_nu=has_nu)['g_Q'] - g_target
        lo, hi = st0['nB'], max(st0['nB'] * 1.5, 1.0)
        while f(hi) < 0.0:
            hi *= 1.5
        n_sol = optimize.brentq(f, lo, hi, xtol=1e-11, rtol=1e-11)
        return self.frozen_flavor_state_at_nB(
            n_sol, T_mev, h_state['Yu'], h_state['Yd'], h_state['Ys'],
            h_state['Ye'], h_state['Ymu'], h_state['Ynu'], has_nu=has_nu)

    def saddle_point_droplet(self, h_state, sigma_s, charge_mode='min', lcn_cache=None):
        """Pure 2-flavor (n_s=0) strong-chemical-equilibrium saddle-point udQM droplet."""
        T = h_state['T'] / HBARC
        mu_B = h_state['mu_n'] / HBARC
        mu_eH = h_state['mu_e'] / HBARC
        mu_nuH = h_state['mu_nu'] / HBARC
        mu_CH_plus_e = (h_state['mu_p'] - h_state['mu_n'] + h_state['mu_e']) / HBARC
        has_nu = (h_state['mu_nu'] != 0.0 or h_state['Ynu'] > 1e-12)
        include_mu = (h_state['Ymu'] > 1e-12 and not has_nu)
        P_H = h_state['P'] / HBARC
        w_H = (h_state['eps'] + h_state['P']) / HBARC
        sig_fm3 = sigma_s / HBARC
        eg_gl, Pg_gl, _ = self._gluon_thermo(T)
        eg_ph, Pg_ph, _ = photon_thermo(T)
        if has_nu:
            _, _, enu, Pnu, _ = fermi_dirac_massless(mu_nuH, T, g=1.0)
        else:
            enu = Pnu = 0.0
        fast_e = (not include_mu) and (T > 5.0 / HBARC)
        inv_pi2 = 1.0 / (np.pi * np.pi)
        a4 = self.a4

        def eval_at_mueQ(mu_eQ):
            mu_CQ = mu_CH_plus_e - mu_eQ
            mu_u = (mu_B + 2.0 * mu_CQ) / 3.0
            mu_d = (mu_B - mu_CQ) / 3.0
            nu_q, eu, Pu, _ = self._quark_single_flavor(mu_u, T)
            nd_q, ed, Pd, _ = self._quark_single_flavor(mu_d, T)
            if fast_e:
                ne, _, ee, Pe, _ = fermi_dirac_massless(mu_eQ, T, g=2.0)
                P_lep, e_lep, n_lep = Pe + Pnu + Pg_ph, ee + enu + eg_ph, ne
                dn_u = (3.0 * a4 * inv_pi2) * (mu_u * mu_u) + a4 * T * T
                dn_d = (3.0 * a4 * inv_pi2) * (mu_d * mu_d) + a4 * T * T
                dn_e = inv_pi2 * (mu_eQ * mu_eQ) + (1.0 / 3.0) * T * T
                ddnC_dmue = -(4.0 / 9.0) * dn_u - (1.0 / 9.0) * dn_d - dn_e
            else:
                lep = lepton_thermo(mu_eQ, mu_nuH if has_nu else None, T, include_muons=include_mu)
                P_lep, e_lep, n_lep = lep['P'], lep['eps'], lep['ne'] + lep['nmu']
                ddnC_dmue = None
            P_Q = Pu + Pd + Pg_gl + P_lep - self.B_fm4
            eps_Q = eu + ed + eg_gl + e_lep + self.B_fm4
            n_Q = (nu_q + nd_q) / 3.0
            dn_C = (2.0 * nu_q - nd_q) / 3.0 - n_lep
            return P_Q, eps_Q, n_Q, dn_C, ddnC_dmue

        if charge_mode == 'GCN':
            P_Q, eps_Q, n_Q, dn_C, _ = eval_at_mueQ(mu_eH)
            dP = P_Q - P_H
            if dP <= 0.0:
                return None
            R_s = 2.0 * sig_fm3 / dP
            W_s = (16.0 * np.pi / 3.0) * (sig_fm3**3) / (dP**2)
            return dict(R_star=R_s, W_star=W_s * HBARC, dP=dP * HBARC, dw=((eps_Q + P_Q) - w_H) * HBARC, n_Q=n_Q, dn_C=dn_C)

        if lcn_cache is None:
            mu_e_lcn, dP_lcn, eps_lcn, P_lcn, n_lcn = self.precompute_lcn(h_state)
        else:
            mu_e_lcn, dP_lcn, eps_lcn, P_lcn, n_lcn = lcn_cache

        if dP_lcn <= 0.0:
            return None
        if charge_mode == 'LCN':
            R_s = 2.0 * sig_fm3 / dP_lcn
            W_s = (16.0 * np.pi / 3.0) * (sig_fm3**3) / (dP_lcn**2)
            return dict(R_star=R_s, W_star=W_s * HBARC, dP=dP_lcn * HBARC,
                        dw=((eps_lcn + P_lcn) - w_H) * HBARC, n_Q=n_lcn, dn_C=0.0, mu_eQ=mu_e_lcn * HBARC)

        c_elec = (8.0 / 5.0) * np.pi * ALPHA_EM
        def solve_mue_given_R(R):
            R2c = c_elec * (R * R)
            if fast_e:
                m = 0.5 * (mu_eH + mu_e_lcn)
                for _ in range(8):
                    _, _, _, dn_C, ddn = eval_at_mueQ(m)
                    g = m - mu_eH - R2c * dn_C
                    gp = 1.0 - R2c * ddn
                    dm = g / gp
                    m -= dm
                    if abs(dm) < 1e-13:
                        break
                return m
            a_m, b_m = min(mu_eH, mu_e_lcn) - 0.1, max(mu_eH, mu_e_lcn) + 0.1
            return optimize.brentq(lambda m: m - mu_eH - R2c * eval_at_mueQ(m)[3], a_m, b_m, xtol=1e-12)

        def mech_res(R):
            mu_eQ = solve_mue_given_R(R)
            P_Q, _, _, dn_C, _ = eval_at_mueQ(mu_eQ)
            return (P_Q - P_H) + (4.0 / 15.0) * np.pi * ALPHA_EM * (dn_C**2) * (R**2) - 2.0 * sig_fm3 / R

        R_lcn = 2.0 * sig_fm3 / dP_lcn
        R_lo, R_hi = max(0.05, 0.2 * R_lcn), 1.5 * R_lcn
        while mech_res(R_lo) > 0.0 and R_lo > 1e-3:
            R_lo *= 0.5
        while mech_res(R_hi) < 0.0 and R_hi < 500.0:
            R_hi *= 1.5
        if mech_res(R_lo) * mech_res(R_hi) > 0.0:
            W_s = (16.0 * np.pi / 3.0) * (sig_fm3**3) / (dP_lcn**2)
            return dict(R_star=R_lcn, W_star=W_s * HBARC, dP=dP_lcn * HBARC,
                        dw=((eps_lcn + P_lcn) - w_H) * HBARC, n_Q=n_lcn, dn_C=0.0, mu_eQ=mu_e_lcn * HBARC)
        R_s = optimize.brentq(mech_res, R_lo, R_hi, xtol=1e-6, rtol=1e-6)
        mu_eQ = solve_mue_given_R(R_s)
        P_Q, eps_Q, n_Q, dn_C, _ = eval_at_mueQ(mu_eQ)
        W_s = -(4.0 * np.pi / 3.0) * (R_s**3) * (P_Q - P_H) + 4.0 * np.pi * sig_fm3 * (R_s**2) - (16.0 / 15.0) * ALPHA_EM * (np.pi**2) * (dn_C**2) * (R_s**5)
        return dict(R_star=R_s, W_star=W_s * HBARC, dP=(P_Q - P_H) * HBARC,
                    dw=((eps_Q + P_Q) - w_H) * HBARC, n_Q=n_Q, dn_C=dn_C, mu_eQ=mu_eQ * HBARC)

    def precompute_lcn(self, h_state):
        T = h_state['T'] / HBARC
        mu_B = h_state['mu_n'] / HBARC
        mu_nuH = h_state['mu_nu'] / HBARC
        mu_CH_plus_e = (h_state['mu_p'] - h_state['mu_n'] + h_state['mu_e']) / HBARC
        has_nu = (h_state['mu_nu'] != 0.0 or h_state['Ynu'] > 1e-12)
        include_mu = (h_state['Ymu'] > 1e-12 and not has_nu)
        P_H = h_state['P'] / HBARC
        eg_gl, Pg_gl, _ = self._gluon_thermo(T)
        eg_ph, Pg_ph, _ = photon_thermo(T)
        _, _, enu, Pnu, _ = fermi_dirac_massless(mu_nuH, T, g=1.0) if has_nu else (0.0, 0.0, 0.0, 0.0, 0.0)
        fast_e = (not include_mu) and (T > 5.0 / HBARC)
        inv_pi2 = 1.0 / (np.pi * np.pi)
        a4 = self.a4
        def eval_lcn(mu_eQ):
            mu_CQ = mu_CH_plus_e - mu_eQ
            mu_u, mu_d = (mu_B + 2.0 * mu_CQ) / 3.0, (mu_B - mu_CQ) / 3.0
            nu_q, eu, Pu, _ = self._quark_single_flavor(mu_u, T)
            nd_q, ed, Pd, _ = self._quark_single_flavor(mu_d, T)
            if fast_e:
                ne, _, ee, Pe, _ = fermi_dirac_massless(mu_eQ, T, g=2.0)
                P_lep, e_lep, n_lep = Pe + Pnu + Pg_ph, ee + enu + eg_ph, ne
                dn_u = (3.0 * a4 * inv_pi2) * (mu_u * mu_u) + a4 * T * T
                dn_d = (3.0 * a4 * inv_pi2) * (mu_d * mu_d) + a4 * T * T
                ddn = -(4.0 / 9.0) * dn_u - (1.0 / 9.0) * dn_d - (inv_pi2 * mu_eQ * mu_eQ + T * T / 3.0)
            else:
                lep = lepton_thermo(mu_eQ, mu_nuH if has_nu else None, T, include_muons=include_mu)
                P_lep, e_lep, n_lep, ddn = lep['P'], lep['eps'], lep['ne'] + lep['nmu'], None
            return Pu + Pd + Pg_gl + P_lep - self.B_fm4, eu + ed + eg_gl + e_lep + self.B_fm4, (nu_q + nd_q) / 3.0, (2.0 * nu_q - nd_q) / 3.0 - n_lep, ddn
        if fast_e:
            m = 0.0
            for _ in range(12):
                _, _, _, dn_C, ddn = eval_lcn(m)
                dm = dn_C / ddn
                m -= dm
                if abs(dm) < 1e-13:
                    break
            mu_e_lcn = m
        else:
            lo, hi = -2.0, 5.0
            while eval_lcn(lo)[3] < 0.0:
                lo -= 2.0
            while eval_lcn(hi)[3] > 0.0:
                hi += 2.0
            mu_e_lcn = optimize.brentq(lambda m: eval_lcn(m)[3], lo, hi, xtol=1e-12)
        P_lcn, eps_lcn, n_lcn, _, _ = eval_lcn(mu_e_lcn)
        return (mu_e_lcn, P_lcn - P_H, eps_lcn, P_lcn, n_lcn)


def nuclear_stability_Beff_min(a4, sigma_s0=20.0, A_min=300.0):
    """Generalized Holdom-Ren-Zhang (2018) nuclear stability bound A_min >= 300."""
    chi0 = (2.0 / 3.0)**(4.0 / 3.0) + (1.0 / 3.0)**(4.0 / 3.0)
    def eps_A300(B_eff):
        q = udQMModel(B_eff, a4=a4)
        eb0, n0 = q.bulk_eps_min_mev(), q.bulk_n0()
        R = (3.0 * A_min / (4.0 * np.pi * n0))**(1.0 / 3.0)
        e_surf = 4.0 * np.pi * (R**2) * sigma_s0 / A_min
        def total_e(z_over_a):
            fu = 1.0 / 3.0 + z_over_a / 3.0
            fd = 2.0 / 3.0 - z_over_a / 3.0
            eb = eb0 * ((fu**(4.0 / 3.0) + fd**(4.0 / 3.0)) / chi0)**0.75
            ec = 0.6 * ALPHA_EM * ((z_over_a * A_min)**2 / R) * HBARC / A_min
            return eb + e_surf + ec
        return optimize.minimize_scalar(total_e, bounds=(0.0, 0.5), method='bounded').fun
    B_max = 56.51 * a4
    return optimize.brentq(lambda B: eps_A300(B) - 930.0, 5.0 * a4, B_max)


# ---------------------------------------------------------------------------
# 4. TOV + Tidal Deformability Solvers & Stellar Sequences
# ---------------------------------------------------------------------------
def solve_tov_star(Pc_mevfm3, P_arr, eps_arr, nB_arr, compute_tidal=False, rho_surf=0.0, return_profile=False):
    P_arr = np.asarray(P_arr, dtype=float)
    eps_arr = np.asarray(eps_arr, dtype=float)
    nB_arr = np.asarray(nB_arr, dtype=float)
    use_log = (rho_surf == 0.0 and P_arr[0] > 0.0)
    if use_log:
        logP, logE, logN = np.log(P_arr), np.log(eps_arr), np.log(nB_arr)
        dlogE_dlogP = np.gradient(logE, logP)
        def eval_eos(P_mev):
            lp = np.log(P_mev)
            e = np.exp(np.interp(lp, logP, logE))
            n = np.exp(np.interp(lp, logP, logN))
            inv_cs2 = (e / P_mev) * np.interp(lp, logP, dlogE_dlogP) if compute_tidal else 0.0
            return e, n, inv_cs2
    else:
        deps_dP_arr = np.gradient(eps_arr, P_arr)
        def eval_eos(P_mev):
            e = np.interp(P_mev, P_arr, eps_arr)
            n = np.interp(P_mev, P_arr, nB_arr)
            inv_cs2 = np.interp(P_mev, P_arr, deps_dP_arr) if compute_tidal else 0.0
            return e, n, inv_cs2

    Pc = Pc_mevfm3 * MEVFM3_TO_KM2
    ec_mev, nc, _ = eval_eos(Pc_mevfm3)
    ec = ec_mev * MEVFM3_TO_KM2
    r0 = 1e-3
    m0 = (4.0 * np.pi / 3.0) * ec * r0**3
    P0 = Pc - (2.0 * np.pi / 3.0) * (ec + Pc) * (ec + 3.0 * Pc) * r0**2
    nb0 = (4.0 * np.pi / 3.0) * nc * (r0**3) * FM3_TO_KM3
    P_floor = max(P_arr[0] * 1.001, 1e-8) * MEVFM3_TO_KM2

    def rhs(r, state):
        P, m = state[0], state[1]
        P_mev = max(P / MEVFM3_TO_KM2, P_arr[0])
        P_pos = max(P, 0.0)
        e_mev, n, inv_cs2 = eval_eos(P_mev)
        e = e_mev * MEVFM3_TO_KM2
        f_met = max(1.0 - 2.0 * m / r, 1e-6)
        elam = 1.0 / f_met
        dP = -(e + P_pos) * (m + 4.0 * np.pi * r**3 * P_pos) / (r * r * f_met)
        dm = 4.0 * np.pi * r * r * e
        dnb = 4.0 * np.pi * r * r * np.sqrt(elam) * n * FM3_TO_KM3
        if not compute_tidal:
            return [dP, dm, dnb]
        y = state[3]
        nu_p = 2.0 * elam * (m + 4.0 * np.pi * r**3 * P_pos) / (r * r)
        Q = 4.0 * np.pi * elam * (5.0 * e + 9.0 * P_pos + (e + P_pos) * inv_cs2) - 6.0 * elam / (r * r) - nu_p * nu_p
        dy = -(y * y + y * elam * (1.0 + 4.0 * np.pi * r * r * (P_pos - e)) + r * r * Q) / r
        return [dP, dm, dnb, dy]

    def surf_event(r, state):
        return state[0] - P_floor
    surf_event.terminal = True
    surf_event.direction = -1

    y0 = [P0, m0, nb0, 2.0] if compute_tidal else [P0, m0, nb0]
    atol = [1e-16, 1e-10, 1e-10, 1e-8] if compute_tidal else [1e-16, 1e-10, 1e-10]
    sol = integrate.solve_ivp(rhs, (r0, 40.0), y0, method='RK45', events=surf_event,
                              rtol=1e-6, atol=atol, max_step=0.2)
    R_km = sol.t[-1]
    M_km = sol.y[1, -1]
    res = dict(M=M_km / G_MSUN_KM, MB=(sol.y[2, -1] * MB_UNIT_MEV) / MSUN_MEV,
               R=R_km, Pc=Pc_mevfm3, nBc=nc, ec=ec_mev)
    if return_profile:
        res['r_km'] = sol.t
        res['P_prof'] = np.maximum(sol.y[0] / MEVFM3_TO_KM2, P_arr[0])
        res['e_lam'] = 1.0 / np.maximum(1.0 - 2.0 * sol.y[1] / sol.t, 1e-6)
    if compute_tidal:
        C = M_km / R_km
        yR = sol.y[3, -1] - (4.0 * np.pi * (R_km**3) * (rho_surf * MEVFM3_TO_KM2) / M_km if rho_surf > 0 else 0.0)
        t1 = (8.0 / 5.0) * (C**5) * ((1.0 - 2.0 * C)**2) * (2.0 + 2.0 * C * (yR - 1.0) - yR)
        d1 = 2.0 * C * (6.0 - 3.0 * yR + 3.0 * C * (5.0 * yR - 8.0))
        d2 = 4.0 * (C**3) * (13.0 - 11.0 * yR + C * (3.0 * yR - 2.0) + 2.0 * C * C * (1.0 + yR))
        d3 = 3.0 * ((1.0 - 2.0 * C)**2) * (2.0 - yR + 2.0 * C * (yR - 1.0)) * np.log(1.0 - 2.0 * C)
        k2 = t1 / (d1 + d2 + d3)
        res['Lambda'] = (2.0 / 3.0) * k2 / (C**5)
    return res


def solve_udqs_tov(B_eff, Pc_mevfm3, a4=1.0, compute_tidal=True):
    rho0 = 4.0 * B_eff
    n0 = udQMModel(B_eff, a4=a4).bulk_n0()
    P_arr = np.linspace(0.0, max(Pc_mevfm3 * 1.05, 10.0), 300)
    return solve_tov_star(Pc_mevfm3, P_arr, 3.0 * P_arr + rho0,
                          n0 * ((P_arr + B_eff) / B_eff)**0.75, compute_tidal=compute_tidal, rho_surf=rho0)


def build_cold_sequence(eos, n_max=None):
    """Build cold beta-equilibrated sequence with continuous crust-core matching."""
    if n_max is None:
        n_max = 1.15 if eos.name == 'BHBLp' else 1.30
    n_lo = 0.105 if eos.base == 'SFHx' else 0.055
    n_grid = np.concatenate([np.linspace(n_lo, 0.25, 25), np.linspace(0.26, n_max, 55)])
    states, g_prev = [], None
    for nb in n_grid:
        st = eos.solve_state(nb, 0.0, YL=None, include_muons=True, guess=g_prev)
        g_prev = st['sol']
        if len(states) == 0 or st['P'] > states[-1]['P']:
            states.append(st)
    P_co = np.array([s['P'] for s in states])
    e_co = np.array([s['eps'] for s in states])
    n_co = np.array([s['nB'] for s in states])
    if eos.base == 'SFHx':
        i_match = 0
        P_cut = P_co[0] * 0.90
    else:
        _, e_cr0, P_cr0 = build_sly_crust(10.0)
        e_cr_at_co = np.exp(np.interp(np.log(np.maximum(P_co, 1e-10)), np.log(P_cr0), np.log(e_cr0)))
        idxs = np.where((n_co >= 0.055) & (n_co <= 0.13) & (P_co > 0.05))[0]
        i_match = int(idxs[int(np.argmin(np.abs(e_co[idxs] / e_cr_at_co[idxs] - 1.0)))])
        P_cut = P_co[i_match] * 0.999
    n_c, e_c, P_c = build_sly_crust(P_cut)
    P_all = np.concatenate([P_c, P_co[i_match:]])
    e_all = np.concatenate([e_c, e_co[i_match:]])
    n_all = np.concatenate([n_c, n_co[i_match:]])
    Pcs = np.geomspace(15.0, min(P_all[-1] * 0.96, 650.0), 22)
    need_tidal_grid = eos.name in ('SFHo', 'SFHx', 'DD2')
    stars = [solve_tov_star(pc, P_all, e_all, n_all, compute_tidal=need_tidal_grid) for pc in Pcs]
    Ms = np.array([s['M'] for s in stars])
    imax = int(np.argmax(Ms))
    return dict(states=states, P_all=P_all, e_all=e_all, n_all=n_all,
                stars=stars[:imax + 1], Mmax=Ms[imax], MBmax=stars[imax]['MB'])


def build_pns_isentrope_sequence(eos, S_per_B, YL, n_max=None):
    if n_max is None:
        if eos.name in ('SFHoY', 'SFHo-c'):
            n_max = 1.22
        elif eos.name in ('DD2Y', 'BHBLp'):
            n_max = 1.12
        else:
            n_max = 1.15
    if eos.has_hyperons:
        n_grid = np.concatenate([np.geomspace(0.006, 0.08, 9), np.linspace(0.09, 0.25, 9), np.linspace(0.28, n_max, 22)])
    else:
        n_grid = np.concatenate([np.geomspace(0.006, 0.08, 12), np.linspace(0.09, 0.25, 12), np.linspace(0.27, n_max, 36)])
    states, T_prev, g_prev = [], 10.0, None
    for nb in n_grid:
        try:
            st = eos.solve_isentrope_T(nb, S_per_B, YL=YL, T_guess=T_prev, guess=g_prev)
            T_prev, g_prev = st['T'], st['sol']
            if len(states) == 0 or st['P'] > states[-1]['P']:
                states.append(st)
        except Exception:
            break
    P_arr = np.array([s['P'] for s in states])
    e_arr = np.array([s['eps'] for s in states])
    n_arr = np.array([s['nB'] for s in states])
    Pc_cap = 680.0 if eos.name in ('SFHoY', 'SFHo-c') else 550.0
    Pcs = np.geomspace(max(12.0, P_arr[0] * 5.0), min(P_arr[-1] * 0.95, Pc_cap), 22)
    stars = [solve_tov_star(pc, P_arr, e_arr, n_arr, compute_tidal=False) for pc in Pcs]
    Ms = np.array([s['M'] for s in stars])
    imax = int(np.argmax(Ms))
    return dict(states=states, P_arr=P_arr, e_arr=e_arr, n_arr=n_arr,
                stars=stars[:imax + 1], Mmax=Ms[imax], MBmax=stars[imax]['MB'])


def find_star_by_M_or_MB(seq, target, key='M', compute_tidal=False):
    vals = np.array([s[key] for s in seq['stars']])
    if target > vals[-1] or target < vals[0]:
        return None
    Pcs = np.array([s['Pc'] for s in seq['stars']])
    idx = int(np.searchsorted(vals, target))
    lo, hi = Pcs[max(0, idx - 1)], Pcs[min(len(Pcs) - 1, idx)]
    P_arr = seq.get('P_all', seq.get('P_arr'))
    e_arr = seq.get('e_all', seq.get('e_arr'))
    n_arr = seq.get('n_all', seq.get('n_arr'))
    Pc_sol = optimize.brentq(lambda pc: solve_tov_star(pc, P_arr, e_arr, n_arr)[key] - target, lo, hi, xtol=1e-4)
    return solve_tov_star(Pc_sol, P_arr, e_arr, n_arr, compute_tidal=compute_tidal)


# ---------------------------------------------------------------------------
# 5. Quantum Tunneling & Thermal Activation Engine
# ---------------------------------------------------------------------------
def F_wall_hydro(eta_hw):
    """Universal dimensionless action factor F(eta) = (16/pi) int_0^1 x^2 sqrt((1-x)(1+(1+2*eta)x)) dx."""
    th = 0.5 * np.pi * _U64
    w = 0.5 * np.pi * _W64
    s, c = np.sin(th), np.cos(th)
    return (16.0 / np.pi) * float(np.dot(w, 2.0 * (s**5) * (c**2) * np.sqrt(1.0 + (1.0 + 2.0 * eta_hw) * (s**2))))


def coleman_S4(sigma_s, dP):
    return np.inf if dP <= 0 else (27.0 * np.pi**2 / (2.0 * HBARC)) * (sigma_s**4) / (dP**3)


def quantum_wall_hydro_bounce(sigma_s, dP, rho_H, n_H, n_Q, V_eff=V_CORE_FM3, use_enthalpy_P=0.0):
    if dP <= 0.0:
        return dict(S_E=np.inf, ln_tau=np.inf, eta_hw=np.inf, F_eta=np.inf, R0=np.inf)
    S4 = coleman_S4(sigma_s, dP)
    eta_hw = 3.0 * (rho_H + use_enthalpy_P) * ((1.0 - n_Q / n_H)**2) / dP
    F_val = F_wall_hydro(eta_hw)
    S_E = S4 * F_val
    R0 = 3.0 * sigma_s / dP
    ln_pref = np.log(C_FM_S / (R0**4)) + 2.0 * np.log(max(S_E / (2.0 * np.pi), 1.0))
    return dict(S_E=S_E, S_4=S4, eta_hw=eta_hw, F_eta=F_val, R0=R0, ln_tau=S_E - np.log(V_eff) - ln_pref)


def quantum_wkb_iida_sato(sigma_s, dP, rho_H, n_H, n_Q, include_wall_mass=False, N_s=1e48):
    if dP <= 0.0:
        return dict(A=np.inf, E0=0.0, E_min=0.0, ln_tau=np.inf)
    CP = (4.0 * np.pi / 3.0) * dP
    CM = 4.0 * np.pi * rho_H * ((1.0 - n_Q / n_H)**2)
    Sc = 4.0 * np.pi * sigma_s
    R0 = Sc / CP
    Rp_pk = (2.0 / 3.0) * R0
    U_max = Sc * Rp_pk**2 - CP * Rp_pk**3
    U_fn = lambda R: Sc * R**2 - CP * R**3
    M_fn = lambda R: (Sc * R**2 if include_wall_mass else 0.0) + CM * R**3
    if include_wall_mass:
        E_min = 0.0
    else:
        Re = (2.0 * Sc) / (3.0 * (CP + 2.0 * CM))
        E_min = Sc * Re**2 - (CP + 2.0 * CM) * Re**3
    if E_min >= U_max * (1.0 - 1e-12):
        return dict(A=0.0, E0=U_max, E_min=E_min, ln_tau=-np.log(N_s * 1e23))

    def turning_points(E):
        if E <= 0.0:
            return 0.0, R0
        if E >= U_max:
            return Rp_pk, Rp_pk
        return (optimize.brentq(lambda R: U_fn(R) - E, 0.0, Rp_pk, xtol=1e-12),
                optimize.brentq(lambda R: U_fn(R) - E, Rp_pk, R0, xtol=1e-12))

    def action_I(E):
        if E <= 0.0:
            return 0.0
        Rm, _ = turning_points(E)
        th, w = 0.5 * np.pi * _U64, 0.5 * np.pi * _W64
        R = Rm * (np.sin(th)**2)
        dR = 2.0 * Rm * np.sin(th) * np.cos(th)
        diff = np.maximum(E - U_fn(R), 0.0)
        fac = np.maximum(2.0 * M_fn(R) + E - U_fn(R), 0.0)
        return (2.0 / HBARC) * float(np.dot(w, dR * np.sqrt(fac * diff)))

    def action_A(E):
        Rm, Rp = turning_points(E)
        if Rp <= Rm:
            return 0.0
        th, w = np.pi * _U64, np.pi * _W64
        R = 0.5 * (Rm + Rp) - 0.5 * (Rp - Rm) * np.cos(th)
        dR = 0.5 * (Rp - Rm) * np.sin(th)
        diff = np.maximum(U_fn(R) - E, 0.0)
        fac = np.maximum(2.0 * M_fn(R) + E - U_fn(R), 0.0)
        return (2.0 / HBARC) * float(np.dot(w, dR * np.sqrt(fac * diff)))

    I_min = action_I(E_min)
    m0 = int(np.floor(I_min / (2.0 * np.pi) + 0.25))
    I_target = 2.0 * np.pi * (m0 + 0.75)
    if I_target >= action_I(U_max * (1.0 - 1e-9)):
        return dict(A=0.0, E0=U_max, E_min=E_min, ln_tau=-np.log(N_s * 1e23))
    E0 = optimize.brentq(lambda E: action_I(E) - I_target, E_min, U_max * (1.0 - 1e-9), xtol=1e-10)
    dE = max(1e-4 * (U_max - E0), 1e-6)
    E_hi, E_lo = min(U_max * (1.0 - 1e-10), E0 + dE), max(E_min, E0 - dE)
    nu0 = C_FM_S / (HBARC * max((action_I(E_hi) - action_I(E_lo)) / (E_hi - E_lo), 1e-12))
    A0 = action_A(E0)
    return dict(A=A0, E0=E0, E_min=E_min, ln_tau=A0 - np.log(nu0 * N_s))


def thermal_prefactor_ckvv(sigma_s, T_mev, R_star, dw_mevfm3, n_H):
    if T_mev <= 0.0 or R_star <= 0.0 or not np.isfinite(R_star):
        return 0.0
    eta = 7.6e26 * ((n_H / 0.16)**2) / (T_mev**2)
    kappa = (16.0 * sigma_s * eta) / (3.0 * (R_star**3) * (max(abs(dw_mevfm3), 10.0)**2))
    Omega0 = (2.0 / (3.0 * np.sqrt(3.0))) * ((sigma_s / T_mev)**1.5) * ((R_star / XI_Q_FM)**4)
    return (kappa / (2.0 * np.pi)) * Omega0


def thermal_nucleation_state(h_state, qmod, sigma_s, mode='frozen_comp', V_eff=V_CORE_FM3, prefactor='ckvv', lcn_cache=None):
    T_mev = h_state['T']
    if T_mev <= 1e-6:
        return dict(W_over_T=np.inf, R_star=np.inf, dP=0.0, ln_tau=np.inf)
    if mode == 'frozen_inc':
        qst = qmod.frozen_flavor_at_P(h_state['P'], T_mev, h_state)
        dP = qst['nB'] * (h_state['g_H'] - qst['g_Q'])
        if dP <= 0.0:
            return dict(W_over_T=np.inf, R_star=np.inf, dP=dP, ln_tau=np.inf)
        R_star, W_star = 2.0 * sigma_s / dP, (16.0 * np.pi / 3.0) * (sigma_s**3) / (dP**2)
        dw = qst['w'] - (h_state['eps'] + h_state['P'])
    elif mode == 'frozen_comp':
        qst = qmod.frozen_flavor_at_g(h_state['g_H'], T_mev, h_state)
        if qst is None or qst['P'] <= h_state['P']:
            return dict(W_over_T=np.inf, R_star=np.inf, dP=-1.0, ln_tau=np.inf)
        dP = qst['P'] - h_state['P']
        R_star, W_star = 2.0 * sigma_s / dP, (16.0 * np.pi / 3.0) * (sigma_s**3) / (dP**2)
        dw = qst['w'] - (h_state['eps'] + h_state['P'])
    elif mode.startswith('saddle_'):
        sd = qmod.saddle_point_droplet(h_state, sigma_s, charge_mode=mode.split('_')[1], lcn_cache=lcn_cache)
        if sd is None:
            return dict(W_over_T=np.inf, R_star=np.inf, dP=-1.0, ln_tau=np.inf)
        R_star, W_star, dP, dw = sd['R_star'], sd['W_star'], sd['dP'], sd['dw']
    else:
        raise ValueError(mode)
    G0 = thermal_prefactor_ckvv(sigma_s, T_mev, R_star, dw, h_state['nB']) if prefactor == 'ckvv' else ((T_mev / HBARC)**4) * C_FM_S
    W_over_T = W_star / T_mev
    return dict(W_over_T=W_over_T, W_star=W_star, R_star=R_star, dP=dP, ln_tau=W_over_T - np.log(V_eff) - np.log(max(G0, 1e-300)))


def sigma_crit_thermal(h_state, qmod, tau_target_s=10.0, mode='frozen_comp', V_eff=V_CORE_FM3, prefactor='ckvv'):
    ln_target = np.log(tau_target_s)
    lcn_c = qmod.precompute_lcn(h_state) if mode in ('saddle_LCN', 'saddle_min') else None
    if not np.isfinite(thermal_nucleation_state(h_state, qmod, 50.0, mode, V_eff, prefactor, lcn_c)['W_over_T']):
        return 0.0
    res = lambda sig: thermal_nucleation_state(h_state, qmod, sig, mode, V_eff, prefactor, lcn_c)['ln_tau'] - ln_target
    lo, hi = 1.0, 200.0
    while res(lo) > 0.0 and lo > 0.05:
        lo *= 0.5
    while res(hi) < 0.0 and hi < 2000.0:
        hi *= 2.0
    if res(lo) > 0.0:
        return 0.0
    return optimize.brentq(res, lo, hi, xtol=1e-3, rtol=1e-3)


def sigma_crit_cold_profile(h_states_profile, qmod, tau_target_s=T_UNIV_S, method='wall_hydro_bounce', dP_mode='frozen_comp'):
    ln_target = np.log(tau_target_s)
    pts = []
    for hst in h_states_profile:
        if dP_mode == 'frozen_inc':
            qst = qmod.frozen_flavor_at_P(hst['P'], 0.0, hst)
            dP, n_Q = qst['nB'] * (hst['g_H'] - qst['g_Q']), qst['nB']
        else:
            qst = qmod.frozen_flavor_at_g(hst['g_H'], 0.0, hst)
            if qst is None:
                continue
            dP, n_Q = qst['P'] - hst['P'], qst['nB']
        if dP > 0.0:
            pts.append((dP, hst['eps'], hst['P'], hst['nB'], n_Q))
    if not pts:
        return 0.0

    def min_ln_tau(sig):
        best = np.inf
        for dP, rho_H, P_H, n_H, n_Q in pts:
            if method == 'wall_hydro_bounce':
                r = quantum_wall_hydro_bounce(sig, dP, rho_H, n_H, n_Q)
            elif method == 'wall_hydro_bounce_w':
                r = quantum_wall_hydro_bounce(sig, dP, rho_H, n_H, n_Q, use_enthalpy_P=P_H)
            elif method == 'wall_hydro_wkb':
                r = quantum_wkb_iida_sato(sig, dP, rho_H, n_H, n_Q, include_wall_mass=True)
            else:
                r = quantum_wkb_iida_sato(sig, dP, rho_H, n_H, n_Q, include_wall_mass=False)
            if r['ln_tau'] < best:
                best = r['ln_tau']
        return best

    if min_ln_tau(500.0) < ln_target:
        return np.inf
    lo, hi = 1.0, 150.0
    while min_ln_tau(lo) > ln_target and lo > 0.05:
        lo *= 0.5
    while min_ln_tau(hi) < ln_target and hi < 1000.0:
        hi *= 1.5
    if min_ln_tau(lo) >= ln_target:
        return 0.0
    return optimize.brentq(lambda s: min_ln_tau(s) - ln_target, lo, hi, xtol=1e-3, rtol=1e-3)


def build_star_shells(seq, Pc_star):
    """Precompute radial shell proper volumes dV [fm^3] and radii r [km] once per star."""
    prof = solve_tov_star(Pc_star, seq['P_arr'], seq['e_arr'], seq['n_arr'], return_profile=True)
    r_km, P_prof, e_lam = prof['r_km'], prof['P_prof'], prof['e_lam']
    st_list = [st for st in seq['states'] if st['P'] <= Pc_star]
    if len(st_list) < 2:
        return []
    P_rev, r_rev, el_rev = P_prof[::-1], r_km[::-1], e_lam[::-1]
    Ps = np.array([s['P'] for s in st_list])
    rs = np.interp(Ps, P_rev, r_rev)
    els = np.interp(Ps, P_rev, el_rev)
    edges = np.zeros(len(rs) + 1)
    edges[0], edges[-1] = rs[0], 0.0
    for i in range(1, len(rs)):
        edges[i] = 0.5 * (rs[i - 1] + rs[i])
    shells = []
    for i, st in enumerate(st_list):
        if edges[i] > edges[i + 1] and st['T'] > 1e-6:
            dV = (4.0 * np.pi / 3.0) * (edges[i]**3 - edges[i + 1]**3) * np.sqrt(els[i]) * FM3_TO_KM3
            shells.append((st, float(rs[i]), float(dV)))
    return shells


def full_star_thermal_sigma_crit(shells, qmod, tau_target_s=10.0, mode='frozen_comp', prefactor='ckvv'):
    """Exact full-proper-volume integrated thermal sigma_crit [MeV/fm^2] and peak radius r_pk [km]."""
    cache = []
    for st, r_val, dV in shells:
        if mode == 'frozen_comp':
            qst = qmod.frozen_flavor_at_g(st['g_H'], st['T'], st)
            if qst is not None and qst['P'] > st['P']:
                cache.append((st, r_val, dV, qst['P'] - st['P'], qst['w'] - (st['eps'] + st['P']), None))
        elif mode == 'frozen_inc':
            qst = qmod.frozen_flavor_at_P(st['P'], st['T'], st)
            dP = qst['nB'] * (st['g_H'] - qst['g_Q'])
            if dP > 0.0:
                cache.append((st, r_val, dV, dP, qst['w'] - (st['eps'] + st['P']), None))
        else:
            lcn_c = qmod.precompute_lcn(st)
            if lcn_c[1] > 0.0:
                gcn_res = qmod.saddle_point_droplet(st, 50.0, charge_mode='GCN', lcn_cache=lcn_c)
                dP_gcn = gcn_res['dP'] if gcn_res is not None else lcn_c[1] * HBARC
                cache.append((st, r_val, dV, None, dP_gcn, lcn_c))
    if not cache:
        return 0.0, 0.0
    if mode.startswith('saddle_'):
        # Evaluate highest-driving shells first so negligible shells (exp(-45) < 3e-20) are safely skipped
        cache.sort(key=lambda item: (item[4]**2) * item[0]['T'], reverse=True)

    def log_rate(sig):
        lts, best_lt, r_pk = [], -np.inf, 0.0
        for st, r_val, dV, dP, dw, lcn_c in cache:
            if dP is not None:
                T_m = st['T']
                R_s = 2.0 * sig / dP
                G0 = thermal_prefactor_ckvv(sig, T_m, R_s, dw, st['nB']) if prefactor == 'ckvv' else ((T_m / HBARC)**4) * C_FM_S
                lt = np.log(dV) + np.log(max(G0, 1e-300)) - (16.0 * np.pi / 3.0) * (sig**3) / (dP**2 * T_m)
            else:
                dP_gcn = dw
                T_m = st['T']
                if best_lt > -np.inf:
                    # Strict upper bound: W_*(saddle_min) >= W_*(GCN), ln(dV*G0) < 200
                    w_lb = (16.0 * np.pi / 3.0) * (sig**3) / (max(dP_gcn, 1e-6)**2 * T_m)
                    if (np.log(dV) + 190.0 - w_lb) < best_lt - 45.0:
                        continue
                res = thermal_nucleation_state(st, qmod, sig, mode, dV, prefactor, lcn_c)
                if not np.isfinite(res['ln_tau']):
                    continue
                lt = -res['ln_tau']
            lts.append(lt)
            if lt > best_lt:
                best_lt, r_pk = lt, r_val
        if not lts:
            return -np.inf, 0.0
        m = max(lts)
        return m + np.log(sum(np.exp(t - m) for t in lts)), r_pk

    target = -np.log(tau_target_s)
    if log_rate(1.0)[0] < target:
        return 0.0, 0.0
    lo, hi = 1.0, 150.0
    while log_rate(hi)[0] > target and hi < 1000.0:
        hi *= 1.5
    sig_sol = optimize.brentq(lambda s: log_rate(s)[0] - target, lo, hi, xtol=1e-3, rtol=1e-3)
    return sig_sol, log_rate(sig_sol)[1]


def gw170817_lambda_tilde(M1, L1, M2, L2):
    return (16.0 / 13.0) * ((M1 + 12.0 * M2) * M1**4 * L1 + (M2 + 12.0 * M1) * M2**4 * L2) / (M1 + M2)**5


# ---------------------------------------------------------------------------
# Main Verification Driver (Reproduces ALL Results & Assertions)
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    print("=" * 90)
    print("PC-4625 VERIFICATION SUITE (REV. 1): Cold + Hot PNS Nucleation & Two-Family Coexistence")
    print("=" * 90)

    # ------------------------------------------------------------------
    # SECTION 1: EOS Thermodynamic Consistency, Cold TOV, Nuclear Window
    # ------------------------------------------------------------------
    print("\n[SECTION 1] EOS Thermodynamic Consistency, Cold TOV & Nuclear Stability Window")
    nuc_eos = ['SFHo', 'SFHx', 'DD2', 'GM1']
    hyp_eos = ['SFHoY', 'SFHo-c', 'DD2Y', 'BHBLp']
    all_eos = nuc_eos + hyp_eos + ['SFHoY*']
    models, cold_seqs, stars_14, stars_hi = {}, {}, {}, {}

    for name in all_eos:
        m = RMFModel(name)
        models[name] = m
        st0 = m.solve_state(0.32, 0.0, YL=None, include_muons=True)
        stH = m.solve_state(0.32, 35.0, YL=0.25, include_muons=False)
        dn = 1e-4
        sp = m.solve_state(0.32 + dn, 35.0, YL=0.25, include_muons=False, guess=stH['sol'])
        sm = m.solve_state(0.32 - dn, 35.0, YL=0.25, include_muons=False, guess=stH['sol'])
        gd_err = abs(((sp['g_H'] - sm['g_H']) / (sp['P'] - sm['P'])) * 0.32 - 1.0)
        assert st0['g_H_euler_err'] < 1e-8 and stH['g_H_euler_err'] < 1e-8, f"Euler error {name}"
        assert gd_err < 1e-5, f"Gibbs-Duhem error {name}: {gd_err}"

        seq = build_cold_sequence(m)
        cold_seqs[name] = seq
        s14 = find_star_by_M_or_MB(seq, 1.40, 'M', compute_tidal=True)
        if seq['Mmax'] >= 2.005:
            M_hi = 2.00
        elif seq['Mmax'] >= 1.985:
            M_hi = 1.98
        else:
            M_hi = round(seq['Mmax'] - 0.02, 2)
        shi = find_star_by_M_or_MB(seq, M_hi, 'M', compute_tidal=True)
        stars_14[name] = s14
        stars_hi[name] = (M_hi, shi)
        tag = " [non-2Msun diagnostic]" if name == 'SFHoY*' else ""
        print(f"  {name:6s} | Euler={stH['g_H_euler_err']:.1e} MeV, GD={gd_err:.1e} | "
              f"Mmax={seq['Mmax']:.3f} Msun (nc={seq['stars'][-1]['nBc']:.2f}) | "
              f"R1.4={s14['R']:.2f} km, L1.4={s14['Lambda']:5.1f}, MB1.4={s14['MB']:.3f} | "
              f"R({M_hi:.2f})={shi['R']:.2f} km, MB({M_hi:.2f})={shi['MB']:.3f}{tag}")

    # Verify published cold TOV benchmarks (Steiner+ 1207.2184, Fortin+ 1711.09427 Table 3, Banik+ 1404.6173)
    assert abs(cold_seqs['SFHo']['Mmax'] - 2.059) < 0.015 and abs(stars_14['SFHo']['R'] - 11.88) < 0.12
    assert abs(cold_seqs['SFHx']['Mmax'] - 2.130) < 0.015 and abs(stars_14['SFHx']['R'] - 11.97) < 0.12
    assert abs(cold_seqs['DD2']['Mmax'] - 2.42) < 0.02 and abs(stars_14['DD2']['R'] - 13.21) < 0.12
    assert abs(cold_seqs['SFHoY']['Mmax'] - 1.99) < 0.015 and abs(cold_seqs['SFHo-c']['Mmax'] - 2.03) < 0.015
    assert abs(cold_seqs['DD2Y']['Mmax'] - 2.04) < 0.02 and abs(cold_seqs['BHBLp']['Mmax'] - 2.11) < 0.02
    assert abs(cold_seqs['SFHoY*']['Mmax'] - 1.75) < 0.02

    print("\n  Generalized udQM nuclear-stability window B_eff in [B_min(sigma_s0), B_max] (A_min >= 300):")
    for a4 in [1.00, 0.90, 0.85, 0.80, 0.75, 0.70]:
        B_max = 56.51 * a4
        b20 = nuclear_stability_Beff_min(a4, 20.0, 300.0)
        b30 = nuclear_stability_Beff_min(a4, 30.0, 300.0)
        bmid = 0.5 * (b20 + B_max)
        print(f"    a4={a4:.2f}: B_min(sig0=20)={b20:5.2f}, B_min(sig0=30)={b30:5.2f}, B_mid={bmid:5.2f}, "
              f"B_max={B_max:5.2f} MeV/fm^3 | Mmax_udQS(B_mid)={15.17/np.sqrt(bmid):.2f} Msun")
    assert abs(nuclear_stability_Beff_min(1.0, 20.0, 300.0) - 49.82) < 0.25

    # ------------------------------------------------------------------
    # SECTION 2: Unified Relativistic Wall+Hydro Bounce vs Ren & Zhang (2020)
    #            including BOTH HM1 and HM2 (+ large lepton fraction)
    # ------------------------------------------------------------------
    print("\n[SECTION 2] Unified Relativistic Wall+Hydro Bounce vs Ren-Zhang (2006.09604, HM1 & HM2)")
    F0 = F_wall_hydro(0.0)
    F_asym = F_wall_hydro(1.0e6) / ((5.0 / 8.0) * np.sqrt(2.0e6))
    sig_t, dP_t, rho_t, nH_t, nQ_t = 35.0, 10.0, 450.0, 0.45, 0.52
    R0_t = 3.0 * sig_t / dP_t
    CM_t = 4.0 * np.pi * rho_t * ((1.0 - nQ_t / nH_t)**2)
    def direct_int(R):
        U = 4.0 * np.pi * sig_t * R**2 - (4.0 * np.pi / 3.0) * dP_t * R**3
        M = 4.0 * np.pi * sig_t * R**2 + CM_t * R**3
        assert U - 2.0 * M <= 1e-12, "U - 2 M_tot must be <= 0 everywhere!"
        return np.sqrt(max(2.0 * M * U - U * U, 0.0))
    SE_quad = (2.0 / HBARC) * integrate.quad(direct_int, 0.0, R0_t, epsabs=1e-10, epsrel=1e-10)[0]
    SE_ana = quantum_wall_hydro_bounce(sig_t, dP_t, rho_t, nH_t, nQ_t)['S_E']
    rel_err_SE = abs(SE_quad - SE_ana) / SE_ana
    print(f"  Exact identities: F(0)={F0:.12f}, F(1e6)/[(5/8)sqrt(2e6)]={F_asym:.6f}, "
          f"|S_E(quad)-S_4*F|/S_E={rel_err_SE:.2e}, E_min(wall+hydro)=0 identically")
    assert abs(F0 - 1.0) < 1e-12 and abs(F_asym - 1.0) < 1e-3 and rel_err_SE < 1e-9

    hm1_eq23 = build_hm1_ren_zhang()
    s14_hm1 = find_star_by_M_or_MB(hm1_eq23, 1.40, 'M')
    s20_hm1 = find_star_by_M_or_MB(hm1_eq23, 2.00, 'M')
    q52 = udQMModel(52.0, 1.0)
    print(f"\n  Cold (T=0) sigma_crit [MeV/fm^2] at B_eff=52.0, a4=1.0 (1.4 Msun: 13.8 Gyr; 2.0 Msun: 13.8 Gyr / 1 yr):")
    print(f"  {'EOS':10s} {'Cross?':6s} | {'RZ(hydro,1.4)':>13s} | {'WH_inc(1.4)':>11s} {'WH_WKB(1.4)':>11s} {'WH_cmp(1.4)':>11s} | {'WH_cmp(2.0,13.8G/1y)':>20s}")
    cold_check = {}
    for label, seq, s14, s20 in [
        ('HM1(Eq23)', hm1_eq23,          s14_hm1,          s20_hm1),
        ('SFHo',      cold_seqs['SFHo'], stars_14['SFHo'], stars_hi['SFHo'][1]),
        ('SFHx',      cold_seqs['SFHx'], stars_14['SFHx'], stars_hi['SFHx'][1]),
        ('DD2',       cold_seqs['DD2'],  stars_14['DD2'],  stars_hi['DD2'][1]),
        ('GM1',       cold_seqs['GM1'],  stars_14['GM1'],  stars_hi['GM1'][1]),
    ]:
        p14 = [st for st in seq['states'] if st['P'] <= s14['Pc']]
        p20 = [st for st in seq['states'] if st['P'] <= s20['Pc']]
        cross = any(st['nB'] >= q52.frozen_flavor_at_P(st['P'], 0.0, st)['nB'] for st in p14)
        sc_rz = sigma_crit_cold_profile(p14, q52, T_UNIV_S, 'hydro_only_wkb', 'frozen_inc')
        sc_wi = sigma_crit_cold_profile(p14, q52, T_UNIV_S, 'wall_hydro_bounce', 'frozen_inc')
        sc_wk = sigma_crit_cold_profile(p14, q52, T_UNIV_S, 'wall_hydro_wkb', 'frozen_inc')
        sc_wc = sigma_crit_cold_profile(p14, q52, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
        sc_20u = sigma_crit_cold_profile(p20, q52, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
        sc_20y = sigma_crit_cold_profile(p20, q52, T_YR_S, 'wall_hydro_bounce', 'frozen_comp')
        cold_check[label] = (sc_rz, sc_wi, sc_wk, sc_wc, sc_20u, sc_20y)
        rz_str = "inf(div)" if not np.isfinite(sc_rz) else f"{sc_rz:8.1f}"
        print(f"  {label:10s} {str(cross):6s} | {rz_str:>13s} | {sc_wi:11.1f} {sc_wk:11.1f} {sc_wc:11.1f} | {sc_20u:9.1f} / {sc_20y:8.1f}")
    assert cold_check['SFHo'][0] > 200.0 and cold_check['SFHo'][3] < 40.0
    assert cold_check['DD2'][0] > 2.5 * cold_check['DD2'][1]

    # Reproduce 2006.09604 Sec. IV.B Fig. 6/7 HM1 & HM2 benchmarks (with & without large Sk15-like lepton fraction)
    P_hm1_f6 = [0.4, 1.0, 2.0, 5.0, 10.0, 20.0, 30.0, 40.0, 50.0, 100.0, 250.0]
    n_hm1_f6 = [0.085, 0.122, 0.148, 0.185, 0.222, 0.270, 0.307, 0.338, 0.365, 0.49, 0.78]
    P_hm2_f6 = [0.4, 1.0, 1.5, 5.0, 10.0, 20.0, 30.0, 40.0, 50.0, 100.0, 250.0]
    n_hm2_f6 = [0.115, 0.175, 0.220, 0.231, 0.246, 0.275, 0.304, 0.334, 0.364, 0.49, 0.80]
    fe_sk15 = lambda P: min(0.22, 0.04 + 0.16 * (P / 50.0)**0.7)
    print("\n  arXiv:2006.09604 Sec. IV.B Fig. 6/7 Benchmarks (HM1 & HM2, cold 1.4 Msun, 13.8 Gyr):")
    hm2_low_check = None
    for lbl, Pk, nk, fef in [
        ('HM1(Fig6, fe=0)',       P_hm1_f6, n_hm1_f6, None),
        ('HM1(Fig6, fe->0.20)',   P_hm1_f6, n_hm1_f6, fe_sk15),
        ('HM2(Fig6, fe=0)',       P_hm2_f6, n_hm2_f6, None),
        ('HM2(Fig6, fe->0.20)',   P_hm2_f6, n_hm2_f6, fe_sk15),
    ]:
        seq_b = build_piecewise_nP_benchmark(Pk, nk, fef)
        s14_b = find_star_by_M_or_MB(seq_b, 1.40, 'M')
        p14_b = [st for st in seq_b['states'] if st['P'] <= s14_b['Pc']]
        vals = []
        for B in [52.0, 54.0, 56.0, 57.0]:
            qB = udQMModel(B, 1.0)
            rz = sigma_crit_cold_profile(p14_b, qB, T_UNIV_S, 'hydro_only_wkb', 'frozen_inc')
            wc = sigma_crit_cold_profile(p14_b, qB, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            vals.append(f"B={B:.0f}:{rz:5.1f}/{wc:4.1f}")
            if lbl == 'HM2(Fig6, fe->0.20)' and B == 57.0:
                hm2_low_check = (rz, wc)
        print(f"    {lbl:20s} (R1.4={s14_b['R']:.2f} km, Pc={s14_b['Pc']:.1f}) | RZ/WH_cmp: " + " | ".join(vals))
    assert hm2_low_check[0] < 21.0 and hm2_low_check[1] < 16.0, "HM2+large fe must allow sigma_s <= 20!"

    # ------------------------------------------------------------------
    # SECTION 3: Crossover T_co, 5-Stage PNS, Cold-Accretion vs Hot-PNS
    #            Channels, and Critical Birth Mass M_birth^crit(sigma_s)
    # ------------------------------------------------------------------
    print("\n[SECTION 3] Crossover T_co, Hot PNS vs Cold-Accretion Channels & Critical Birth Mass (a4=1)")
    q54 = udQMModel(54.0, 1.0)
    sfho = models['SFHo']
    st0_45 = sfho.solve_state(0.45, 0.0, YL=None, include_muons=True)
    q0_45 = q54.frozen_flavor_at_g(st0_45['g_H'], 0.0, st0_45)
    dP0_45 = q0_45['P'] - st0_45['P']
    eta0_45 = 3.0 * st0_45['eps'] * ((1.0 - q0_45['nB'] / st0_45['nB'])**2) / dP0_45
    F0_45 = F_wall_hydro(eta0_45)
    print(f"  T_co(SFHo, nB=0.45 fm^-3, P={st0_45['P']:.1f} MeV/fm^3, B=54, a4=1; dP0={dP0_45:.2f}, eta={eta0_45:.3f}, F={F0_45:.3f}):")
    Ts_tco = np.geomspace(0.5, 40.0, 26)
    tco_cache = {}
    for YL_val in (None, 0.25):
        arr = []
        g_t = None
        for t in Ts_tco:
            hs = sfho.solve_state(0.45, t, YL=YL_val, include_muons=(YL_val is None and t < 1.0), guess=g_t)
            g_t = hs['sol']
            qs = q54.frozen_flavor_at_g(hs['g_H'], t, hs)
            arr.append((t, hs, qs))
        tco_cache[YL_val] = arr
    for sig in [25.0, 35.0, 50.0, 70.0, 100.0]:
        def find_tco(YL_val):
            def diff_at(hs, qs):
                if qs is None or qs['P'] <= hs['P']:
                    return np.nan
                th = thermal_nucleation_state(hs, q54, sig, 'frozen_comp', V_CORE_FM3)
                qm = quantum_wall_hydro_bounce(sig, qs['P'] - hs['P'], hs['eps'], hs['nB'], qs['nB'], V_CORE_FM3)
                return th['ln_tau'] - qm['ln_tau']
            def diff(Tm):
                hs = sfho.solve_state(0.45, Tm, YL=YL_val, include_muons=(YL_val is None and Tm < 1.0))
                qs = q54.frozen_flavor_at_g(hs['g_H'], Tm, hs)
                return diff_at(hs, qs)
            vs = [diff_at(hs, qs) for _, hs, qs in tco_cache[YL_val]]
            for i in range(len(Ts_tco) - 1):
                if np.isfinite(vs[i]) and np.isfinite(vs[i + 1]) and vs[i] * vs[i + 1] <= 0.0:
                    return optimize.brentq(diff, Ts_tco[i], Ts_tco[i + 1], xtol=1e-3)
            return np.nan
        t_nu0, t_yl25 = find_tco(None), find_tco(0.25)
        t_ana = (32.0 * HBARC * dP0_45) / (81.0 * np.pi * sig * F0_45) * (170.0 / 215.0)
        print(f"    sigma={sig:5.1f}: T_co(Y_nu=0)={t_nu0:5.2f} MeV (analytic~{t_ana:4.2f}) | T_co(Y_L=0.25)={t_yl25:5.2f} MeV")

    # Build and cache PNS isentrope sequences for ALL 8 active RMF EOSs ONCE!
    active_eos = nuc_eos + hyp_eos
    pns_Tmax, pns_Delep = {}, {}
    shells_14_T, shells_hi_T, shells_14_D, shells_hi_D = {}, {}, {}, {}
    pns_eq_flags = {}
    for name in active_eos:
        m = models[name]
        pns_Tmax[name] = build_pns_isentrope_sequence(m, 2.0, 0.25)
        pns_Delep[name] = build_pns_isentrope_sequence(m, 1.5, None)
        s14 = stars_14[name]
        _, shi = stars_hi[name]
        st14_T = find_star_by_M_or_MB(pns_Tmax[name], s14['MB'], 'MB')
        sthi_T = find_star_by_M_or_MB(pns_Tmax[name], shi['MB'], 'MB')
        st14_D = find_star_by_M_or_MB(pns_Delep[name], s14['MB'], 'MB')
        sthi_D = find_star_by_M_or_MB(pns_Delep[name], shi['MB'], 'MB')
        pns_eq_flags[name] = (sthi_T is not None, sthi_D is not None)
        shells_14_T[name] = build_star_shells(pns_Tmax[name], st14_T['Pc'])
        shells_hi_T[name] = build_star_shells(pns_Tmax[name], (sthi_T or pns_Tmax[name]['stars'][-1])['Pc'])
        shells_14_D[name] = build_star_shells(pns_Delep[name], st14_D['Pc'])
        shells_hi_D[name] = build_star_shells(pns_Delep[name], (sthi_D or pns_Delep[name]['stars'][-1])['Pc'])

    # Full 5-stage track on SFHo
    pns_t0_sfho = build_pns_isentrope_sequence(sfho, 1.5, 0.35)
    pns_tC_sfho = build_pns_isentrope_sequence(sfho, 1.0, None)
    sh14_t0 = build_star_shells(pns_t0_sfho, find_star_by_M_or_MB(pns_t0_sfho, stars_14['SFHo']['MB'], 'MB')['Pc'])
    sh20_t0 = build_star_shells(pns_t0_sfho, (find_star_by_M_or_MB(pns_t0_sfho, stars_hi['SFHo'][1]['MB'], 'MB') or pns_t0_sfho['stars'][-1])['Pc'])
    sh14_tC = build_star_shells(pns_tC_sfho, find_star_by_M_or_MB(pns_tC_sfho, stars_14['SFHo']['MB'], 'MB')['Pc'])
    sh20_tC = build_star_shells(pns_tC_sfho, (find_star_by_M_or_MB(pns_tC_sfho, stars_hi['SFHo'][1]['MB'], 'MB') or pns_tC_sfho['stars'][-1])['Pc'])

    print("\n  Full 5-stage PNS + cold evolution on SFHo (B_eff=54.0, a4=1.00; tau_PNS=10 s, full proper volume):")
    p14_sfho = [st for st in cold_seqs['SFHo']['states'] if st['P'] <= stars_14['SFHo']['Pc']]
    p20_sfho = [st for st in cold_seqs['SFHo']['states'] if st['P'] <= stars_hi['SFHo'][1]['Pc']]
    sfho_54_cache = {}
    for stg, sh14, sh20 in [
        ('t0(S=1.5, YL=0.35)',   sh14_t0,             sh20_t0),
        ('tTmax(S=2.0, YL=0.25)',shells_14_T['SFHo'], shells_hi_T['SFHo']),
        ('tDelep(S=1.5, Ynu=0)', shells_14_D['SFHo'], shells_hi_D['SFHo']),
        ('tCool(S=1.0, Ynu=0)',  sh14_tC,             sh20_tC),
    ]:
        f14, _ = full_star_thermal_sigma_crit(sh14, q54, 10.0, 'frozen_comp')
        f20, _ = full_star_thermal_sigma_crit(sh20, q54, 10.0, 'frozen_comp')
        s14_m, _ = full_star_thermal_sigma_crit(sh14, q54, 10.0, 'saddle_min')
        s20_m, _ = full_star_thermal_sigma_crit(sh20, q54, 10.0, 'saddle_min')
        sfho_54_cache[stg] = (f14, f20, s14_m, s20_m)
        Tc14, Yp14 = sh14[-1][0]['T'], sh14[-1][0]['fracs']['p']
        Tc20 = sh20[-1][0]['T']
        print(f"    {stg:22s} | Tc14={Tc14:4.1f}, Yp14={Yp14:.3f}, Tc20={Tc20:4.1f} | "
              f"frozen: 1.4={f14:5.1f}, 2.0={f20:5.1f} | saddle_min: 1.4={s14_m:5.1f}, 2.0={s20_m:5.1f}")
    c14_54 = sigma_crit_cold_profile(p14_sfho, q54, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
    c20_54u = sigma_crit_cold_profile(p20_sfho, q54, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
    c20_54y = sigma_crit_cold_profile(p20_sfho, q54, T_YR_S, 'wall_hydro_bounce', 'frozen_comp')
    print(f"    {'cold(T=0, Ynu=0)':22s} | Tc14= 0.0, Yp14={p14_sfho[-1]['fracs']['p']:.3f}, Tc20= 0.0 | "
          f"frozen: 1.4(13.8G)={c14_54:4.1f}, 2.0(13.8G/1y)={c20_54u:4.1f}/{c20_54y:4.1f}")

    t14_f, t20_f, t14_s, t20_s = sfho_54_cache['tTmax(S=2.0, YL=0.25)']
    d14_f, d20_f, d14_s, d20_s = sfho_54_cache['tDelep(S=1.5, Ynu=0)']
    assert d14_f > t14_f and d14_s > t14_s + 10.0

    # Multi-EOS a4=1.00 table explicitly showing BOTH Hot-PNS birth window AND Cold-Accretion deficit
    print("\n  Nucleonic EOS scan at a4 = 1.00: Hot-PNS birth window vs Cold-Accretion 2.0 Msun (13.8 Gyr):")
    print(f"  {'EOS':5s} {'B_eff':>5s} | {'C14':>5s} {'C20(13.8G)':>10s} | {'Frz T14/D14':>11s} {'HotWin [lo,hi]':>15s} {'ColdAcc':>8s} | {'Sad HotWin':>13s}")
    for name in nuc_eos:
        p14 = [st for st in cold_seqs[name]['states'] if st['P'] <= stars_14[name]['Pc']]
        p20 = [st for st in cold_seqs[name]['states'] if st['P'] <= stars_hi[name][1]['Pc']]
        for B_eff in [49.82, 54.0, 56.46]:
            if name == 'SFHo' and B_eff == 54.0:
                c14, c20u = c14_54, c20_54u
                t14, t20, d14, d20 = t14_f, t20_f, d14_f, d20_f
                flo, fhi = max(c14, t14, d14), max(t20, d20)
                sad_str = f"{max(c14,t14_s,d14_s):5.1f}/{max(t20_s,d20_s):5.1f}"
            else:
                q = udQMModel(B_eff, 1.0)
                c14 = sigma_crit_cold_profile(p14, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
                c20u = sigma_crit_cold_profile(p20, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
                t14, _ = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'frozen_comp')
                t20, _ = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'frozen_comp')
                d14, _ = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'frozen_comp')
                d20, _ = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'frozen_comp')
                flo, fhi = max(c14, t14, d14), max(t20, d20)
                if B_eff == 54.0:
                    st14_m, _ = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'saddle_min')
                    st20_m, _ = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'saddle_min')
                    sd14_m, _ = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'saddle_min')
                    sd20_m, _ = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'saddle_min')
                    sad_str = f"{max(c14,st14_m,sd14_m):5.1f}/{max(st20_m,sd20_m):5.1f}"
                else:
                    sad_str = "     ---     "
            assert c20u < flo, f"Expected cold accretion closed at 2.0 Msun for {name}, B={B_eff}"
            print(f"  {name:5s} {B_eff:5.2f} | {c14:5.1f} {c20u:10.1f} | {t14:5.1f}/{d14:5.1f} [{flo:5.1f},{fhi:5.1f}] {c20u-flo:+8.1f} | {sad_str:>13s}")

    # Critical PNS birth mass M_birth^crit(sigma_s) and near-Mmax cold check
    print("\n  Mass dependence sigma_crit(M) [MeV/fm^2] (Hot PNS birth vs Cold 13.8 Gyr):")
    for name, B_eff, a4, M_vals in [
        ('SFHo', 54.0,  1.00, [1.40, 1.60, 1.70, 1.80, 1.90, 1.95, 2.00, 2.04]),
        ('SFHo', 44.74, 0.85, [1.40, 1.70, 1.80, 1.90, 1.95, 2.00, 2.04]),
        ('DD2',  54.0,  1.00, [1.40, 1.60, 1.80, 1.90, 2.00]),
    ]:
        q = udQMModel(B_eff, a4)
        print(f"    {name} (B_eff={B_eff}, a4={a4:.2f}; PNS MBmax T/D={pns_Tmax[name]['MBmax']:.3f}/{pns_Delep[name]['MBmax']:.3f}):")
        for Mv in M_vals:
            sM = find_star_by_M_or_MB(cold_seqs[name], Mv, 'M')
            pM = [st for st in cold_seqs[name]['states'] if st['P'] <= sM['Pc']]
            cM = sigma_crit_cold_profile(pM, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            stT = find_star_by_M_or_MB(pns_Tmax[name], sM['MB'], 'MB')
            stD = find_star_by_M_or_MB(pns_Delep[name], sM['MB'], 'MB')
            shT = build_star_shells(pns_Tmax[name], (stT or pns_Tmax[name]['stars'][-1])['Pc'])
            shD = build_star_shells(pns_Delep[name], (stD or pns_Delep[name]['stars'][-1])['Pc'])
            tM, _ = full_star_thermal_sigma_crit(shT, q, 10.0, 'frozen_comp')
            dM, _ = full_star_thermal_sigma_crit(shD, q, 10.0, 'frozen_comp')
            eq_tag = "" if (stT is not None and stD is not None) else "*"
            print(f"      M={Mv:4.2f} (MB={sM['MB']:.3f}{eq_tag:1s}): Cold(13.8G)={cM:5.1f} | Hot Tmax={tM:5.1f}, Delep={dM:5.1f}, maxHot={max(tM,dM):5.1f}")

    # ------------------------------------------------------------------
    # SECTION 4: Fine a4 Phase Diagram, Full (a4, B_eff) Cold-Accretion
    #            Audit & Global Minimum sigma_min^PNS(1.4 Msun)
    # ------------------------------------------------------------------
    print("\n[SECTION 4] Perturbative QCD (a4 <= 1) Phase Diagram, Cold-Accretion Audit & Min sigma_s")
    a4_list = [1.00, 0.95, 0.90, 0.85, 0.80, 0.75, 0.70]
    B_min_map = {a4: nuclear_stability_Beff_min(a4, 20.0, 300.0) for a4 in a4_list}
    B_max_map = {a4: 56.51 * a4 - 0.05 for a4 in a4_list}
    B_mid_map = {a4: 0.5 * (B_min_map[a4] + 56.51 * a4) for a4 in a4_list}
    sfho_a4_win = {}
    cold_acc_open_count = 0
    min_open_lo = (1e9, None)

    for name in nuc_eos:
        p14 = [st for st in cold_seqs[name]['states'] if st['P'] <= stars_14[name]['Pc']]
        p20 = [st for st in cold_seqs[name]['states'] if st['P'] <= stars_hi[name][1]['Pc']]
        print(f"\n  EOS = {name} (Mmax={cold_seqs[name]['Mmax']:.2f}, R1.4={stars_14[name]['R']:.2f} km):")
        print(f"    {'a4':>4s} {'B_mid':>6s} {'MmaxQS':>6s} | {'C14':>5s} {'C20(13.8G)':>10s} | "
              f"{'T14(r)':>11s} {'T20(r)':>11s} | {'D14(r)':>11s} {'D20(r)':>11s} | {'HotWin [lo, hi] (W)':>21s} {'ColdAcc':>7s}")
        for a4 in a4_list:
            B_eff = B_mid_map[a4]
            q = udQMModel(B_eff, a4)
            c14 = sigma_crit_cold_profile(p14, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            c20u = sigma_crit_cold_profile(p20, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            t14, rt14 = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'frozen_comp')
            t20, rt20 = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'frozen_comp')
            d14, rd14 = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'frozen_comp')
            d20, rd20 = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'frozen_comp')
            lo, hi = max(c14, t14, d14), max(t20, d20)
            if c20u > lo:
                cold_acc_open_count += 1
            if hi - lo > 1.0 and lo < min_open_lo[0]:
                min_open_lo = (lo, (name, a4, 'mid', B_eff, hi))
            if name == 'SFHo':
                sfho_a4_win[a4] = (c14, c20u, lo, hi, rt20, rd20)
            print(f"    {a4:4.2f} {B_eff:6.2f} {15.17/np.sqrt(B_eff):6.2f} | {c14:5.1f} {c20u:10.1f} | "
                  f"{t14:5.1f}({rt14:3.1f}) {t20:5.1f}({rt20:3.1f}) | "
                  f"{d14:5.1f}({rd14:3.1f}) {d20:5.1f}({rd20:3.1f}) | "
                  f"[{lo:5.1f},{hi:5.1f}]({hi - lo:+6.1f}) {c20u - lo:+7.1f}")
        # Also audit B_min and B_max edges at a4 in {0.85, 0.75, 0.70} for cold-accretion closure & minimum sigma_lo
        for a4 in [0.85, 0.75, 0.70]:
            for lbl, B_eff in [('min', B_min_map[a4]), ('max', B_max_map[a4])]:
                q = udQMModel(B_eff, a4)
                c14 = sigma_crit_cold_profile(p14, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
                c20u = sigma_crit_cold_profile(p20, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
                t14, _ = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'frozen_comp')
                t20, _ = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'frozen_comp')
                d14, _ = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'frozen_comp')
                d20, _ = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'frozen_comp')
                lo, hi = max(c14, t14, d14), max(t20, d20)
                if c20u > lo:
                    cold_acc_open_count += 1
                if hi - lo > 1.0 and lo < min_open_lo[0]:
                    min_open_lo = (lo, (name, a4, lbl, B_eff, hi))
                if name == 'SFHo' and lbl == 'max':
                    print(f"    {a4:4.2f} {B_eff:6.2f} (Bmax) | {c14:5.1f} {c20u:10.1f} | "
                          f"T={t14:4.1f}/{t20:5.1f} D={d14:4.1f}/{d20:5.1f}            | "
                          f"[{lo:5.1f},{hi:5.1f}]({hi - lo:+6.1f}) {c20u - lo:+7.1f}")

    print(f"\n  Nucleonic full-(EOS, a4, B_eff) cold-accretion audit at 2.00 Msun: open_count = {cold_acc_open_count} (STRICTLY CLOSED)")
    print(f"  Global min bare sigma_lo(1.4 Msun) with open hot-PNS window: {min_open_lo[0]:.2f} MeV/fm^2 at {min_open_lo[1]}")
    assert cold_acc_open_count == 0
    assert sfho_a4_win[0.85][1] <= sfho_a4_win[0.85][0] + 0.05 and (sfho_a4_win[0.85][3] - sfho_a4_win[0.85][2]) > 100.0
    assert (sfho_a4_win[0.70][3] - sfho_a4_win[0.70][2]) < 1.0 and sfho_a4_win[0.70][4] > 7.0
    assert min_open_lo[0] < 24.0

    print("\n  Full-volume saddle_min (Coulomb-minimized) check on SFHo (mid-window B_eff):")
    for a4 in [1.00, 0.85, 0.75, 0.70]:
        q = udQMModel(B_mid_map[a4], a4)
        t14, rt14 = full_star_thermal_sigma_crit(shells_14_T['SFHo'], q, 10.0, 'saddle_min')
        t20, rt20 = full_star_thermal_sigma_crit(shells_hi_T['SFHo'], q, 10.0, 'saddle_min')
        d14, rd14 = full_star_thermal_sigma_crit(shells_14_D['SFHo'], q, 10.0, 'saddle_min')
        d20, rd20 = full_star_thermal_sigma_crit(shells_hi_D['SFHo'], q, 10.0, 'saddle_min')
        lo, hi = max(t14, d14), max(t20, d20)
        print(f"    a4={a4:.2f}, B={B_mid_map[a4]:5.2f} | T14={t14:5.1f}({rt14:3.1f}) T20={t20:5.1f}({rt20:3.1f}) | "
              f"D14={d14:5.1f}({rd14:3.1f}) D20={d20:5.1f}({rd20:3.1f}) | HotWin=[{lo:5.1f}, {hi:5.1f}] ({hi - lo:+6.1f})")
        if a4 == 0.70:
            assert (hi - lo) < 1.0 and rt20 > 7.0

    # ------------------------------------------------------------------
    # SECTION 5: Revised Hyperonic Test with 2 Msun-Supporting EOSs
    #            (SFHoY, SFHo-c, DD2Y of 1711.09427; BHBLp of 1404.6173)
    # ------------------------------------------------------------------
    print("\n[SECTION 5] Revised Hyperonic EOS Test (2 Msun-supporting: SFHoY, SFHo-c, DD2Y, BHBLp; m_sv = 548 MeV)")
    for name in hyp_eos:
        M_hi, shi = stars_hi[name]
        p14 = [st for st in cold_seqs[name]['states'] if st['P'] <= stars_14[name]['Pc']]
        phi = [st for st in cold_seqs[name]['states'] if st['P'] <= shi['Pc']]
        eqT, eqD = pns_eq_flags[name]
        print(f"  {name:6s} (Mmax={cold_seqs[name]['Mmax']:.3f}, M_hi={M_hi:.2f}, MB_hi={shi['MB']:.3f} | "
              f"PNS MBmax T/D={pns_Tmax[name]['MBmax']:.3f}/{pns_Delep[name]['MBmax']:.3f}, eqT={eqT}, eqD={eqD}):")
        for B_eff, a4 in [(54.0, 1.00), (44.74, 0.85), (39.13, 0.75), (36.33, 0.70)]:
            q = udQMModel(B_eff, a4, include_gluons=True, m_s_mev=M_SV_MEV)
            c14 = sigma_crit_cold_profile(p14, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            chi = sigma_crit_cold_profile(phi, q, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
            t14, rt14 = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'frozen_comp')
            thi, rthi = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'frozen_comp')
            d14, rd14 = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'frozen_comp')
            dhi, rdhi = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'frozen_comp')
            st14_m, _ = full_star_thermal_sigma_crit(shells_14_T[name], q, 10.0, 'saddle_min')
            sthi_m, _ = full_star_thermal_sigma_crit(shells_hi_T[name], q, 10.0, 'saddle_min')
            sd14_m, _ = full_star_thermal_sigma_crit(shells_14_D[name], q, 10.0, 'saddle_min')
            sdhi_m, _ = full_star_thermal_sigma_crit(shells_hi_D[name], q, 10.0, 'saddle_min')
            flo, fhi = max(c14, t14, d14), max(thi, dhi)
            slo, shi_m = max(c14, st14_m, sd14_m), max(sthi_m, sdhi_m)
            print(f"    a4={a4:.2f}, B={B_eff:5.2f} | C14={c14:4.1f}, C{M_hi:.2f}={chi:4.1f} | "
                  f"T={t14:4.1f}({rt14:3.1f})/{thi:5.1f}({rthi:3.1f}) D={d14:4.1f}({rd14:3.1f})/{dhi:5.1f}({rdhi:3.1f}) | "
                  f"frz:[{flo:4.1f},{fhi:5.1f}]({fhi-flo:+6.1f}) | sad:[{slo:4.1f},{shi_m:5.1f}]({shi_m-slo:+6.1f})")
            if a4 == 1.00:
                assert (fhi - flo) > 35.0 and (shi_m - slo) > 60.0, f"{name} must stay OPEN at a4=1.00!"
            if name in ('SFHoY', 'SFHo-c') and a4 == 0.85:
                assert (fhi - flo) > 70.0 and (shi_m - slo) > 40.0, f"{name} must stay OPEN at a4=0.85!"
            if name == 'DD2Y' and a4 == 0.85:
                assert (fhi - flo) < 1.5 and (shi_m - slo) > 20.0
            if name in ('SFHoY', 'DD2Y', 'BHBLp') and a4 == 0.75:
                assert (fhi - flo) < 1.0 and (shi_m - slo) < 1.5, f"{name} must close at a4=0.75!"
            if a4 == 0.70:
                assert (fhi - flo) < 1.0 and (shi_m - slo) < 1.5, f"{name} must close at a4=0.70!"

    # Also verify strictly sub-M_{B,max}^{PNS} equilibrium masses on SFHoY (1.90 Msun) & SFHo-c (1.95 Msun)
    print("  Strictly equilibrium PNS check (M_B <= M_{B,max}^{PNS} at both Tmax and Delep):")
    for name, M_eq in [('SFHoY', 1.90), ('SFHo-c', 1.95)]:
        sM = find_star_by_M_or_MB(cold_seqs[name], M_eq, 'M')
        stT = find_star_by_M_or_MB(pns_Tmax[name], sM['MB'], 'MB')
        stD = find_star_by_M_or_MB(pns_Delep[name], sM['MB'], 'MB')
        assert stT is not None and stD is not None
        shT = build_star_shells(pns_Tmax[name], stT['Pc'])
        shD = build_star_shells(pns_Delep[name], stD['Pc'])
        t54, _ = full_star_thermal_sigma_crit(shT, q54, 10.0, 'frozen_comp')
        d54, _ = full_star_thermal_sigma_crit(shD, q54, 10.0, 'frozen_comp')
        q45 = udQMModel(44.74, 0.85)
        t45, _ = full_star_thermal_sigma_crit(shT, q45, 10.0, 'frozen_comp')
        d45, _ = full_star_thermal_sigma_crit(shD, q45, 10.0, 'frozen_comp')
        print(f"    {name:6s} M={M_eq:.2f} (MB={sM['MB']:.3f}): a4=1(B=54) HotT/D={t54:5.1f}/{d54:5.1f} | "
              f"a4=0.85(B=44.74) HotT/D={t45:5.1f}/{d45:5.1f}")
        assert max(t54, d54) > 100.0

    # ------------------------------------------------------------------
    # SECTION 6: Conversion Remnants, Endothermic Bound & GW170817/NICER
    # ------------------------------------------------------------------
    print("\n[SECTION 6] Conversion Remnants M_udQS(M_B), Energy Release & GW170817/NICER")
    qs_seqs = {}
    for B_eff, a4 in [(50.5, 1.00), (54.0, 1.00), (56.0, 1.00), (44.74, 0.85), (41.5, 0.85), (39.0, 0.70), (36.33, 0.70)]:
        q = udQMModel(B_eff, a4)
        Pcs = np.geomspace(5.0, 5.5 * B_eff, 36)
        sts = [solve_udqs_tov(B_eff, pc, a4=a4, compute_tidal=True) for pc in Pcs]
        imax = int(np.argmax([s['M'] for s in sts]))
        st = sts[:imax + 1]
        qs_seqs[(B_eff, a4)] = st
        Mmax, MBmax = st[-1]['M'], st[-1]['MB']
        R14 = np.interp(1.4, [s['M'] for s in st], [s['R'] for s in st])
        L14 = np.interp(1.4, [s['M'] for s in st], [s['Lambda'] for s in st])
        R20 = np.interp(2.0, [s['M'] for s in st], [s['R'] for s in st])
        MB20_sfho = stars_hi['SFHo'][1]['MB']
        Mrem20 = float(np.interp(MB20_sfho, [s['MB'] for s in st], [s['M'] for s in st]))
        Rrem20 = float(np.interp(MB20_sfho, [s['MB'] for s in st], [s['R'] for s in st]))
        Econv20 = (2.00 - Mrem20) * 17.87  # 10^53 erg
        print(f"  udQS(B={B_eff:5.2f}, a4={a4:.2f}, eps0={q.bulk_eps_min_mev():5.1f}): Mmax={Mmax:.3f} (MBmax={MBmax:.3f}), "
              f"R1.4={R14:.2f}, L1.4={L14:4.0f}, R2.0={R20:.2f} | SFHo2.0->M={Mrem20:.3f} (R={Rrem20:.2f}), E_conv={Econv20:+.2f}e53 erg")
        if B_eff == 39.0 and a4 == 0.70:
            assert Econv20 < 0.0, "SFHo 2.0 conversion at B=39, a4=0.70 must be endothermic!"

    print("\n  GW170817 binary tidal deformability Lambda_tilde (M_chirp = 1.186 Msun; 90% HPD: 70-720):")
    Mc = 1.186
    for q_rat in [1.00, 0.85, 0.73]:
        M1 = Mc * (1.0 + q_rat)**0.2 / (q_rat**0.6)
        M2 = q_rat * M1
        get_L = lambda seq, M: float(np.interp(M, [s['M'] for s in seq], [s['Lambda'] for s in seq]))
        lt_sfho = gw170817_lambda_tilde(M1, get_L(cold_seqs['SFHo']['stars'], M1), M2, get_L(cold_seqs['SFHo']['stars'], M2))
        lt_sfhx = gw170817_lambda_tilde(M1, get_L(cold_seqs['SFHx']['stars'], M1), M2, get_L(cold_seqs['SFHx']['stars'], M2))
        lt_dd2  = gw170817_lambda_tilde(M1, get_L(cold_seqs['DD2']['stars'],  M1), M2, get_L(cold_seqs['DD2']['stars'],  M2))
        lt_q100 = gw170817_lambda_tilde(M1, get_L(qs_seqs[(54.0, 1.00)], M1),  M2, get_L(qs_seqs[(54.0, 1.00)], M2))
        lt_q085 = gw170817_lambda_tilde(M1, get_L(qs_seqs[(44.74, 0.85)], M1), M2, get_L(qs_seqs[(44.74, 0.85)], M2))
        lt_q070 = gw170817_lambda_tilde(M1, get_L(qs_seqs[(36.33, 0.70)], M1), M2, get_L(qs_seqs[(36.33, 0.70)], M2))
        lt_mix  = gw170817_lambda_tilde(M1, get_L(qs_seqs[(44.74, 0.85)], M1), M2, get_L(cold_seqs['SFHo']['stars'], M2))
        print(f"    q={q_rat:.2f} (M1={M1:.3f}, M2={M2:.3f}): SFHo-SFHo={lt_sfho:4.0f}, SFHx-SFHx={lt_sfhx:4.0f}, DD2-DD2={lt_dd2:4.0f} | "
              f"udQS-udQS(1.0/0.85/0.70)={lt_q100:4.0f}/{lt_q085:4.0f}/{lt_q070:4.0f} | udQS(0.85)-SFHo={lt_mix:4.0f}")
        if q_rat == 1.00:
            assert 70.0 <= lt_sfho <= 720.0 and lt_q085 > 720.0

    # ------------------------------------------------------------------
    # SECTION 7: Comprehensive Systematic Sensitivity Budget
    # ------------------------------------------------------------------
    print("\n[SECTION 7] Systematic Sensitivity Budget (SFHo 1.4 Msun)")
    cs_D = shells_14_D['SFHo'][-1][0]
    q_off = udQMModel(54.0, 1.0, include_gluons=False)
    base = sigma_crit_thermal(cs_D, q54, 10.0, 'frozen_comp', V_CORE_FM3, 'ckvv')
    s_1ms = sigma_crit_thermal(cs_D, q54, 1e-3, 'frozen_comp', V_CORE_FM3, 'ckvv')
    s_100s = sigma_crit_thermal(cs_D, q54, 100.0, 'frozen_comp', V_CORE_FM3, 'ckvv')
    s_T4 = sigma_crit_thermal(cs_D, q54, 10.0, 'frozen_comp', V_CORE_FM3, 'T4')
    s_noglu = sigma_crit_thermal(cs_D, q_off, 10.0, 'frozen_comp', V_CORE_FM3, 'ckvv')
    s_fvol, _ = full_star_thermal_sigma_crit(shells_14_D['SFHo'], q54, 10.0, 'frozen_comp', 'ckvv')
    s_inc = sigma_crit_thermal(cs_D, q54, 10.0, 'frozen_inc', V_CORE_FM3, 'ckvv')
    s_lcn = sigma_crit_thermal(cs_D, q54, 10.0, 'saddle_LCN', V_CORE_FM3, 'ckvv')
    s_min = sigma_crit_thermal(cs_D, q54, 10.0, 'saddle_min', V_CORE_FM3, 'ckvv')
    s_gcn = sigma_crit_thermal(cs_D, q54, 10.0, 'saddle_GCN', V_CORE_FM3, 'ckvv')

    # Verify envelope-theorem stationarity dW/dR = 0 at saddle_min critical droplet
    sd_m = q54.saddle_point_droplet(cs_D, s_min, 'min')
    R_m, dR_m = sd_m['R_star'], 1e-5
    T_f, mu_Bf, mu_eHf = cs_D['T'] / HBARC, cs_D['mu_n'] / HBARC, cs_D['mu_e'] / HBARC
    mu_CHe = (cs_D['mu_p'] - cs_D['mu_n'] + cs_D['mu_e']) / HBARC
    PH_f = cs_D['P'] / HBARC
    def W_of_R_min(R_val):
        def dn_and_P(meQ):
            mCQ = mu_CHe - meQ
            nuq, _, Pu, _ = q54._quark_single_flavor((mu_Bf + 2.0 * mCQ) / 3.0, T_f)
            ndq, _, Pd, _ = q54._quark_single_flavor((mu_Bf - mCQ) / 3.0, T_f)
            _, Pg, _ = q54._gluon_thermo(T_f)
            lp = lepton_thermo(meQ, None, T_f, include_muons=False)
            return Pu + Pd + Pg + lp['P'] - q54.B_fm4, (2.0 * nuq - ndq) / 3.0 - lp['ne']
        me_sol = optimize.brentq(lambda m: m - mu_eHf - (8.0 / 5.0) * np.pi * ALPHA_EM * (R_val**2) * dn_and_P(m)[1], -1.0, 3.0, xtol=1e-13)
        PQ, dnC = dn_and_P(me_sol)
        return (-(4.0 * np.pi / 3.0) * (R_val**3) * (PQ - PH_f) + 4.0 * np.pi * (s_min / HBARC) * (R_val**2)
                - (16.0 / 15.0) * ALPHA_EM * (np.pi**2) * (dnC**2) * (R_val**5)) * HBARC
    dW_dR_err = abs((W_of_R_min(R_m + dR_m) - W_of_R_min(R_m - dR_m)) / (2.0 * dR_m))
    assert dW_dR_err < 1e-6, f"saddle_min stationarity violated: {dW_dR_err}"

    # Finite-T MRE curvature tension at (a4=1.0, B=54) AND at (a4=0.75, B=B_max=42.33)
    qD = q54.frozen_flavor_at_g(cs_D['g_H'], cs_D['T'], cs_D)
    dP_D, dw_D, T_D = qD['P'] - cs_D['P'], qD['w'] - (cs_D['eps'] + cs_D['P']), cs_D['T']
    gamma_D = (qD['mu_u']**2 + qD['mu_d']**2 + 2.0 * (np.pi**2 / 3.0) * T_D**2) / (8.0 * np.pi**2 * HBARC)
    def sig_curv(gam, dP_v, dw_v, T_v, nB_v, V_v):
        def fn(sig):
            Rs = (sig + np.sqrt(sig**2 + 2.0 * gam * dP_v)) / dP_v
            Ws = (4.0 * np.pi / 3.0) * sig * Rs**2 + (16.0 * np.pi / 3.0) * gam * Rs
            G0 = thermal_prefactor_ckvv(sig, T_v, Rs, dw_v, nB_v)
            return Ws / T_v - np.log(10.0 * V_v * max(G0, 1e-300))
        return optimize.brentq(fn, 0.5, 300.0, xtol=1e-4)
    s_curv = sig_curv(gamma_D, dP_D, dw_D, T_D, cs_D['nB'], V_CORE_FM3)

    q75max = udQMModel(B_max_map[0.75], 0.75)
    best_sc, best_sh = 0.0, None
    for st, r_val, dV in shells_14_D['SFHo']:
        qst = q75max.frozen_flavor_at_g(st['g_H'], st['T'], st)
        if qst is None or qst['P'] <= st['P']:
            continue
        sc = sigma_crit_thermal(st, q75max, 10.0, 'frozen_comp', dV, 'ckvv')
        if sc > best_sc:
            best_sc, best_sh = sc, (st, r_val, dV, qst)
    st75, r75, dV75, q75 = best_sh
    gam75 = (q75['mu_u']**2 + q75['mu_d']**2 + 2.0 * (np.pi**2 / 3.0) * st75['T']**2) / (8.0 * np.pi**2 * HBARC)
    s_curv75 = sig_curv(gam75, q75['P'] - st75['P'], q75['w'] - (st75['eps'] + st75['P']), st75['T'], st75['nB'], dV75)
    assert s_curv75 < 20.0, "MRE curvature at SFHo a4=0.75, Bmax drops bare sigma_crit below 20 MeV/fm^2!"

    lamD_e = HBARC / np.sqrt((4.0 * ALPHA_EM / np.pi) * (cs_D['mu_e']**2 + (np.pi**2 / 3.0) * T_D**2))
    lamD_q = HBARC / np.sqrt((4.0 * ALPHA_EM / np.pi) * ((4.0 / 3.0) * (qD['mu_u']**2 + (np.pi**2 / 3.0) * T_D**2)
                                                          + (1.0 / 3.0) * (qD['mu_d']**2 + (np.pi**2 / 3.0) * T_D**2)))

    c_rho = sigma_crit_cold_profile(p14_sfho, q54, T_UNIV_S, 'wall_hydro_bounce', 'frozen_comp')
    c_wH  = sigma_crit_cold_profile(p14_sfho, q54, T_UNIV_S, 'wall_hydro_bounce_w', 'frozen_comp')
    c_wkb = sigma_crit_cold_profile(p14_sfho, q54, T_UNIV_S, 'wall_hydro_wkb', 'frozen_comp')

    print(f"  Hot PNS tDelep baseline (B=54, a4=1, tau=10 s, CKVV, V_core, gluons ON, frozen_comp): {base:.2f} MeV/fm^2")
    print(f"    Timescale tau = 1 ms -> 100 s:       {s_1ms:.2f} -> {s_100s:.2f} (shift {s_100s - s_1ms:+.2f})")
    print(f"    Prefactor T^4 vs CKVV:               {s_T4:.2f} (shift {s_T4 - base:+.2f})")
    print(f"    Thermal gluons OFF vs ON:            {s_noglu:.2f} (shift {s_noglu - base:+.2f})")
    print(f"    Full-star proper volume vs V_core:   {s_fvol:.2f} (shift {s_fvol - base:+.2f})")
    print(f"    Incompressible vs compressible dP:   {s_inc:.2f} (shift {s_inc - base:+.2f})")
    print(f"    MRE curvature (B=54, a4=1, gam={gamma_D:.2f}): {s_curv:.2f} (shift {s_curv - base:+.2f})")
    print(f"    MRE curvature (B=42.33, a4=0.75, r={r75:.1f} km, gam={gam75:.2f}): bare={best_sc:.2f} -> MRE={s_curv75:.2f} MeV/fm^2")
    print(f"    Saddle-point LCN / min / GCN:        {s_lcn:.2f} / {s_min:.2f} / {s_gcn:.2f} MeV/fm^2 (|dW/dR|={dW_dR_err:.1e})")
    print(f"    Debye screening: lambda_D(e)={lamD_e:.2f} fm, lambda_D(q)={lamD_q:.2f} fm, R_*(min)={R_m:.2f} fm (R_*/lam_De={R_m/lamD_e:.2f})")
    print(f"  Cold 1.4 Msun (13.8 Gyr): bounce(rho_H)={c_rho:.2f}, bounce(w_H)={c_wH:.2f}, Bohr-WKB(E0>0)={c_wkb:.2f} MeV/fm^2")

    elapsed = time.time() - t0
    print(f"\nALL ASSERTIONS PASSED. Total runtime: {elapsed:.2f} s.")


if __name__ == '__main__':
    main()
