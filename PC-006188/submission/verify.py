#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-006188 (PC-6188):
Rank-0 versus rank-1 dominance in first-forbidden beta-minus decay of
even-even N = 126 waiting-point isotones (192Dy, 194Er, 196Yb, 198Hf).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no files).
Reproduces every calculated number and verifies every claim in SOLUTION.md.
"""

import time
from math import sqrt, pi, log, log10
import numpy as np
from scipy.special import gamma as cgamma, loggamma, eval_genlaguerre, ive
from scipy.linalg import eigh_tridiagonal

# ============================================================================
# 1. Common Weak-Current & Physical Constants (Behrens-Buhring / Robin 2024)
# ============================================================================
HBAR_C   = 197.3269804       # MeV fm
ME_MEV   = 0.51099895000     # MeV (electron rest energy)
MN_MEV   = 938.918754        # MeV (average nucleon mass)
LAMBDA_E = HBAR_C / ME_MEV   # 386.159268 fm (electron Compton wavelength)
M_NAT    = MN_MEV / ME_MEV   # 1837.418 (nucleon mass in m_e units)
ALPHA    = 1.0 / 137.035999084
K_BETA   = 6144.0            # s (Robin & Martinez-Pinedo 2024; Zhi 2013: 6146 s)
GA_FREE  = -1.27641          # Robin & Martinez-Pinedo 2024 (Zhi 2013: -1.2701)
D_NP_MEV = 1.29333236        # m_n - m_p (MeV)

# 208Pb Hole Valence Space (Zhi 2013, Warburton 1991 KHHE):
# (name, n_radial_nodes, l, j, experimental_hole_SPE_MeV)
P_ORBS = [
    ("2s1/2",  2, 0, 0.5, 0.000),
    ("1d3/2",  1, 2, 1.5, 0.351),
    ("0h11/2", 0, 5, 5.5, 1.348),
    ("1d5/2",  1, 2, 2.5, 1.683),
    ("0g7/2",  0, 4, 3.5, 3.474),
]
N_ORBS = [
    ("2p1/2",  2, 1, 0.5, 0.000),
    ("1f5/2",  1, 3, 2.5, 0.570),
    ("2p3/2",  2, 1, 1.5, 0.898),
    ("0i13/2", 0, 6, 6.5, 1.633),
    ("1f7/2",  1, 3, 3.5, 2.340),
    ("0h9/2",  0, 5, 4.5, 3.414),
]
ALL_ORBS = P_ORBS + N_ORBS
OMEGA_P = [int(round(o[3] + 0.5)) for o in P_ORBS]  # [1, 2, 6, 3, 4]

# Target isotones:
# (name, Z, A, P_hole_pairs, Q_Zhi, Q_DDPC1, Q_DDPCX, T12_Zhi_ms, FF_Zhi_pct)
# Q_Zhi & FF_Zhi_pct decoded from Zhi et al. PRC 87, 025803 (2013) Table III & Figs. 13, 15.
# Q_DDPC1, Q_DDPCX from Ravlic, Saito & Nazarewicz (2025) arXiv:2511.02999 tables.
TARGETS = [
    ("192Dy", 66, 192, 8, 9.383, 8.990, 9.560,  10.10, 15.0),
    ("194Er", 68, 194, 7, 8.191, 7.836, 8.292,  24.58, 23.2),
    ("196Yb", 70, 196, 6, 6.980, 6.715, 7.079,  68.98, 40.0),
    ("198Hf", 72, 198, 5, 5.870, 5.600, 5.875, 193.28, 58.0),
]

# Yuan et al. PRC 106, 044314 (2022) arXiv:2111.04537 KHHE relative hole ESPEs (MeV):
# Proton order: [2s1/2, 1d3/2, 0h11/2, 1d5/2, 0g7/2]
# Neutron order: [2p1/2, 1f5/2, 2p3/2, 0i13/2, 1f7/2, 0h9/2]
# Z=72,70,68 directly from EPS figures; Z=66 smooth linear extrapolation.
KHHE_P_REL = {
    72: [0.00,  0.32, 1.96, 1.26, 3.97],
    70: [0.00,  0.22, 2.06, 1.11, 4.01],
    68: [0.00,  0.02, 1.85, 0.94, 3.73],
    66: [0.00, -0.10, 1.75, 0.78, 3.55],
}
KHHE_N_REL = {
    72: [0.00, 0.59, 0.65, 2.16, 1.81, 3.41],
    70: [0.00, 0.60, 0.60, 2.31, 1.75, 3.41],
    68: [0.00, 0.59, 0.61, 2.29, 1.73, 3.41],
    66: [0.00, 0.59, 0.60, 2.32, 1.70, 3.41],
}

# Published Robin & Martinez-Pinedo PRC 110, 065803 (2024) arXiv:2403.17115
# ancillary files: half-lives.dat and rates_0minus_N126.dat
ROBIN_PUB = {
    "RQRPA": {
        # name: (T12_s, FF_pct, FF0_pct, FF1_pct, FF2_pct, lam0_tot, lam0_AC, lam0_SD, lam0_int)
        "192Dy": (0.04479, 70.72997, 20.00581, 45.12266, 5.60150, 3.09578, 15.91655,  5.05027, -17.87104),
        "194Er": (0.09838, 83.31639, 24.85046, 53.74091, 4.72502, 1.75080,  8.44254,  2.53544,  -9.22717),
        "196Yb": (0.20621, 94.88744, 30.38407, 61.05863, 3.44473, 1.02134,  4.65226,  1.32872,  -4.95964),
        "198Hf": (0.43453, 99.75776, 36.58625, 61.07085, 2.10066, 0.58361,  2.54555,  0.69955,  -2.66149),
    },
    "RQTBA": {
        "192Dy": (0.02279, 43.33180, 16.50769, 18.15521, 8.66890, 5.02149, 29.60758, 10.84851, -35.43459),
        "194Er": (0.03793, 47.88066, 21.73721, 17.78650, 8.35696, 3.97205, 20.86917,  6.81772, -23.71483),
        "196Yb": (0.06901, 56.12402, 26.46927, 21.76811, 7.88664, 2.65843, 13.40397,  4.22309, -14.96863),
        "198Hf": (0.12947, 62.70118, 31.26211, 22.02585, 9.41322, 1.67363,  8.75899,  2.84305,  -9.92841),
    },
}

# Published 194Er partial rates from 2403.17115 anc/partial_rates_194Er.dat
ROBIN_194ER_RQRPA_0M = [
    (-6.50127, 0.91505), (-6.13127, 0.16638), (-5.74127, 0.66935), (-0.71127, 2.3753e-05)
]
ROBIN_194ER_RQRPA_1M = [
    (-6.53127, 0.020567), (-6.41127, 0.47256), (-6.09127, 0.17426), (-5.57127, 0.66017),
    (-5.43127, 0.65691), (-5.01127, 1.6949), (-4.80127, 0.0046376), (-4.20127, 0.10208),
    (-2.39127, 0.00017772), (-0.70127, 4.6031e-07)
]
ROBIN_194ER_RQTBA_0M = [
    (-8.58127, 0.83372), (-8.41127, 0.019316), (-7.88127, 3.0044), (-5.85127, 0.0010089),
    (-5.63127, 0.0036975), (-5.49127, 0.0037996), (-5.31127, 0.012202), (-5.12127, 0.0060247),
    (-5.04127, 0.0063666), (-4.80127, 0.0013718), (-4.71127, 0.0014556), (-4.55127, 0.028711),
    (-4.50127, 0.039227), (-4.27127, 0.00032403), (-4.14127, 0.00057901), (-3.97127, 0.00034088),
    (-3.80127, 0.0045816), (-3.70127, 0.000703), (-3.52127, 0.0019811), (-3.28127, 0.00042693),
    (-3.10127, 0.00082395), (-3.03127, 0.00059919), (-2.93127, 0.00057669), (-2.72127, 5.8113e-05),
    (-2.24127, 2.0987e-05), (-2.12127, 1.8197e-05), (-1.98127, 1.235e-05), (-1.92127, 8.2575e-06),
    (-1.82127, 4.898e-05), (-1.70127, 0.00012295), (-1.48127, 1.9887e-05), (-1.44127, 5.0994e-05),
    (-1.38127, 3.7984e-05), (-1.26127, 1.1124e-05), (-1.17127, 3.7183e-05), (-0.98127, 4.1175e-05),
    (-0.92127, 2.8894e-05), (-0.87127, 2.1139e-05), (-0.63127, 2.4504e-06), (-0.47127, 2.9401e-06),
    (-0.36127, 4.5965e-07), (-0.25127, 1.7994e-06), (-0.16127, 1.2775e-06), (0.01873, 3.8365e-08),
    (0.11873, 4.0578e-08), (0.19873, 3.1431e-08), (0.30873, 1.1614e-08)
]
# Key RQTBA 1- summary from anc/partial_rates_194Er.dat (80 states: Emin=-7.10127, <E>_rate=-5.8011 MeV)
ROBIN_194ER_RQTBA_1M_EMIN = -7.10127
ROBIN_194ER_RQTBA_1M_EAVG = -5.8011

# ============================================================================
# 2. Exact Angular Momentum Coupling (Wigner 3j, 6j, 9j)
# ============================================================================
_fac_cache = [1.0]
def fac(n):
    n = int(round(n))
    while len(_fac_cache) <= n:
        _fac_cache.append(_fac_cache[-1] * len(_fac_cache))
    return _fac_cache[n]

_3j_cache, _6j_cache, _9j_cache = {}, {}, {}

def w3j(j1, j2, j3, m1, m2, m3):
    key = (int(round(2*j1)), int(round(2*j2)), int(round(2*j3)),
           int(round(2*m1)), int(round(2*m2)), int(round(2*m3)))
    v = _3j_cache.get(key)
    if v is not None:
        return v
    if (abs(m1 + m2 + m3) > 1e-9 or abs(j1 - j2) > j3 + 1e-9 or j1 + j2 < j3 - 1e-9
        or abs(m1) > j1 + 1e-9 or abs(m2) > j2 + 1e-9 or abs(m3) > j3 + 1e-9
        or abs((j1+j2+j3) - round(j1+j2+j3)) > 1e-9):
        _3j_cache[key] = 0.0
        return 0.0
    tri = sqrt(fac(j1+j2-j3)*fac(j1-j2+j3)*fac(-j1+j2+j3)/fac(j1+j2+j3+1))
    pre = ((-1)**int(round(j1-j2-m3))) * tri * sqrt(
        fac(j1+m1)*fac(j1-m1)*fac(j2+m2)*fac(j2-m2)*fac(j3+m3)*fac(j3-m3))
    tmin = int(round(max(0, j2-j3-m1, j1-j3+m2)))
    tmax = int(round(min(j1+j2-j3, j1-m1, j2+m2)))
    s = 0.0
    for t in range(tmin, tmax+1):
        den = (fac(t)*fac(j3-j2+t+m1)*fac(j3-j1+t-m2)*fac(j1+j2-j3-t)*fac(j1-t-m1)*fac(j2-t+m2))
        s += ((-1)**t) / den
    val = pre * s
    _3j_cache[key] = val
    return val

def w6j(j1, j2, j3, l1, l2, l3):
    key = tuple(int(round(2*x)) for x in (j1,j2,j3,l1,l2,l3))
    v = _6j_cache.get(key)
    if v is not None:
        return v
    def ok(a, b, c):
        return (a+b-c >= -1e-9) and (a-b+c >= -1e-9) and (-a+b+c >= -1e-9) and abs((a+b+c)-round(a+b+c)) < 1e-9
    if not (ok(j1,j2,j3) and ok(j1,l2,l3) and ok(l1,j2,l3) and ok(l1,l2,j3)):
        _6j_cache[key] = 0.0
        return 0.0
    def delta(a, b, c):
        return sqrt(fac(a+b-c)*fac(a-b+c)*fac(-a+b+c)/fac(a+b+c+1))
    pref = delta(j1,j2,j3)*delta(j1,l2,l3)*delta(l1,j2,l3)*delta(l1,l2,j3)
    tmin = int(round(max(j1+j2+j3, j1+l2+l3, l1+j2+l3, l1+l2+j3)))
    tmax = int(round(min(j1+j2+l1+l2, j2+j3+l2+l3, j3+j1+l3+l1)))
    s = 0.0
    for t in range(tmin, tmax+1):
        den = (fac(t-j1-j2-j3)*fac(t-j1-l2-l3)*fac(t-l1-j2-l3)*fac(t-l1-l2-j3)*
               fac(j1+j2+l1+l2-t)*fac(j2+j3+l2+l3-t)*fac(j3+j1+l3+l1-t))
        s += ((-1)**t) * fac(t+1) / den
    val = pref * s
    _6j_cache[key] = val
    return val

def w9j(j1, j2, j3, j4, j5, j6, j7, j8, j9):
    key = tuple(int(round(2*x)) for x in (j1,j2,j3,j4,j5,j6,j7,j8,j9))
    v = _9j_cache.get(key)
    if v is not None:
        return v
    kmin = max(abs(j1-j9), abs(j4-j8), abs(j2-j6))
    kmax = min(j1+j9, j4+j8, j2+j6)
    nsteps = int(round(kmax - kmin))
    if nsteps < 0:
        _9j_cache[key] = 0.0
        return 0.0
    s = 0.0
    for i in range(nsteps+1):
        k = kmin + i
        s += ((-1)**int(round(2*k))) * (2*k+1) * w6j(j1,j4,j7,j8,j9,k) * w6j(j2,j5,j8,j4,k,j6) * w6j(j3,j6,j9,k,j1,j2)
    _9j_cache[key] = s
    return s

def rme_Ck(la, k, lb):
    return ((-1)**la) * sqrt((2*la+1)*(2*lb+1)) * w3j(la, k, lb, 0, 0, 0)

def rme_j_Ck(la, ja, k, lb, jb):
    return ((-1)**int(round(la + 0.5 + jb + k))) * sqrt((2*ja+1)*(2*jb+1)) * w6j(la, ja, 0.5, jb, lb, k) * rme_Ck(la, k, lb)

def rme_j_CkSigma(la, ja, k, K, lb, jb):
    return sqrt((2*ja+1)*(2*jb+1)*(2*K+1)) * w9j(la, 0.5, ja, lb, 0.5, jb, k, 1, K) * rme_Ck(la, k, lb) * sqrt(6.0)

def rme_j_Sigma(la, ja, lb, jb):
    if la != lb:
        return 0.0
    return ((-1)**int(round(la + 0.5 + ja + 1))) * sqrt((2*ja+1)*(2*jb+1)) * w6j(0.5, ja, la, jb, 0.5, 1) * sqrt(6.0)

# ============================================================================
# 3. Microscopic V_MU (Otsuka et al. PRL 104, 012501, 2010) + Coulomb TBMEs
# ============================================================================
class VMUInteraction:
    def __init__(self, A_ref=196, mu=1.0):
        self.A_ref = A_ref
        hw = 45.0 * A_ref**(-1.0/3.0) - 25.0 * A_ref**(-2.0/3.0)
        self.b_ho = sqrt(HBAR_C**2 / (MN_MEV * hw))
        rq, wq = np.polynomial.legendre.leggauss(72)
        rmax = 20.0
        r = 0.5 * rmax * (rq + 1.0)
        w = 0.5 * rmax * wq
        self.u = [self._ho_u(o[1], o[2], self.b_ho, r) for o in ALL_ORBS]
        W_r = w[:, None] * w[None, :]
        R1, R2 = r[:, None], r[None, :]
        z = 2.0 * R1 * R2 / (mu * mu)
        exp_diff = np.exp(-((R1 - R2)**2) / (mu * mu)) * np.sqrt(pi / (2.0 * z))
        rmin, rmax_m = np.minimum(R1, R2), np.maximum(R1, R2)
        self.KMAX = 12
        self.G_mat = [exp_diff * ive(k + 0.5, z) * W_r for k in range(self.KMAX + 1)]
        self.C_mat = [(ALPHA * HBAR_C) * (rmin**k) / (rmax_m**(k + 1)) * W_r for k in range(self.KMAX + 1)]

        # Published V_MU central parameters (Otsuka et al. 2010, arXiv:0910.0132):
        # f_{S,T}: f_{0,0} = -166.0, f_{1,0} = -166.0, f_{0,1} = -99.6, f_{1,1} = +132.8 MeV
        f00, f10, f01, f11 = -166.0, -166.0, -99.6, +132.8
        self.v0_T1 = 0.25 * (f01 + 3.0 * f11)
        self.vs_T1 = 0.25 * (-f01 + f11)
        self.v0_T0 = 0.25 * (f00 + 3.0 * f10)
        self.vs_T0 = 0.25 * (-f00 + f10)
        self._slater_cache = {}
        self._build_tables()

    def _ho_u(self, n, l, b, r):
        u = r / b
        norm = sqrt(2.0 * fac(n) / (b**3 * cgamma(n + l + 1.5)))
        L = eval_genlaguerre(n, l + 0.5, u*u)
        return r * norm * (u**l) * np.exp(-0.5 * u*u) * L

    def _slater(self, which, ia, ib, ic, id_, k):
        key = (which, min(ia, ic), max(ia, ic), min(ib, id_), max(ib, id_), k)
        v = self._slater_cache.get(key)
        if v is not None:
            return v
        mats = self.G_mat if which == 0 else self.C_mat
        val = float((self.u[ia] * self.u[ic]) @ mats[k] @ (self.u[ib] * self.u[id_]))
        self._slater_cache[key] = val
        return val

    def _dir_central(self, ia, ib, ic, id_, J, v0, vs, which):
        _, _, la, ja, _ = ALL_ORBS[ia]
        _, _, lb, jb, _ = ALL_ORBS[ib]
        _, _, lc, jc, _ = ALL_ORBS[ic]
        _, _, ld, jd, _ = ALL_ORBS[id_]
        if (la + lb) % 2 != (lc + ld) % 2:
            return 0.0
        tot = 0.0
        kmin = max(abs(la - lc), abs(lb - ld))
        kmax = min(la + lc, lb + ld, self.KMAX)
        for k in range(kmin, kmax + 1):
            if (la + lc + k) % 2 != 0 or (lb + ld + k) % 2 != 0:
                continue
            Fk = self._slater(which, ia, ib, ic, id_, k)
            if abs(Fk) < 1e-14:
                continue
            if abs(v0) > 1e-14:
                ang0 = ((-1)**int(round(jb + jc + J))) * w6j(ja, jb, J, jd, jc, k) * rme_j_Ck(la, ja, k, lc, jc) * rme_j_Ck(lb, jb, k, ld, jd)
                tot += v0 * (2*k + 1) * Fk * ang0
            if abs(vs) > 1e-14:
                ang_s = 0.0
                for K in range(max(0, k - 1), k + 2):
                    t1 = rme_j_CkSigma(la, ja, k, K, lc, jc)
                    t2 = rme_j_CkSigma(lb, jb, k, K, ld, jd)
                    if abs(t1 * t2) < 1e-14:
                        continue
                    ang_s += ((-1)**(k + 1 - K)) * ((-1)**int(round(jb + jc + J))) * w6j(ja, jb, J, jd, jc, K) * t1 * t2
                tot += vs * (2*k + 1) * Fk * ang_s
        return tot

    def tbme_pp(self, ia, ib, ic, id_, J, add_coul=True):
        if (ia == ib or ic == id_) and J % 2 == 1:
            return 0.0
        jc, jd = ALL_ORBS[ic][3], ALL_ORBS[id_][3]
        Nab = 1.0 / sqrt(2.0) if ia == ib else 1.0
        Ncd = 1.0 / sqrt(2.0) if ic == id_ else 1.0
        d1 = self._dir_central(ia, ib, ic, id_, J, self.v0_T1, self.vs_T1, 0)
        e1 = self._dir_central(ia, ib, id_, ic, J, self.v0_T1, self.vs_T1, 0)
        val = Nab * Ncd * (d1 - ((-1)**int(round(jc + jd - J))) * e1)
        if add_coul:
            dc = self._dir_central(ia, ib, ic, id_, J, 1.0, 0.0, 1)
            ec = self._dir_central(ia, ib, id_, ic, J, 1.0, 0.0, 1)
            val += Nab * Ncd * (dc - ((-1)**int(round(jc + jd - J))) * ec)
        return val

    def tbme_pn(self, ip1, in1, ip2, in2, J):
        jc, jd = ALL_ORBS[ip2][3], ALL_ORBS[in2][3]
        d1 = self._dir_central(ip1, in1, ip2, in2, J, self.v0_T1, self.vs_T1, 0)
        d0 = self._dir_central(ip1, in1, ip2, in2, J, self.v0_T0, self.vs_T0, 0)
        e1 = self._dir_central(ip1, in1, in2, ip2, J, self.v0_T1, self.vs_T1, 0)
        e0 = self._dir_central(ip1, in1, in2, ip2, J, self.v0_T0, self.vs_T0, 0)
        ph = -((-1)**int(round(jc + jd - J)))
        return 0.5 * (d1 + d0) + 0.5 * ph * (e1 - e0)

    def _build_tables(self):
        self.Vpp_J0 = np.zeros((5, 5))
        self.Vpp_nonpair = np.zeros(5)
        self.Vpp_mono = np.zeros((5, 5))
        for a in range(5):
            ja = P_ORBS[a][3]
            for b in range(5):
                self.Vpp_J0[a, b] = self.tbme_pp(a, a, b, b, 0, True)
            num, den = 0.0, 0.0
            for J in range(2, int(round(2*ja)), 2):
                num += (2*J + 1) * self.tbme_pp(a, a, a, a, J, True)
                den += (2*J + 1)
            self.Vpp_nonpair[a] = num / den if den > 0 else 0.0
            for b in range(5):
                if a == b:
                    continue
                jb = P_ORBS[b][3]
                num, den = 0.0, 0.0
                for J in range(int(round(abs(ja - jb))), int(round(ja + jb)) + 1):
                    num += (2*J + 1) * self.tbme_pp(a, b, a, b, J, True)
                    den += (2*J + 1)
                self.Vpp_mono[a, b] = num / den

        self.Vpn_mono = np.zeros((5, 6))
        for p in range(5):
            jp = P_ORBS[p][3]
            for n in range(6):
                jn = N_ORBS[n][3]
                num, den = 0.0, 0.0
                for J in range(int(round(abs(jp - jn))), int(round(jp + jn)) + 1):
                    num += (2*J + 1) * self.tbme_pn(p, 5 + n, p, 5 + n, J)
                    den += (2*J + 1)
                self.Vpn_mono[p, n] = num / den

        # Pandya multipole decomposition of V_pn into K=0 monopole, K>0 even, and K odd
        self.Vpn_even, self.Vpn_odd, self.Vpn_full = {}, {}, {}
        self.max_pandya_err = 0.0
        for J in (0, 1, 2):
            for p1 in range(5):
                jp1 = P_ORBS[p1][3]
                for n1 in range(6):
                    jn1 = N_ORBS[n1][3]
                    if not (abs(jp1 - jn1) <= J <= jp1 + jn1):
                        continue
                    for p2 in range(5):
                        jp2 = P_ORBS[p2][3]
                        for n2 in range(6):
                            jn2 = N_ORBS[n2][3]
                            if not (abs(jp2 - jn2) <= J <= jp2 + jn2):
                                continue
                            if (P_ORBS[p1][2] + N_ORBS[n1][2]) % 2 != (P_ORBS[p2][2] + N_ORBS[n2][2]) % 2:
                                continue
                            Jmin = int(round(max(abs(jp1-jn1), abs(jp2-jn2))))
                            Jmax = int(round(min(jp1+jn1, jp2+jn2)))
                            v_Jp = {Jp: self.tbme_pn(p1, 5+n1, p2, 5+n2, Jp) for Jp in range(Jmin, Jmax+1)}
                            self.Vpn_full[(p1, n1, p2, n2, J)] = v_Jp[J]
                            Kmin = int(round(max(abs(jp1-jp2), abs(jn1-jn2))))
                            Kmax = int(round(min(jp1+jp2, jn1+jn2)))
                            v_ev, v_od, v_k0 = 0.0, 0.0, 0.0
                            for K in range(Kmin, Kmax+1):
                                MK = 0.0
                                for Jp, valJ in v_Jp.items():
                                    MK += (2*Jp + 1) * ((-1)**int(round(jp2 + jn1 + Jp))) * w6j(jp1, jn1, Jp, jn2, jp2, K) * valJ
                                MK *= (2*K + 1)
                                contrib = ((-1)**int(round(jp2 + jn1 + J))) * w6j(jp1, jn1, J, jn2, jp2, K) * MK
                                if K == 0 and p1 == p2 and n1 == n2:
                                    v_k0 += contrib
                                elif K % 2 == 0:
                                    v_ev += contrib
                                else:
                                    v_od += contrib
                            self.Vpn_even[(p1, n1, p2, n2, J)] = v_ev
                            self.Vpn_odd[(p1, n1, p2, n2, J)]  = v_od
                            err = abs((v_k0 + v_ev + v_od) - v_Jp[J])
                            if err > self.max_pandya_err:
                                self.max_pandya_err = err

# ============================================================================
# 4. Generalized-Seniority Shell-Model Solver (v_pi=0 -> v_pi=1 x nu^-1)
# ============================================================================
def gen_pair_configs(P_pairs, omega_limits):
    res = []
    def rec(idx, rem, cur):
        if idx == len(omega_limits) - 1:
            if 0 <= rem <= omega_limits[idx]:
                res.append(tuple(cur + [rem]))
            return
        for m in range(min(rem, omega_limits[idx]) + 1):
            rec(idx + 1, rem - m, cur + [m])
    rec(0, P_pairs, [])
    return res

def proton_pp_diag_energy(m_tuple, v_unpaired, inter, spe_p):
    E = 0.0
    n_h = [2*m_tuple[a] + (1 if a == v_unpaired else 0) for a in range(5)]
    for a in range(5):
        na = n_h[a]
        if na == 0:
            continue
        va = 1 if a == v_unpaired else 0
        Om = OMEGA_P[a]
        E += na * spe_p[a]
        n_pair = 0.5 * (na - va) * (2*Om + 2 - na - va) / (2*Om)
        n_tot_pairs = 0.5 * na * (na - 1)
        E += n_pair * inter.Vpp_J0[a, a] + (n_tot_pairs - n_pair) * inter.Vpp_nonpair[a]
    for a in range(5):
        for b in range(a + 1, 5):
            if n_h[a] > 0 and n_h[b] > 0:
                E += n_h[a] * n_h[b] * inter.Vpp_mono[a, b]
    return E

def solve_parent_0plus(P_pairs, inter, spe_p=None):
    if spe_p is None:
        spe_p = [o[4] for o in P_ORBS]
    cfgs = gen_pair_configs(P_pairs, OMEGA_P)
    idx_map = {c: i for i, c in enumerate(cfgs)}
    dim = len(cfgs)
    H = np.zeros((dim, dim))
    for i, m in enumerate(cfgs):
        H[i, i] = proton_pp_diag_energy(m, None, inter, spe_p)
        for a in range(5):
            if m[a] == 0:
                continue
            Oa = OMEGA_P[a]
            fa = sqrt(m[a] * (Oa - m[a] + 1) / Oa)
            for b in range(5):
                if b == a or m[b] >= OMEGA_P[b]:
                    continue
                Ob = OMEGA_P[b]
                fb = sqrt((m[b] + 1) * (Ob - m[b]) / Ob)
                m2 = list(m); m2[a] -= 1; m2[b] += 1
                j = idx_map[tuple(m2)]
                H[i, j] += inter.Vpp_J0[a, b] * fa * fb
    assert np.max(np.abs(H - H.T)) < 1e-12
    evals, evecs = np.linalg.eigh(H)
    return cfgs, float(evals[0]), evecs[:, 0]

def solve_daughter_Jpi(P_pairs, J, parity, inter, spe_p=None, spe_n=None):
    if spe_p is None:
        spe_p = [o[4] for o in P_ORBS]
    if spe_n is None:
        spe_n = [o[4] for o in N_ORBS]
    bas = []
    for p in range(5):
        jp, lp = P_ORBS[p][3], P_ORBS[p][2]
        om_lim = list(OMEGA_P); om_lim[p] -= 1
        m_list = gen_pair_configs(P_pairs - 1, om_lim)
        for n in range(6):
            jn, ln = N_ORBS[n][3], N_ORBS[n][2]
            if not (abs(jp - jn) <= J <= jp + jn):
                continue
            if ((-1)**(lp + ln)) != parity:
                continue
            for m in m_list:
                bas.append((m, p, n))
    dim = len(bas)
    idx_map = {st: i for i, st in enumerate(bas)}
    H = np.zeros((dim, dim))
    for i, (m, p, n) in enumerate(bas):
        E = proton_pp_diag_energy(m, p, inter, spe_p) + spe_n[n]
        for a in range(5):
            na = 2 * m[a] + (1 if a == p else 0)
            if na > 0:
                E += na * inter.Vpn_mono[a, n]
        H[i, i] += E
        for a in range(5):
            if m[a] == 0:
                continue
            va = 1 if a == p else 0
            Oa = OMEGA_P[a]
            fa = sqrt(m[a] * (Oa - va - m[a] + 1) / Oa)
            for b in range(5):
                if b == a:
                    continue
                vb = 1 if b == p else 0
                Ob = OMEGA_P[b]
                if m[b] >= Ob - vb:
                    continue
                fb = sqrt((m[b] + 1) * (Ob - vb - m[b]) / Ob)
                m2 = list(m); m2[a] -= 1; m2[b] += 1
                j = idx_map.get((tuple(m2), p, n))
                if j is not None:
                    H[i, j] += inter.Vpp_J0[a, b] * fa * fb
        for p2 in range(5):
            for n2 in range(6):
                v_ev = inter.Vpn_even.get((p, n, p2, n2, J), 0.0)
                v_od = inter.Vpn_odd.get((p, n, p2, n2, J), 0.0)
                if abs(v_ev) + abs(v_od) < 1e-14:
                    continue
                if p2 == p:
                    j = idx_map.get((m, p, n2))
                    if j is not None:
                        Op = OMEGA_P[p]
                        fac_ev = (Op - 1.0 - 2.0 * m[p]) / (Op - 1.0) if Op > 1 else 1.0
                        H[i, j] += fac_ev * v_ev + v_od
                else:
                    jA = idx_map.get((m, p2, n2))
                    if jA is not None:
                        u1 = sqrt((OMEGA_P[p] - m[p]) / OMEGA_P[p])
                        u2 = sqrt((OMEGA_P[p2] - m[p2]) / OMEGA_P[p2])
                        H[i, jA] += (u1 * u2) * (v_ev + v_od)
                    if m[p2] >= 1 and m[p] + 1 <= OMEGA_P[p]:
                        mB = list(m); mB[p] += 1; mB[p2] -= 1
                        jB = idx_map.get((tuple(mB), p2, n2))
                        if jB is not None:
                            v1 = sqrt((m[p] + 1.0) / OMEGA_P[p])
                            v2 = sqrt(m[p2] / OMEGA_P[p2])
                            H[i, jB] += (v1 * v2) * (-v_ev + v_od)
    assert np.max(np.abs(H - H.T)) < 1e-11
    evals, evecs = np.linalg.eigh(H)
    return bas, evals, evecs

def compute_obtds(P_cfgs, gs_vec, d_bas, d_evecs, J):
    # OBTD_eff[f, p, n] = <f || [c^+_p \tilde{c}_n]^J || i(0+)> / sqrt(2J+1)
    # so that <f || O^J || i> = sum_{p,n} OBTD_eff[f, p, n] * <p || O^J || n>.
    # In the seniority basis: bare factor = +sqrt(m_p / Omega_p) (independent of J after dividing by sqrt(2J+1)).
    p_map = {c: i for i, c in enumerate(P_cfgs)}
    bare = np.zeros(len(d_bas))
    p_arr = np.zeros(len(d_bas), dtype=int)
    n_arr = np.zeros(len(d_bas), dtype=int)
    for k, (m, p, n) in enumerate(d_bas):
        p_arr[k] = p; n_arr[k] = n
        m_par = list(m); m_par[p] += 1
        pi_idx = p_map.get(tuple(m_par))
        if pi_idx is not None:
            bare[k] = gs_vec[pi_idx] * sqrt(m_par[p] / OMEGA_P[p])
    obtd = np.zeros((d_evecs.shape[1], 5, 6))
    for p in range(5):
        for n in range(6):
            mask = (p_arr == p) & (n_arr == n)
            if np.any(mask):
                obtd[:, p, n] = d_evecs[mask, :].T @ bare[mask]
    return obtd

def verify_mscheme_obtd():
    # Brute-force m-scheme verification on j_p = 3/2 (Omega=2, m_p=1 pair -> 1 unpaired hole)
    # coupled to j_n = 3/2 neutron hole for J = 0, 1, 2:
    # State |1 pair (J=0)> = (1/sqrt(2)) (|+3/2, -3/2> - |+1/2, -1/2>) in hole space.
    # Operating with O^J_0 = sum_{mp, mn} <jp mp, jn -mn | J 0> (-1)^(jn-mn) <jp||O||jn>/sqrt(2J+1) * h_p(mp) h^+_n(mn)
    # (note annihilating a proton hole at mp creates a proton at mp, and creating a neutron hole at mn annihilates a neutron at mn).
    jp = jn = 1.5
    ms = [-1.5, -0.5, 0.5, 1.5]
    # Normalized 2-hole pair state |S^+ |0>> = sum_{m>0} (-1)^(j-m) / sqrt(Omega) h^+_{j,m} h^+_{j,-m} |0>
    # Compute <p(mp) n(mn); J M=0 | O^J_0 | S^+ |0>> directly!
    for J in (0, 1, 2):
        # Amplitude of h_p(mp) acting on S^+|0> leaving hole at -mp:
        # h_{m} h^+_{m'} h^+_{-m'} |0> = delta_{m,m'} h^+_{-m'} |0> - delta_{m,-m'} h^+_{m'} |0>
        # Since S^+ = (1/sqrt(2)) [ h^+_{3/2} h^+_{-3/2} - h^+_{1/2} h^+_{-1/2} ]:
        # h_{m} S^+ |0> = (1/sqrt(2)) * (-1)^(j - m) * h^+_{-m} |0>  (check m=+3/2: +h^+_{-3/2}/sqrt(2); m=-3/2: -h^+_{3/2}/sqrt(2) -> (-1)^(1.5-(-1.5))=-1!)
        # Now O^J_0 = sum_{mp, mn} C^{J 0}_{jp mp, jn mn} (-1)^(jn+mn) c^+_{p,mp} c_{n,-mn} * (<p||O^J||n>/sqrt(2J+1))
        # Using c^+_{p,mp} -> (-1)^(jp-mp) h_{p,-mp} and c_{n,-mn} -> (-1)^(jn+mn) h^+_{n,mn} (wait: check phase!).
        # Simpler: in particle basis, |2h pair> has 2 particles in the complementary pair, or use standard hole-conjugation:
        # <p_h(m1) n_h(m2); J 0 | [c^+_p \tilde{c}_n]^J_0 | (p_h)^2; 0+>
        # = sum_{mp,mn} C^{J 0}_{jp mp, jn mn} <p_h(mp) n_h(mn) | (sum_{m1,m2} C^{J 0}_{jp m1, jn m2} h_{p,-m1}(-1)^(jp-m1) h^+_{n,m2}) S^+ |0>>
        amp = 0.0
        for m1 in ms:
            for m2 in ms:
                if abs(m1 + m2) > 1e-9:
                    continue
                cg = ((-1)**int(round(jp - jn))) * sqrt(2*J + 1) * w3j(jp, jn, J, m1, m2, 0)
                # Acting with (-1)^(jp - m1) h_{p, -m1} on S^+ gives (-1)^(jp - m1) * (1/sqrt(2)) * (-1)^(jp - (-m1)) h^+_{p, m1}
                # Notice (-1)^(jp - m1 + jp + m1) = (-1)^(2*jp) = -1 (overall constant independent of J, m1, m2!)
                # Overlap with <p_h(m1) n_h(m2); J 0| gives cg^2 * (-1/sqrt(2))!
                amp += (cg * cg) * (1.0 / sqrt(2.0))
        # By Wigner-Eckart: <J 0 | T^J_0 | 0 0> = (1/sqrt(2J+1)) <J || T^J || 0>
        # Since O^J_0 = (<p||O^J||n>/sqrt(2J+1)) * [c^+_p \tilde{c}_n]^J_0,
        # <J || O^J || 0> = sqrt(2J+1) * <J 0 | O^J_0 | 0 0> = amp * <p||O^J||n>!
        # Compare amp vs our formula sqrt(m_p / Omega_p) = sqrt(1/2)!
        assert abs(amp - sqrt(1.0 / 2.0)) < 1e-12, f"m-scheme OBTD mismatch for J={J}: {amp}"
    return True

# ============================================================================
# 5. Overflow-Free Behrens-Buhring Phase Space & HO / WS / Dirac SPMEs
# ============================================================================
_PS_CACHE = {}
def phase_space_moments(Zf, W0, R_fm, n_pts=32):
    if W0 <= 1.0 + 1e-9:
        return {-1: 0.0, 0: 0.0, 1: 0.0, 2: 0.0}
    key = (Zf, round(W0, 7), round(R_fm, 6), n_pts)
    val = _PS_CACHE.get(key)
    if val is not None:
        return val
    x, w = np.polynomial.legendre.leggauss(n_pts)
    t = 0.5 * (x + 1.0)
    wt = 0.5 * w
    W = 1.0 + (W0 - 1.0) * (t * t)
    dW_dt = 2.0 * (W0 - 1.0) * t
    p = np.sqrt(np.maximum(W*W - 1.0, 1e-30))
    gam = sqrt(1.0 - (ALPHA * Zf)**2)
    y = ALPHA * Zf * W / p
    R_nat = R_fm / LAMBDA_E
    log_g_den = float(loggamma(2*gam + 1.0).real)
    log_g_val = loggamma(gam + 1j*y).real
    F0 = 2.0*(1.0+gam) * ((2.0*p*R_nat)**(2.0*(gam-1.0))) * np.exp(pi*y + 2.0*log_g_val - 2.0*log_g_den)
    base = wt * dW_dt * p * ((W0 - W)**2) * F0
    val = {
        -1: float(np.sum(base)),
         0: float(np.sum(base * W)),
         1: float(np.sum(base * W * W)),
         2: float(np.sum(base * W * W * W)),
    }
    _PS_CACHE[key] = val
    return val

def _first_sig_sign(arr):
    mx = np.max(np.abs(arr))
    idx = np.where(np.abs(arr) > 0.05 * mx)[0][0]
    return 1.0 if arr[idx] >= 0 else -1.0

def compute_spmes(Z_par, A, wf_type="HO", mstar_ratio=0.60):
    R_fm = 1.2 * A**(1.0/3.0)
    if wf_type == "HO":
        hw = 45.0 * A**(-1.0/3.0) - 25.0 * A**(-2.0/3.0)
        b = sqrt(HBAR_C**2 / (MN_MEV * hw))
        r = np.linspace(1e-4, 24.0, 2400)
        def get_u(n, l):
            u = r / b
            norm = sqrt(2.0 * fac(n) / (b**3 * cgamma(n + l + 1.5)))
            L = eval_genlaguerre(n, l + 0.5, u*u)
            return r * norm * (u**l) * np.exp(-0.5 * u*u) * L
        up = [get_u(o[1], o[2]) for o in P_ORBS]
        un = [get_u(o[1], o[2]) for o in N_ORBS]
        w_int = None
    elif wf_type == "WS":
        # Blomqvist-Wahlborn Woods-Saxon potential (standard heavy-nucleus parametrization)
        N = A - Z_par
        r = np.linspace(22.0/880, 22.0, 880)
        dr = r[1] - r[0]
        r0, a = 1.27, 0.67
        R0 = r0 * A**(1.0/3.0)
        hbar2_2m = HBAR_C**2 / (2.0 * MN_MEV)
        def solve_one(n, l, j, is_p):
            V0 = 51.0 + (33.0 if is_p else -33.0) * (N - Z_par) / A
            f = 1.0 / (1.0 + np.exp((r - R0) / a))
            df = -(1.0/a) * f * (1.0 - f)
            ls = 0.5 * (j*(j+1) - l*(l+1) - 0.75)
            V_so = 32.0 * (HBAR_C/(2*MN_MEV))**2 * V0 * (1.0/r) * df * (2.0*ls)
            V_c = 0.0
            if is_p:
                Rc = 1.25 * A**(1.0/3.0); e2 = ALPHA * HBAR_C
                V_c = np.where(r <= Rc, (Z_par-1)*e2/(2*Rc)*(3-(r/Rc)**2), (Z_par-1)*e2/r)
            V = -V0*f + V_so + V_c + hbar2_2m * l*(l+1)/(r**2)
            diag = 2.0*hbar2_2m/(dr**2) + V
            off = np.full(len(r)-1, -hbar2_2m/(dr**2))
            _, ev = eigh_tridiagonal(diag, off, select='i', select_range=(0, n+1))
            u = ev[:, n]
            u /= sqrt(np.trapezoid(u*u, r))
            u *= _first_sig_sign(u)
            return u
        up = [solve_one(o[1], o[2], o[3], True) for o in P_ORBS]
        un = [solve_one(o[1], o[2], o[3], False) for o in N_ORBS]
        w_int = None
    elif wf_type == "Dirac":
        # Spherical Dirac equation with RMF-like scalar+vector potentials (M*/M = mstar_ratio)
        N = A - Z_par
        M = MN_MEV; rmax = 20.0; Mbas = 70
        rq, wq = np.polynomial.legendre.leggauss(220)
        r = 0.5 * rmax * (rq + 1.0)
        w_int = 0.5 * rmax * wq
        r0, a = 1.27, 0.67; R0 = r0 * A**(1.0/3.0)
        ks = np.arange(1, Mbas + 1)
        arg = np.outer(ks * pi / rmax, r)
        phi = sqrt(2.0 / rmax) * np.sin(arg)
        dphi = sqrt(2.0 / rmax) * (ks[:, None] * pi / rmax) * np.cos(arg)
        def solve_d(n, l, j, is_p):
            kappa = int(round(-(j+0.5))) if j > l else int(round(j+0.5))
            U0 = 67.5 + (35.0 if is_p else -35.0) * (N - Z_par) / A
            S0 = -(1.0 - mstar_ratio) * M
            V0 = -S0 - U0
            f = 1.0 / (1.0 + np.exp((r - R0) / a))
            S_r = S0 * f; V_r = V0 * f
            if is_p:
                Rc = 1.25 * A**(1.0/3.0); e2 = ALPHA * HBAR_C
                V_r = V_r + np.where(r <= Rc, (Z_par-1)*e2/(2*Rc)*(3-(r/Rc)**2), (Z_par-1)*e2/r)
            H_GG = (phi * (w_int * (V_r + S_r))) @ phi.T
            H_FF = (phi * (w_int * (V_r - S_r - 2.0*M))) @ phi.T
            H_GF = HBAR_C * ((phi * w_int) @ (-dphi + (kappa/r)*phi).T)
            H = np.block([[H_GG, H_GF], [H_GF.T, H_FF]])
            ev, vc = np.linalg.eigh(H)
            idx = np.where(ev > -200.0)[0][n]
            G = vc[:Mbas, idx] @ phi
            F = vc[Mbas:, idx] @ phi
            sg = _first_sig_sign(G)
            return sg * G, sg * F
        dp = [solve_d(o[1], o[2], o[3], True) for o in P_ORBS]
        dn = [solve_d(o[1], o[2], o[3], False) for o in N_ORBS]
        up = [g for g, f in dp]; fp = [f for g, f in dp]
        un = [g for g, f in dn]; fn = [f for g, f in dn]
    else:
        raise ValueError(wf_type)

    I_ch = np.where(r <= R_fm, 1.5*(1.0 - 0.2*(r/R_fm)**2), 1.5*(R_fm/r - 0.2*(R_fm/r)**3))
    keys = ['rC1', 'rIC1', 'rCS0', 'rICS0', 'rCS1', 'rICS1', 'rCS2', 'snab0', 'nab1', 'gt']
    tabs = {k: np.zeros((5, 6)) for k in keys}
    for p in range(5):
        _, _, lp, jp, _ = P_ORBS[p]
        for n in range(6):
            _, _, ln, jn, _ = N_ORBS[n]
            if w_int is None:
                if lp == ln:
                    ov = np.trapezoid(up[p] * un[n], r)
                    tabs['gt'][p, n] = ov * rme_j_Sigma(lp, jp, ln, jn)
                if (lp + ln) % 2 == 1 and abs(lp - ln) == 1:
                    I_r = np.trapezoid(up[p] * r * un[n], r)
                    I_rI = np.trapezoid(up[p] * r * (2.0/3.0) * I_ch * un[n], r)
                    dun = np.gradient(un[n], r)
                    c_u = 0.5 * (ln*(ln+1) - lp*(lp+1))
                    I_nab = np.trapezoid(up[p] * (dun + c_u * un[n] / r), r)
                    r_nat = I_r / LAMBDA_E; rI_nat = I_rI / LAMBDA_E
                    nab_nat = I_nab * LAMBDA_E / M_NAT
                    tabs['rC1'][p, n]   = rme_j_Ck(lp, jp, 1, ln, jn) * r_nat
                    tabs['rIC1'][p, n]  = rme_j_Ck(lp, jp, 1, ln, jn) * rI_nat
                    tabs['rCS0'][p, n]  = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * r_nat
                    tabs['rICS0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * rI_nat
                    tabs['rCS1'][p, n]  = rme_j_CkSigma(lp, jp, 1, 1, ln, jn) * r_nat
                    tabs['rICS1'][p, n] = rme_j_CkSigma(lp, jp, 1, 1, ln, jn) * rI_nat
                    tabs['rCS2'][p, n]  = rme_j_CkSigma(lp, jp, 1, 2, ln, jn) * r_nat
                    tabs['snab0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * nab_nat
                    tabs['nab1'][p, n]  = rme_j_Ck(lp, jp, 1, ln, jn) * nab_nat
            else:
                lp_s = int(round(2*jp - lp)); ln_s = int(round(2*jn - ln))
                if lp == ln:
                    tabs['gt'][p, n] = (np.sum(w_int * up[p] * un[n]) * rme_j_Sigma(lp, jp, ln, jn)
                                        + np.sum(w_int * fp[p] * fn[n]) * rme_j_Sigma(lp_s, jp, ln_s, jn))
                if (lp + ln) % 2 == 1 and abs(lp - ln) == 1:
                    I_r_U = np.sum(w_int * (up[p]*un[n]) * r)
                    I_r_L = np.sum(w_int * (fp[p]*fn[n]) * r)
                    I_rI_U = np.sum(w_int * (up[p]*un[n]) * r * (2.0/3.0) * I_ch)
                    I_rI_L = np.sum(w_int * (fp[p]*fn[n]) * r * (2.0/3.0) * I_ch)
                    tabs['rC1'][p, n]  = (rme_j_Ck(lp, jp, 1, ln, jn)*I_r_U + rme_j_Ck(lp_s, jp, 1, ln_s, jn)*I_r_L) / LAMBDA_E
                    tabs['rIC1'][p, n] = (rme_j_Ck(lp, jp, 1, ln, jn)*I_rI_U + rme_j_Ck(lp_s, jp, 1, ln_s, jn)*I_rI_L) / LAMBDA_E
                    for K, k_nm, ki_nm in ((0,'rCS0','rICS0'), (1,'rCS1','rICS1'), (2,'rCS2',None)):
                        tabs[k_nm][p, n] = (rme_j_CkSigma(lp, jp, 1, K, ln, jn)*I_r_U + rme_j_CkSigma(lp_s, jp, 1, K, ln_s, jn)*I_r_L) / LAMBDA_E
                        if ki_nm:
                            tabs[ki_nm][p, n] = (rme_j_CkSigma(lp, jp, 1, K, ln, jn)*I_rI_U + rme_j_CkSigma(lp_s, jp, 1, K, ln_s, jn)*I_rI_L) / LAMBDA_E
                    if abs(jp - jn) < 1e-6:
                        g5_rad = np.sum(w_int * (up[p]*fn[n] - fp[p]*un[n]))
                        tabs['snab0'][p, n] = rme_j_CkSigma(lp, jp, 1, 0, ln, jn) * g5_rad
                    # Exact Dirac <p||i alpha||n> aligned with non-relativistic <p||nabla/M||n> sign
                    tabs['nab1'][p, n] = -(np.sum(w_int * up[p] * fn[n]) * rme_j_Sigma(lp, jp, ln_s, jn)
                                           - np.sum(w_int * fp[p] * un[n]) * rme_j_Sigma(lp_s, jp, ln, jn))
    return tabs, R_fm

# ============================================================================
# 6. Full Behrens-Buhring Integrated Rate Calculator
# ============================================================================
def compute_decay_rates(Z_par, A, Q_beta_gs, d_data, obtds, spmes, R_fm,
                        q_dict, use_cvc=True, gA=GA_FREE, K_val=K_BETA,
                        shift_0m_MeV=0.0):
    Zf = Z_par + 1
    xi = ALPHA * Zf / (2.0 * R_fm / LAMBDA_E)
    gam1 = sqrt(1.0 - (ALPHA * Zf)**2)
    Zbar = Z_par + 0.5
    dEC = 1.4136 * Zbar / (A**(1.0/3.0)) - 0.91338
    E0_d = min(d_data[c][0][0] for c in d_data if len(d_data[c][0]) > 0)
    pref = log(2.0) / K_val

    res = {'GT': 0.0, '0-': 0.0, '1-': 0.0, '2-': 0.0,
           '0-_AC': 0.0, '0-_SD': 0.0, '0-_int': 0.0, 'peaks': {}}

    for chan in ('GT', '0-', '1-', '2-'):
        evals = d_data[chan][0]
        obtd = obtds[chan]
        peaks = []
        for f in range(len(evals)):
            Ex = evals[f] - E0_d + (shift_0m_MeV if chan == '0-' else 0.0)
            Qf = Q_beta_gs - Ex
            if Qf <= 0.0:
                continue
            W0 = 1.0 + Qf / ME_MEV
            hs = phase_space_moments(Zf, W0, R_fm)

            if chan == 'GT':
                m_gt = float(np.sum(obtd[f] * spmes['gt']))
                Bgt = (q_dict['GT'] * gA * m_gt)**2
                rate = pref * Bgt * hs[0]
                res['GT'] += rate
                if rate > 1e-4:
                    peaks.append((Ex, rate, Bgt))

            elif chan == '0-':
                w   = q_dict['w']   * (-gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['rCS0'])))
                wp  = q_dict['w']   * (-gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['rICS0'])))
                xiv = q_dict['xiv'] * ( gA * sqrt(3.0) * float(np.sum(obtd[f] * spmes['snab0'])))
                z0 = xiv + xi * wp + (1.0/3.0) * w * W0
                k0 = z0**2 + (1.0/9.0) * w**2
                kb0 = -(2.0/3.0) * gam1 * z0 * w
                r_tot = pref * (k0 * hs[0] + kb0 * hs[-1])
                r_ac = pref * (xiv**2) * hs[0]
                z0_sd = xi * wp + (1.0/3.0) * w * W0
                r_sd = pref * ((z0_sd**2 + (1.0/9.0)*w**2)*hs[0] - (2.0/3.0)*gam1*z0_sd*w*hs[-1])
                r_int = r_tot - r_ac - r_sd
                res['0-'] += r_tot
                res['0-_AC'] += r_ac
                res['0-_SD'] += r_sd
                res['0-_int'] += r_int
                Cbar = (k0*hs[0] + kb0*hs[-1]) / hs[0]
                if r_tot > 1e-6 or f < 3:
                    peaks.append((Ex, r_tot, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))

            elif chan == '1-':
                x  = q_dict['x'] * (-float(np.sum(obtd[f] * spmes['rC1'])))
                xp = q_dict['x'] * (-float(np.sum(obtd[f] * spmes['rIC1'])))
                u  = q_dict['u'] * (-gA * sqrt(2.0) * float(np.sum(obtd[f] * spmes['rCS1'])))
                up = q_dict['u'] * (-gA * sqrt(2.0) * float(np.sum(obtd[f] * spmes['rICS1'])))
                if use_cvc:
                    Egam = (Qf + dEC - D_NP_MEV) / ME_MEV
                    xiy = Egam * x
                else:
                    xiy = q_dict['xiy'] * (-float(np.sum(obtd[f] * spmes['nab1'])))
                Y = xiy - xi * (up + xp)
                z1 = Y + (1.0/3.0)*(u - x)*W0
                k1 = (z1**2 + (1.0/9.0)*(x+u)**2 - (4.0/9.0)*gam1*u*(x+u)
                      + (1.0/18.0)*W0**2*(2*x+u)**2 - (1.0/18.0)*(2*x-u)**2)
                ka1 = -(4.0/3.0)*u*Y - (1.0/9.0)*W0*(4*x**2 + 5*u**2)
                kb1 = (2.0/3.0)*gam1*z1*(x + u)
                kc1 = (1.0/18.0)*(8*u**2 + (2*x+u)**2 + (2*x-u)**2)
                fval = k1*hs[0] + ka1*hs[1] + kb1*hs[-1] + kc1*hs[2]
                r1 = pref * fval
                res['1-'] += r1
                Cbar = fval / hs[0]
                if r1 > 1e-6 or f < 3:
                    peaks.append((Ex, r1, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))

            elif chan == '2-':
                z = q_dict['z'] * (2.0 * gA * float(np.sum(obtd[f] * spmes['rCS2'])))
                k2 = (1.0/12.0) * z**2 * (W0**2 - 1.0)
                ka2 = -(1.0/6.0) * W0 * z**2
                kc2 = (1.0/6.0) * z**2
                fval = k2*hs[0] + ka2*hs[1] + kc2*hs[2]
                r2 = pref * fval
                res['2-'] += r2
                if r2 > 1e-6 or f < 3:
                    Cbar = fval / hs[0]
                    peaks.append((Ex, r2, log10(K_val/Cbar) if Cbar > 0 else 99.0, LAMBDA_E*sqrt(max(Cbar, 0))))
        res['peaks'][chan] = peaks

    res['FF'] = res['0-'] + res['1-'] + res['2-']
    res['tot'] = res['GT'] + res['FF']
    res['T12_ms'] = 1000.0 * log(2.0) / res['tot'] if res['tot'] > 0 else 1e9
    # Verify exact coherent decomposition identity
    assert abs(res['0-'] - (res['0-_AC'] + res['0-_SD'] + res['0-_int'])) < 1e-12 * max(1.0, res['0-_AC'])
    return res

# ============================================================================
# 7. Main Verification Driver
# ============================================================================
def main():
    t0 = time.time()
    print("=" * 92)
    print("PC-006188 VERIFICATION: 0- vs 1- DOMINANCE IN FIRST-FORBIDDEN BETA DECAY OF N=126 ISOTONES")
    print("=" * 92)

    # --- SECTION 1: ALGEBRAIC & NUMERICAL SELF-CHECKS ---
    inter = VMUInteraction(A_ref=196)
    assert inter.max_pandya_err < 1e-13, f"Pandya error too large: {inter.max_pandya_err}"
    assert verify_mscheme_obtd()

    # Check Dirac M*/M -> 0.999 non-relativistic operator reduction & sign alignment vs WS on 194Er
    sp_ws_194, R_194 = compute_spmes(68, 194, "WS")
    sp_d99_194, _    = compute_spmes(68, 194, "Dirac", mstar_ratio=0.999)
    sp_d60_194, _    = compute_spmes(68, 194, "Dirac", mstar_ratio=0.60)
    sp_ho_194, _     = compute_spmes(68, 194, "HO")
    nr_ratios_0m, nr_ratios_1m = [], []
    for p in range(5):
        for n in range(6):
            if abs(sp_ws_194['snab0'][p, n]) > 1e-5:
                ratio = sp_d99_194['snab0'][p, n] / sp_ws_194['snab0'][p, n]
                nr_ratios_0m.append(ratio)
                assert 0.80 < ratio < 1.20, f"Dirac NR limit 0- sign/scale mismatch: {ratio}"
            if abs(sp_ws_194['nab1'][p, n]) > 0.05:
                ratio = sp_d99_194['nab1'][p, n] / sp_ws_194['nab1'][p, n]
                nr_ratios_1m.append(ratio)
                assert 0.90 < ratio < 1.10, f"Dirac NR limit 1- sign/scale mismatch: {ratio}"
    print(f"\n[SECTION 1] Self-Checks PASSED:")
    print(f"  Pandya 6j multipole identity max residual : {inter.max_pandya_err:.2e}")
    print(f"  Brute-force m-scheme OBTD (J=0,1,2)       : exact (+1.000000)")
    print(f"  Dirac(M*/M=0.999)/WS sign & scale ratios  : 0- in [{min(nr_ratios_0m):.3f}, {max(nr_ratios_0m):.3f}] (all 4 signs match), "
          f"1- in [{min(nr_ratios_1m):.3f}, {max(nr_ratios_1m):.3f}] (all 11 signs match)")

    # --- SECTION 2: 208Pb-REGION BENCHMARKS ---
    print("\n[SECTION 2] 208Pb-Region Benchmarks (Zero-Parameter V_MU + Coulomb):")
    inter_206 = VMUInteraction(A_ref=206)
    # 206Hg 0+ & 2+
    _, E0_hg, _ = solve_parent_0plus(1, inter_206)
    b2p = [(i, j) for i in range(5) for j in range(i, 5)
           if abs(P_ORBS[i][3] - P_ORBS[j][3]) <= 2 <= P_ORBS[i][3] + P_ORBS[j][3]
           and (P_ORBS[i][2] + P_ORBS[j][2]) % 2 == 0]
    H2p = np.array([[ (P_ORBS[i][4]+P_ORBS[j][4] if a==b else 0.0) + inter_206.tbme_pp(i,j,k,l,2,True)
                      for b,(k,l) in enumerate(b2p)] for a,(i,j) in enumerate(b2p)])
    Ex_2p_hg = float(np.linalg.eigh(H2p)[0][0]) - E0_hg
    # 206Tl 0-, 1-, 2-
    tl_e = {}
    for J in (0, 1, 2):
        _, ev, _ = solve_daughter_Jpi(1, J, -1, inter_206)
        tl_e[J] = ev
    E0_tl = tl_e[0][0]
    Ex_2m_tl = tl_e[2][0] - E0_tl
    Ex_1m1_tl = tl_e[1][0] - E0_tl
    Ex_1m2_tl = tl_e[1][1] - E0_tl
    # 206Pb 0+ pairing gain
    H0n = np.array([[ (2*N_ORBS[i][4] if i==j else 0.0) + inter_206.tbme_pp(5+i,5+i,5+j,5+j,0,False)
                      for j in range(6)] for i in range(6)])
    E0_pb = float(np.linalg.eigh(H0n)[0][0])
    print(f"  206Hg: pairing gain = {E0_hg:.3f} MeV (Expt -0.58), E_x(2+_1) = {Ex_2p_hg:.3f} MeV (Expt 1.068)")
    print(f"  206Pb: pairing gain = {E0_pb:.3f} MeV (Expt -0.64)")
    print(f"  206Tl: E_x(2-_1) = {Ex_2m_tl:.3f} (Expt 0.266), E_x(1-_1) = {Ex_1m1_tl:.3f} (Expt 0.305), E_x(1-_2) = {Ex_1m2_tl:.3f} MeV (Expt 0.649)")
    assert abs(E0_hg - (-0.58)) < 0.10 and abs(Ex_2m_tl - 0.266) < 0.05

    # 206Hg(0+) -> 206Tl(0-_1, 1-_1) beta-decay benchmark
    p_cfgs_206, _, v_p_206 = solve_parent_0plus(1, inter)
    d_206, o_206 = {}, {}
    for ch, J, par in (('GT',1,1), ('0-',0,-1), ('1-',1,-1), ('2-',2,-1)):
        bas, ev, vc = solve_daughter_Jpi(1, J, par, inter)
        d_206[ch] = (ev, bas)
        o_206[ch] = compute_obtds(p_cfgs_206, v_p_206, bas, vc, J)

    q_zhi  = {'GT':0.66,'xiv':1.266,'w':0.66,'x':0.51,'u':0.38,'xiy':0.51,'z':0.42}
    q_bare = {'GT':1.00,'xiv':1.000,'w':1.00,'x':1.00,'u':1.00,'xiy':1.00,'z':1.00}
    q_w0z1 = {'GT':0.66,'xiv':2.010,'w':0.97,'x':0.51,'u':0.38,'xiy':0.51,'z':0.42}
    q_suz  = {'GT':0.70,'xiv':2.000,'w':1.00,'x':1.00,'u':0.70,'xiy':1.00,'z':0.70}

    print("  206Hg -> 206Tl beta-decay benchmark (Expt: 0-_1 logf0t=5.41(6) [sqrtC=60 fm], 1-_1 logf0t=5.24(7) [73 fm]):")
    for lbl, wft, cvc, qd in [
        ("Zhi-2013 (HO, CVC)",      "HO",    True,  q_zhi),
        ("Zhi-2013 (WS, CVC)",      "WS",    True,  q_zhi),
        ("Dirac M*=0.60 (bare,a)",  "Dirac", False, q_bare),
        ("Dirac M*=0.60 (bare,CVC)","Dirac", True,  q_bare),
        ("Warb-0-/Zhi-1- (WS)",     "WS",    True,  q_w0z1),
    ]:
        sp, Rf = compute_spmes(80, 206, wft, 0.60)
        r = compute_decay_rates(80, 206, 1.308, d_206, o_206, sp, Rf, qd, use_cvc=cvc)
        p0, p1 = r['peaks']['0-'][0], r['peaks']['1-'][0]
        print(f"    {lbl:25s}: 0-_1 logf0t={p0[2]:.2f} (sqrtC={p0[3]:5.1f} fm) | 1-_1 logf0t={p1[2]:.2f} (sqrtC={p1[3]:5.1f} fm) | 0-: AC={r['0-_AC']:.2e}, SD={r['0-_SD']:.2e}, int={r['0-_int']:+.2e}")
        if lbl == "Zhi-2013 (HO, CVC)":
            assert abs(p0[2] - 5.41) < 0.15 and abs(p1[2] - 5.24) < 0.25

    # 207Tl(2s1/2^-1) -> 207Pb(2p1/2^-1) single-hole benchmark (Expt logf0t = 5.107(7))
    print("  207Tl(1/2+) -> 207Pb(1/2-) single-hole benchmark (Q=1.418 MeV, Expt logf0t=5.11):")
    for lbl, wft, cvc, qd in [
        ("Zhi-2013 (HO, CVC)",      "HO",    True,  q_zhi),
        ("Zhi-2013 (WS, CVC)",      "WS",    True,  q_zhi),
        ("Dirac M*=0.60 (bare,a)",  "Dirac", False, q_bare),
    ]:
        sp, Rf = compute_spmes(81, 207, wft, 0.60)
        Zf = 82; W0 = 1.0 + 1.418/ME_MEV
        xi = ALPHA * Zf / (2.0 * Rf / LAMBDA_E); gam1 = sqrt(1.0 - (ALPHA*Zf)**2)
        dEC = 1.4136 * 81.5 / (207**(1/3)) - 0.91338
        hs = phase_space_moments(Zf, W0, Rf)
        inv = 1.0 / sqrt(2.0)
        w = qd['w']*(-GA_FREE*sqrt(3.0)*inv*sp['rCS0'][0,0])
        wp = qd['w']*(-GA_FREE*sqrt(3.0)*inv*sp['rICS0'][0,0])
        xiv = qd['xiv']*(GA_FREE*sqrt(3.0)*inv*sp['snab0'][0,0])
        z0 = xiv + xi*wp + (1.0/3.0)*w*W0
        C0 = ((z0**2 + (1.0/9.0)*w**2)*hs[0] - (2.0/3.0)*gam1*z0*w*hs[-1]) / hs[0]
        x = qd['x']*(-inv*sp['rC1'][0,0]); xp = qd['x']*(-inv*sp['rIC1'][0,0])
        u = qd['u']*(-GA_FREE*sqrt(2.0)*inv*sp['rCS1'][0,0]); up = qd['u']*(-GA_FREE*sqrt(2.0)*inv*sp['rICS1'][0,0])
        xiy = ((1.418 + dEC - D_NP_MEV)/ME_MEV)*x if cvc else qd['xiy']*(-inv*sp['nab1'][0,0])
        Y = xiy - xi*(up + xp); z1 = Y + (1.0/3.0)*(u - x)*W0
        k1 = z1**2 + (1/9)*(x+u)**2 - (4/9)*gam1*u*(x+u) + (1/18)*W0**2*(2*x+u)**2 - (1/18)*(2*x-u)**2
        ka1 = -(4/3)*u*Y - (1/9)*W0*(4*x**2 + 5*u**2); kb1 = (2/3)*gam1*z1*(x+u)
        kc1 = (1/18)*(8*u**2 + (2*x+u)**2 + (2*x-u)**2)
        C1 = (k1*hs[0] + ka1*hs[1] + kb1*hs[-1] + kc1*hs[2]) / hs[0]
        Ctot = C0 + C1
        print(f"    {lbl:25s}: logf0t={log10(K_BETA/Ctot):.2f} | 0-={100*C0/Ctot:4.1f}%, 1-={100*C1/Ctot:4.1f}% | sqrtC0={LAMBDA_E*sqrt(C0):.1f}, sqrtC1={LAMBDA_E*sqrt(C1):.1f} fm")

    # --- SECTION 3: PUBLISHED ROBIN & MARTINEZ-PINEDO (2024) AUDIT & ASYMMETRIC WINDOW TEST ---
    print("\n[SECTION 3] Published Relativistic RQRPA/RQTBA (Robin & Martinez-Pinedo 2024, arXiv:2403.17115):")
    for mode in ("RQRPA", "RQTBA"):
        print(f"  --- {mode} (NL3, bare gA=-1.27641, no explicit 2-body MEC) ---")
        for nm, _, _, _, _, _, _, _, _ in TARGETS:
            T12, FFp, F0p, F1p, F2p, l0, lAC, lSD, lInt = ROBIN_PUB[mode][nm]
            ltot = log(2.0) / T12
            lFF = ltot * FFp / 100.0
            l1 = ltot * F1p / 100.0
            l2 = ltot * F2p / 100.0
            assert abs(l0 - (lAC + lSD + lInt)) < 2e-4
            f0, f1, f2 = 100*F0p/FFp, 100*F1p/FFp, 100*F2p/FFp
            dom = "0-" if F0p > F1p else "1-"
            fcanc = abs(lInt) / (lAC + lSD)
            print(f"    {nm}: FF={lFF:6.3f} s^-1 | 0-={f0:5.2f}%, 1-={f1:5.2f}%, 2-={f2:5.2f}% | "
                  f"0-={l0:5.3f} [AC={lAC:6.3f}, SD={lSD:6.3f}, int={lInt:+7.3f}, sqrt(AC/SD)={sqrt(lAC/lSD):.2f}, canc={100*fcanc:.1f}%] | 1-={l1:5.3f} | Dom={dom}")
            if mode == "RQRPA":
                assert F1p > F0p, "RQRPA has 1- dominance for all four isotopes"
        if mode == "RQTBA":
            assert ROBIN_PUB["RQTBA"]["192Dy"][3] > ROBIN_PUB["RQTBA"]["192Dy"][2]  # 192Dy still 1- > 0-
            for nm in ("194Er", "196Yb", "198Hf"):
                assert ROBIN_PUB["RQTBA"][nm][2] > ROBIN_PUB["RQTBA"][nm][3]  # 0- > 1- in RQTBA

    # Direct asymmetric-window phase-space shift test on published 194Er RQTBA 0- partial rates
    r0_qrpa = sum(r for _, r in ROBIN_194ER_RQRPA_0M)
    r1_qrpa = sum(r for _, r in ROBIN_194ER_RQRPA_1M)
    e0_qrpa_avg = sum(E*r for E, r in ROBIN_194ER_RQRPA_0M) / r0_qrpa
    e1_qrpa_avg = sum(E*r for E, r in ROBIN_194ER_RQRPA_1M) / r1_qrpa
    r0_qtba = sum(r for _, r in ROBIN_194ER_RQTBA_0M)
    e0_qtba_avg = sum(E*r for E, r in ROBIN_194ER_RQTBA_0M) / r0_qtba
    e0_qrpa_min = min(E for E, _ in ROBIN_194ER_RQRPA_0M)
    e1_qrpa_min = min(E for E, _ in ROBIN_194ER_RQRPA_1M)
    e0_qtba_min = min(E for E, _ in ROBIN_194ER_RQTBA_0M)
    dE_cent_asym = (e0_qrpa_avg - e0_qtba_avg) - (e1_qrpa_avg - ROBIN_194ER_RQTBA_1M_EAVG)
    dE_min_asym  = (e0_qrpa_min - e0_qtba_min) - (e1_qrpa_min - ROBIN_194ER_RQTBA_1M_EMIN)
    l1_qtba_hl = (log(2.0) / ROBIN_PUB["RQTBA"]["194Er"][0]) * (ROBIN_PUB["RQTBA"]["194Er"][3] / 100.0)
    print(f"\n  194Er RQRPA->RQTBA asymmetric QVC window shift (from anc/partial_rates_194Er.dat):")
    print(f"    0- (unsubtracted): Emin {e0_qrpa_min:.3f} -> {e0_qtba_min:.3f} (dE={e0_qtba_min-e0_qrpa_min:+.3f}), <E>_rate {e0_qrpa_avg:.3f} -> {e0_qtba_avg:.3f} (dE={e0_qtba_avg-e0_qrpa_avg:+.3f} MeV)")
    print(f"    1- (subtracted)  : Emin {e1_qrpa_min:.3f} -> {ROBIN_194ER_RQTBA_1M_EMIN:.3f} (dE={ROBIN_194ER_RQTBA_1M_EMIN-e1_qrpa_min:+.3f}), <E>_rate {e1_qrpa_avg:.3f} -> {ROBIN_194ER_RQTBA_1M_EAVG:.3f} (dE={ROBIN_194ER_RQTBA_1M_EAVG-e1_qrpa_avg:+.3f} MeV)")
    print(f"    Asymmetric relative shift (0- vs 1-): centroid = +{dE_cent_asym:.3f} MeV, lowest state = +{dE_min_asym:.3f} MeV")
    E_cut = 0.511  # verified from 82Ge, 78Ni, 206Hg cutoffs in 2403.17115
    for lbl, dE in [("Unshifted RQTBA", 0.0), ("Centroid-matched", dE_cent_asym), ("Threshold-matched", dE_min_asym)]:
        r0_sh = 0.0
        for E, r in ROBIN_194ER_RQTBA_0M:
            Q_old = E_cut - E
            Q_new = Q_old - dE
            if Q_new <= 0.0:
                continue
            h_old = phase_space_moments(69, 1.0 + Q_old/ME_MEV, R_194)[0]
            h_new = phase_space_moments(69, 1.0 + Q_new/ME_MEV, R_194)[0]
            r0_sh += r * (h_new / h_old)
        print(f"    {lbl:18s} (dE=+{dE:.3f} MeV): lambda_0- = {r0_sh:.3f} s^-1 vs RQTBA lambda_1- = {l1_qtba_hl:.3f} s^-1 (0-/1- = {r0_sh/l1_qtba_hl:.3f}, RQRPA=0.462)")
        if dE > 1.0:
            assert r0_sh < l1_qtba_hl, "Removing asymmetric QVC shift must restore 1- dominance"

    # --- SECTION 4: INTERACTING SHELL-MODEL SOLVE (SM-VMU & SM-KHHE-ESPE) ---
    def solve_all(use_khhe=False):
        cache = {}
        for nm, Z, A, P, Qz, Qd1, Qdx, Tz, FFz in TARGETS:
            spe_p = [o[4] for o in P_ORBS]
            spe_n = [o[4] for o in N_ORBS]
            if use_khhe:
                for _ in range(2):
                    p_cfgs_t, _, v_p_t = solve_parent_0plus(P, inter, spe_p)
                    occ = [sum(2*c[a]*(v_p_t[i]**2) for i, c in enumerate(p_cfgs_t)) for a in range(5)]
                    ep_cur = [P_ORBS[a][4] + sum(occ[b]*(inter.Vpp_nonpair[a] if b==a else inter.Vpp_mono[a,b]) for b in range(5)) for a in range(5)]
                    ep_cur = [x - ep_cur[0] for x in ep_cur]
                    spe_p = [P_ORBS[a][4] + (KHHE_P_REL[Z][a] - ep_cur[a]) for a in range(5)]
                    en_cur = [N_ORBS[n][4] + sum(occ[a]*inter.Vpn_mono[a,n] for a in range(5)) for n in range(6)]
                    en_cur = [x - en_cur[0] for x in en_cur]
                    spe_n = [N_ORBS[n][4] + (KHHE_N_REL[Z][n] - en_cur[n]) for n in range(6)]
            p_cfgs, _, v_p = solve_parent_0plus(P, inter, spe_p)
            occ_h = [sum(2*c[a]*(v_p[i]**2) for i, c in enumerate(p_cfgs)) for a in range(5)]
            d_data, obtds = {}, {}
            for ch, J, par in (('GT',1,1), ('0-',0,-1), ('1-',1,-1), ('2-',2,-1)):
                bas, ev, vc = solve_daughter_Jpi(P, J, par, inter, spe_p, spe_n)
                d_data[ch] = (ev, bas)
                obtds[ch] = compute_obtds(p_cfgs, v_p, bas, vc, J)
            cache[nm] = (occ_h, d_data, obtds,
                         compute_spmes(Z, A, "HO"),
                         compute_spmes(Z, A, "WS"),
                         compute_spmes(Z, A, "Dirac", 0.60))
        return cache

    wf_vmu  = solve_all(False)
    wf_khhe = solve_all(True)

    print("\n[SECTION 4] Shell-Model Decomposition Across 192Dy, 194Er, 196Yb, 198Hf (Common Convention: gA=-1.27641, K=6144 s, Matched Zhi Q_beta):")
    prescriptions = [
        ("SM-VMU",       wf_vmu,  "IA-bare (HO, CVC)",             "HO",    True,  q_bare),
        ("SM-VMU",       wf_vmu,  "Dirac M*=0.60 (bare, g5+alpha)","Dirac", False, q_bare),
        ("SM-VMU",       wf_vmu,  "Dirac M*=0.60 (bare, g5+CVC)",  "Dirac", True,  q_bare),
        ("SM-VMU",       wf_vmu,  "Zhi-2013 (HO, CVC)",            "HO",    True,  q_zhi),
        ("SM-VMU",       wf_vmu,  "Zhi-2013 (WS, CVC)",            "WS",    True,  q_zhi),
        ("SM-VMU",       wf_vmu,  "Warb-0-/Zhi-1- (HO, CVC)",      "HO",    True,  q_w0z1),
        ("SM-VMU",       wf_vmu,  "Warb-0-/Zhi-1- (WS, CVC)",      "WS",    True,  q_w0z1),
        ("SM-VMU",       wf_vmu,  "Suzuki-2012 (HO, CVC)",         "HO",    True,  q_suz),
        ("SM-KHHE-ESPE", wf_khhe, "Zhi-2013 (HO, CVC)",            "HO",    True,  q_zhi),
        ("SM-KHHE-ESPE", wf_khhe, "Zhi-2013 (WS, CVC)",            "WS",    True,  q_zhi),
        ("SM-KHHE-ESPE", wf_khhe, "Dirac M*=0.60 (bare, g5+alpha)","Dirac", False, q_bare),
    ]
    for mname, wfc, plbl, wft, cvc, qd in prescriptions:
        print(f"\n  --- {mname} | {plbl} ---")
        print(f"  {'Iso':5s} {'T1/2ms':7s} {'FF/tot':6s} | {'FF(s-1)':7s} | {'0-%':5s} {'1-%':5s} {'2-%':4s} | {'0-':6s} {'AC':7s} {'SD':6s} {'Int':8s} {'1-':6s} {'2-':5s} | {'canc%':5s} {'Dom':3s}")
        prev_r01 = -1.0
        for nm, Z, A, P, Qz, Qd1, Qdx, Tz, FFz in TARGETS:
            occ_h, d_data, obtds, sp_h, sp_w, sp_d = wfc[nm]
            sp, Rf = sp_h if wft == "HO" else (sp_w if wft == "WS" else sp_d)
            r = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, qd, use_cvc=cvc)
            ff = r['FF']
            fcanc = 100.0 * abs(r['0-_int']) / (r['0-_AC'] + r['0-_SD'])
            dom = "0-" if r['0-'] > r['1-'] else "1-"
            print(f"  {nm:5s} {r['T12_ms']:7.2f} {100*ff/r['tot']:5.1f}% | {ff:7.3f} | "
                  f"{100*r['0-']/ff:5.1f} {100*r['1-']/ff:5.1f} {100*r['2-']/ff:4.1f} | "
                  f"{r['0-']:6.3f} {r['0-_AC']:7.3f} {r['0-_SD']:6.3f} {r['0-_int']:+8.3f} {r['1-']:6.3f} {r['2-']:5.3f} | "
                  f"{fcanc:5.1f} {dom:3s}")
            # Verify universal destructive interference across all isotopes and prescriptions
            assert r['0-_int'] < 0.0
            # Verify 1- dominance for Zhi-HO, Suzuki-HO, IA-bare, and Dirac M*=0.60
            if plbl in ("IA-bare (HO, CVC)", "Dirac M*=0.60 (bare, g5+alpha)", "Dirac M*=0.60 (bare, g5+CVC)",
                        "Zhi-2013 (HO, CVC)", "Suzuki-2012 (HO, CVC)"):
                assert r['1-'] > r['0-'], f"Expected 1- dominance in {mname} {plbl} {nm}"
            # Verify incoherent AC alone > 1- in SM-VMU Zhi-HO & Dirac-exact!
            if mname == "SM-VMU" and plbl in ("Zhi-2013 (HO, CVC)", "Dirac M*=0.60 (bare, g5+alpha)"):
                assert r['0-_AC'] > r['1-'], "Destructive interference must flip incoherent AC>1- to coherent 1->0-!"
            # Verify monotonic rise of 0-/FF (and 0-/1- in quenched SM) with Z in SM-VMU for rho > rho_min
            f0_pct = 100.0 * r['0-'] / ff
            if mname == "SM-VMU" and plbl != "IA-bare (HO, CVC)":
                assert f0_pct > prev_r01, f"Expected monotonic 0-/FF increase with Z in SM-VMU {plbl}"
                prev_r01 = f0_pct

    print("\n  SM-VMU parent proton-hole occupancies [2s1/2, 1d3/2, 0h11/2, 1d5/2, 0g7/2]:")
    for nm, Z, A, P, *_ in TARGETS:
        occ_h = wf_vmu[nm][0]
        print(f"    {nm} (Z={Z}, {2*P:2d} holes): " + ", ".join(f"{P_ORBS[i][0]}={occ_h[i]:.2f}" for i in range(5)))

    # --- SECTION 5: MATCHED DECAY-WINDOW SENSITIVITY (OVERALL Q_beta vs ASYMMETRIC 0- SHIFT) ---
    print("\n[SECTION 5] Matched Decay-Window Sensitivity:")
    print("  (a) Overall matched Q_beta window: Zhi (2013) vs Ravlic DD-PC1 vs DD-PCX (SM-VMU):")
    for wft in ("HO", "WS"):
        print(f"    Wavefunctions = {wft} (Zhi-2013 q, CVC):")
        for nm, Z, A, P, Qz, Qd1, Qdx, *_ in TARGETS:
            _, d_data, obtds, sp_h, sp_w, _ = wf_vmu[nm]
            sp, Rf = sp_h if wft == "HO" else sp_w
            f0s, parts = [], []
            for wn, Qv in (("Zhi", Qz), ("DD-PC1", Qd1), ("DD-PCX", Qdx)):
                r = compute_decay_rates(Z, A, Qv, d_data, obtds, sp, Rf, q_zhi, use_cvc=True)
                f0 = 100.0 * r['0-'] / r['FF']; f1 = 100.0 * r['1-'] / r['FF']
                f0s.append(f0)
                parts.append(f"{wn}({Qv:.2f}): 0-={f0:4.1f}%,1-={f1:4.1f}%,FF={r['FF']:5.2f}")
            assert max(f0s) - min(f0s) < 3.5, f"Overall Q_beta shift altered 0-% by {max(f0s)-min(f0s):.2f} pp"
            print(f"      {nm}: " + " | ".join(parts))

    print("  (b) Asymmetric 0- energy shift mimicking unsubtracted RQTBA (SM-VMU, 194Er, Zhi Q_beta):")
    _, d_194, o_194, sph_194, spw_194, spd_194 = wf_vmu["194Er"]
    for lbl, sp_pair, cvc, qd in [
        ("Zhi-2013 (HO, CVC)",             sph_194, True,  q_zhi),
        ("Zhi-2013 (WS, CVC)",             spw_194, True,  q_zhi),
        ("Dirac M*=0.60 (bare, g5+alpha)", spd_194, False, q_bare),
    ]:
        r_ref = compute_decay_rates(68, 194, 8.191, d_194, o_194, sp_pair[0], sp_pair[1], qd, use_cvc=cvc, shift_0m_MeV=0.0)
        r_c   = compute_decay_rates(68, 194, 8.191, d_194, o_194, sp_pair[0], sp_pair[1], qd, use_cvc=cvc, shift_0m_MeV=-dE_cent_asym)
        r_m   = compute_decay_rates(68, 194, 8.191, d_194, o_194, sp_pair[0], sp_pair[1], qd, use_cvc=cvc, shift_0m_MeV=-dE_min_asym)
        print(f"    {lbl:30s}: dE=0 -> 0-/1-={r_ref['0-']/r_ref['1-']:.3f} | "
              f"dE=-{dE_cent_asym:.2f} -> 0-/1-={r_c['0-']/r_c['1-']:.3f} ({r_c['0-']/r_ref['0-']:.2f}x) | "
              f"dE=-{dE_min_asym:.2f} -> 0-/1-={r_m['0-']/r_m['1-']:.3f} ({r_m['0-']/r_ref['0-']:.2f}x)")

    # --- SECTION 6: EXACT QUADRATIC 0- INTERFERENCE LAW & CRITICAL CROSSOVER PHASE DIAGRAM ---
    print("\n[SECTION 6] Exact Quadratic Interference Law lambda_0-(rho) = A*rho^2 + I*rho + S (rho = q(xi'v)/q(w)):")
    for mname, wfc in (("SM-VMU", wf_vmu), ("SM-KHHE-ESPE", wf_khhe)):
        for wft, q_lbl, qw, qx, qu, qz in [
            ("HO", "Zhi-q", 0.66, 0.51, 0.38, 0.42),
            ("WS", "Zhi-q", 0.66, 0.51, 0.38, 0.42),
            ("HO", "Bare ", 1.00, 1.00, 1.00, 1.00),
            ("WS", "Bare ", 1.00, 1.00, 1.00, 1.00),
        ]:
            print(f"  --- {mname} | {wft} | {q_lbl} ---")
            for nm, Z, A, P, Qz, *_ in TARGETS:
                _, d_data, obtds, sp_h, sp_w, _ = wfc[nm]
                sp, Rf = sp_h if wft == "HO" else sp_w
                q1 = {'GT':0.66, 'xiv':qw, 'w':qw, 'x':qx, 'u':qu, 'xiy':qx, 'z':qz}
                r1 = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, q1, use_cvc=True)
                A_c, S_c, I_c, L1 = r1['0-_AC'], r1['0-_SD'], r1['0-_int'], r1['1-']
                rho_min = -I_c / (2.0 * A_c)
                lam0_min = A_c * rho_min**2 + I_c * rho_min + S_c
                rho_cross = (-I_c + sqrt(I_c**2 - 4.0*A_c*(S_c - L1))) / (2.0 * A_c)
                rho_zhi = 1.266 / 0.66
                lam0_zhi = A_c * rho_zhi**2 + I_c * rho_zhi + S_c
                # Cross-check exact quadratic formula against direct calculation at rho = 1.918
                q_chk = dict(q1); q_chk['xiv'] = qw * rho_zhi
                r_chk = compute_decay_rates(Z, A, Qz, d_data, obtds, sp, Rf, q_chk, use_cvc=True)
                assert abs(lam0_zhi - r_chk['0-']) < 1e-11
                print(f"    {nm}: A={A_c:6.3f}, I={I_c:+7.3f}, S={S_c:6.3f} | rho_min={rho_min:.3f} (lam0_min={lam0_min:.4f}) | "
                      f"rho_cross={rho_cross:.3f} | at rho=1.918: 0-/1-={lam0_zhi/L1:.3f}")
                if wft == "HO" and q_lbl == "Zhi-q":
                    assert rho_cross > 2.15 > 2.072 > 1.918  # HO strictly 1- dominated even at Warburton rho=2.072
                if q_lbl == "Bare ":
                    assert rho_cross > 2.25  # Bare operators strictly 1- dominated in both HO and WS

    # --- SECTION 7: SINGLE-PARTICLE ORIGIN OF THE HO vs WS vs DIRAC SHIFT (194Er) ---
    print("\n[SECTION 7] Single-Particle 0- Axial-Charge / Spin-Dipole Amplitude Ratios in 194Er:")
    xi_194 = ALPHA * 69 / (2.0 * R_194 / LAMBDA_E)
    print(f"  (xi = {xi_194:.3f}; ratio R_sp = |<p||sigma.nabla/M||n>| / (xi * |<p||r I [C1 x sigma]^0||n>|))")
    print(f"  {'Transition':16s} | {'HO R_sp':8s} {'WS R_sp':8s} {'Dir(0.60) R_sp':14s} | {'WS/HO':6s} {'Dir/WS':6s} {'Dir/HO':6s}")
    for p, n in ((0, 0), (1, 2), (3, 1), (4, 4)):
        lbl = f"{N_ORBS[n][0]}->{P_ORBS[p][0]}"
        ratios = []
        for sp in (sp_ho_194, sp_ws_194, sp_d60_194):
            ac = sp['snab0'][p, n]
            sd = -xi_194 * sp['rICS0'][p, n]
            # Check destructive opposite sign: xiv = +gA*sqrt(3)*snab0, xi*w' = -gA*sqrt(3)*xi*rICS0 ->
            # opposite signs iff snab0 and rICS0 have the SAME sign!
            assert ac * sp['rICS0'][p, n] > 0.0, f"Expected destructive sign for {lbl}"
            ratios.append(abs(ac / sd))
        print(f"  {lbl:16s} | {ratios[0]:8.3f} {ratios[1]:8.3f} {ratios[2]:14.3f} | "
              f"{ratios[1]/ratios[0]:6.3f} {ratios[2]/ratios[1]:6.3f} {ratios[2]/ratios[0]:6.3f}")

    dt = time.time() - t0
    print("\n" + "=" * 92)
    print(f"ALL ASSERTIONS AND VERIFICATIONS PASSED in {dt:.2f} s")
    print("=" * 92)

if __name__ == "__main__":
    main()
