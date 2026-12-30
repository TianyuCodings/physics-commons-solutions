#!/usr/bin/env python3
"""
Standalone, offline verification suite for Physics Commons PC-000332:
"Quantitative radiative mechanism of single-bubble sonoluminescence"

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network, no external packages).
Runtime target: < 2 minutes (strictly < 5 minutes; parallelized across up to 8 CPU workers).

Verifies and reproduces every analytical identity, opacity benchmark (Wishart 1979, Bell & Berrington 1987,
John 1988, Dalgarno & Lane 1966, Hlavenka et al. 2009, Burch et al. 1958), numerical convergence check (<1% spatial and temporal,
verified down to rtol=1e-9), water SBSL channel-dominance & EOS-sensitivity matrix (with H-, O-,
and OH- radiative attachment included in the baseline, plus self-consistent O2- sensitivity and
quantitative Yu An PRE 74, 026304, 2006 comparisons across 0/5/20/34 C, excluded-volume chemistry
EOS, finite-rate kinetics, and 5 matched NIST-calibrated water experiments), and 85 wt% H2SO4
Ar/Ar+ & Xe analysis (1D spherical Lagrangian compressible Navier-Stokes with Saha ionization
enthalpy EOS, official NIST ASD Ar I/II lines, exploratory two-zone LTE grid with piecewise
ray-tracing, and non-LTE electron excitation numerical estimate).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import math
import time
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.interpolate import RectBivariateSpline

T_GLOBAL_START = time.time()

# ==============================================================================
# 1. Fundamental Physical Constants (CODATA 2018 / SI) & Species Properties
# ==============================================================================
H_P = 6.62607015e-34      # Planck constant [J s]
C_0 = 2.99792458e8        # Speed of light [m/s]
K_B = 1.380649e-23        # Boltzmann constant [J/K]
E_Q = 1.602176634e-19     # Elementary charge [C]
M_E = 9.1093837015e-31    # Electron mass [kg]
EPS0 = 8.8541878128e-12   # Vacuum permittivity [F/m]
N_A = 6.02214076e23       # Avogadro constant [mol^-1]
R_U = K_B * N_A           # Universal gas constant [J/(mol K)]
EV = E_Q                  # 1 eV [J]
P_ATM = 101325.0          # 1 atm [Pa]
BAR = 1.0e5               # 1 bar [Pa]

NOBLE_PROPS = {
    'He': dict(M=4.0026e-3,  b=23.7e-6, I1=24.5874, I2=54.4178, E1=19.8196,
               g0=1.0, g1=2.0, g2=1.0, k300=0.155,  k_exp=0.71, Dv0=8.6e-5,  xi_fb=1.0),
    'Ar': dict(M=39.948e-3,  b=32.2e-6, I1=15.7596, I2=27.6297, E1=11.5484,
               g0=1.0, g1=6.0, g2=9.0, k300=0.0177, k_exp=0.72, Dv0=2.55e-5, xi_fb=1.55),
    'Xe': dict(M=131.293e-3, b=51.0e-6, I1=12.1298, I2=20.9750, E1=8.3153,
               g0=1.0, g1=6.0, g2=9.0, k300=0.00565,k_exp=0.78, Dv0=1.75e-5, xi_fb=2.0),
}

# Species order: [0:X, 1:H2O, 2:OH, 3:H, 4:O, 5:H2, 6:O2]
M_WATER_SP = np.array([0.0, 18.01528e-3, 17.00734e-3, 1.00794e-3, 15.9994e-3, 2.01588e-3, 31.9988e-3])
B_WATER_SP = np.array([0.0, 30.5e-6, 15.25e-6, 4.98e-6, 2.77e-6, 26.6e-6, 31.8e-6])
H0_FORM = np.array([0.0, -238.92e3, 38.99e3, 216.03e3, 246.79e3, 0.0, 0.0])  # JANAF 0 K [J/mol]
CV_TR_R = np.array([1.5, 3.0, 2.5, 1.5, 1.5, 2.5, 2.5])
THETA_VIB = {
    'H2O': (2294.0, 5262.0, 5404.0),
    'OH':  (5370.0,),
    'H2':  (6332.0,),
    'O2':  (2274.0,),
}

# ==============================================================================
# 2. Thermodynamic Partition Functions, Equilibrium Chemistry & Saha Ionization
# ==============================================================================
def _vib_energy_Jmol(T, thetas):
    T_a = np.maximum(np.asarray(T, dtype=float), 50.0)
    e = np.zeros_like(T_a)
    for th in thetas:
        x = np.minimum(th / T_a, 500.0)
        e += np.where(x < 50.0, R_U * th / np.expm1(np.minimum(x, 50.0)), 0.0)
    return e

def _vib_cv_R(T, thetas):
    T_a = np.maximum(np.asarray(T, dtype=float), 50.0)
    c = np.zeros_like(T_a)
    for th in thetas:
        x = np.minimum(th / T_a, 500.0)
        xc = np.minimum(x, 50.0)
        ex = np.exp(xc)
        c += np.where(x < 50.0, (xc**2) * ex / ((ex - 1.0)**2), 0.0)
    return c

def _vib_gibbs_over_RT(T, thetas):
    T_f = max(float(T), 50.0)
    g = 0.0
    for th in thetas:
        x = min(th / T_f, 500.0)
        if x < 50.0:
            g += math.log(-math.expm1(-x))
    return g

def species_mu0_over_RT(T):
    """Standard chemical potential mu_k^0(n=1 m^-3) / (R T) from NIST/JANAF molecular constants."""
    T = max(float(T), 100.0)
    mu = np.zeros(7)
    for idx in range(1, 7):
        m_k = M_WATER_SP[idx] / N_A
        lam3 = (H_P**2 / (2.0 * math.pi * m_k * K_B * T))**1.5
        mu[idx] = math.log(lam3) + H0_FORM[idx] / (R_U * T)
    q_rot_h2o = (math.sqrt(math.pi) / 2.0) * math.sqrt(T**3 / (40.11 * 20.88 * 13.35))
    mu[1] += -math.log(q_rot_h2o) + _vib_gibbs_over_RT(T, THETA_VIB['H2O'])
    g_oh = 2.0 + 2.0 * math.exp(-200.0 / T)
    mu[2] += -math.log((T / 27.21) * g_oh) + _vib_gibbs_over_RT(T, THETA_VIB['OH'])
    mu[3] += -math.log(2.0)
    g_o = 5.0 + 3.0*math.exp(-227.7/T) + math.exp(-326.6/T) + 5.0*math.exp(-22830.0/T) + math.exp(-48620.0/T)
    mu[4] += -math.log(g_o)
    mu[5] += -math.log(T / (2.0 * 87.55)) + _vib_gibbs_over_RT(T, THETA_VIB['H2'])
    g_o2 = 3.0 + 2.0*math.exp(-11390.0/T) + math.exp(-18985.0/T)
    mu[6] += -math.log((T / (2.0 * 2.080)) * g_o2) + _vib_gibbs_over_RT(T, THETA_VIB['O2'])
    return mu

def mixture_internal_energy_J(T, N_vec):
    e = float(np.dot(N_vec, CV_TR_R * R_U * T + H0_FORM))
    e += N_vec[1] * float(_vib_energy_Jmol(T, THETA_VIB['H2O']))
    e += N_vec[2] * float(_vib_energy_Jmol(T, THETA_VIB['OH']))
    e += N_vec[5] * float(_vib_energy_Jmol(T, THETA_VIB['H2']))
    e += N_vec[6] * float(_vib_energy_Jmol(T, THETA_VIB['O2']))
    return e

def _Z_O_neutral(T):
    return 5.0 + 3.0*math.exp(-227.7/T) + math.exp(-326.6/T) + 5.0*math.exp(-22830.0/T) + math.exp(-48620.0/T)

def _Z_O_minus(T):
    # Fine-structure splitting 177.08257 cm^-1 = 254.78 K (Kristiansson et al. 2022, cited in Forstner et al. arXiv:2608.24359)
    return 4.0 + 2.0 * math.exp(-254.78 / T)

def _Z_O_plus(T):
    return 4.0 + 10.0*math.exp(-3.324*EV/(K_B*T)) + 6.0*math.exp(-5.017*EV/(K_B*T))

def _Z_Ar_plus(T):
    return 4.0 + 2.0 * math.exp(-2059.8 / T)

def _Z_Xe_plus(T):
    return 4.0 + 2.0 * math.exp(-15160.0 / T)

def _Z_OH_neutral(T):
    return 2.0 + 2.0 * math.exp(-200.0 / T)

def _Z_O2_neutral_el(T):
    return 3.0 + 2.0 * math.exp(-11390.0 / T) + math.exp(-18985.0 / T)

def _Z_O2_minus_over_O2(T):
    # O2- ground state X 2Pi_g (splitting ~160 cm^-1 -> 230 K); B_e(O2)=1.446, B_e(O2-)=1.17 cm^-1;
    # theta_vib(O2)=2274 K, theta_vib(O2-)=1568 K (Ervin et al. J. Phys. Chem. A 107, 8521, 2003).
    Z_el_m = 2.0 + 2.0 * math.exp(-230.0 / T)
    rv_ratio = (1.446 / 1.17) * (-math.expm1(-2274.0 / T)) / (-math.expm1(-1568.0 / T))
    return (Z_el_m * rv_ratio) / _Z_O2_neutral_el(T)

def solve_water_chem_eq_TP(T, P, Xv0, noble_gas='Ar', toegel_vdw='species_b'):
    """
    Thermodynamically consistent (T, P) equilibrium for H2O/OH/H/O/H2/O2 + noble gas X.
    - 'species_b': species-specific covolumes b_k (Li Yuan PRE 72, 046309, 2005)
    - 'mean_b':    uniform covolume b_avg (Toegel, Hilgenfeldt & Lohse PRL 88, 034301, 2002)
    - 'none':      ideal-fugacity mass action (Storey & Szeri 2000 limit)
    """
    b_X = NOBLE_PROPS[noble_gas]['b']
    b1, b2, b3, b4, b5, b6 = 30.5e-6, 15.25e-6, 4.98e-6, 2.77e-6, 26.6e-6, 31.8e-6
    b_avg = (1.0 - Xv0) * b_X + Xv0 * b1
    if T < 1000.0 or Xv0 <= 1e-12:
        f_sp = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        b_e = b_avg if toegel_vdw == 'mean_b' else b1
        N_d = np.zeros(7); N_d[1] = 1.0
        return f_sp, 1.0, b_e, mixture_internal_energy_J(T, N_d)

    rX = (1.0 - Xv0) / Xv0
    mu0 = species_mu0_over_RT(T)
    m1, m2, m3, m4, m5, m6 = float(mu0[1]), float(mu0[2]), float(mu0[3]), float(mu0[4]), float(mu0[5]), float(mu0[6])
    RT = R_U * T
    if toegel_vdw == 'mean_b':
        e_v = P * b_avg / RT
        e1 = e2 = e3 = e4 = e5 = e6 = e_v
    elif toegel_vdw == 'species_b':
        e1, e2, e3, e4, e5, e6 = P*b1/RT, P*b2/RT, P*b3/RT, P*b4/RT, P*b5/RT, P*b6/RT
    else:
        e1 = e2 = e3 = e4 = e5 = e6 = 0.0

    mH = m3 + e3; mO = m4 + e4
    g1 = (m1 + e1) - 2.0*mH - mO
    g2 = (m2 + e2) - mH - mO
    g5 = (m5 + e5) - 2.0*mH
    g6 = (m6 + e6) - 2.0*mO
    S = rX + 1.5
    kT = K_B * T
    lnPS0 = math.log(P / (kT * S))
    x_init = (g1 - 2.0 * lnPS0) / 3.0
    xH = x_init if x_init < -1.0 else -1.0
    xO = x_init if x_init < -1.5 else -1.5
    _exp = math.exp; _log = math.log
    for _ in range(30):
        lnPS = _log(P / (kT * S))
        c1 = 2.0*lnPS - g1; c2 = lnPS - g2; c5 = lnPS - g5; c6 = lnPS - g6
        for _it in range(35):
            r1 = 2.0*xH + xO + c1; r2 = xH + xO + c2; r3 = xH; r4 = xO; r5 = 2.0*xH + c5; r6 = 2.0*xO + c6
            m_raw = max(r1, r2, r3, r4, r5, r6)
            if m_raw < -200.0:
                sh = -0.5 * m_raw; xH += sh; xO += sh
                r1 = 2.0*xH + xO + c1; r2 = xH + xO + c2; r3 = xH; r4 = xO; r5 = 2.0*xH + c5; r6 = 2.0*xO + c6
            f1 = _exp(-600.0 if r1 < -600.0 else (100.0 if r1 > 100.0 else r1))
            f2 = _exp(-600.0 if r2 < -600.0 else (100.0 if r2 > 100.0 else r2))
            f3 = _exp(-600.0 if r3 < -600.0 else (100.0 if r3 > 100.0 else r3))
            f4 = _exp(-600.0 if r4 < -600.0 else (100.0 if r4 > 100.0 else r4))
            f5 = _exp(-600.0 if r5 < -600.0 else (100.0 if r5 > 100.0 else r5))
            f6 = _exp(-600.0 if r6 < -600.0 else (100.0 if r6 > 100.0 else r6))
            fH = 2.0*f1 + f2 + f3 + 2.0*f5
            fO = f1 + f2 + f4 + 2.0*f6
            fHm = fH if fH > 1e-300 else 1e-300
            fOm = fO if fO > 1e-300 else 1e-300
            rH = _log(fHm / 2.0)
            rO = _log(fOm)
            if abs(rH) < 1e-12 and abs(rO) < 1e-12:
                break
            c12 = 2.0*f1 + f2
            J11 = (4.0*f1 + f2 + f3 + 4.0*f5) / fHm + 1e-10
            J12 = c12 / fHm
            J21 = c12 / fOm
            J22 = (f1 + f2 + f4 + 4.0*f6) / fOm + 1e-10
            det = J11 * J22 - J12 * J21
            dxH = -(J22 * rH - J12 * rO) / det
            dxO = -(-J21 * rH + J11 * rO) / det
            step = abs(dxH) if abs(dxH) > abs(dxO) else abs(dxO)
            if step > 5.0:
                dxH *= 5.0 / step; dxO *= 5.0 / step
            xH += dxH; xO += dxO
        r1 = 2.0*xH + xO + c1; r2 = xH + xO + c2; r3 = xH; r4 = xO; r5 = 2.0*xH + c5; r6 = 2.0*xO + c6
        f1 = _exp(-600.0 if r1 < -600.0 else (100.0 if r1 > 100.0 else r1))
        f2 = _exp(-600.0 if r2 < -600.0 else (100.0 if r2 > 100.0 else r2))
        f3 = _exp(-600.0 if r3 < -600.0 else (100.0 if r3 > 100.0 else r3))
        f4 = _exp(-600.0 if r4 < -600.0 else (100.0 if r4 > 100.0 else r4))
        f5 = _exp(-600.0 if r5 < -600.0 else (100.0 if r5 > 100.0 else r5))
        f6 = _exp(-600.0 if r6 < -600.0 else (100.0 if r6 > 100.0 else r6))
        s_fk = f1 + f2 + f3 + f4 + f5 + f6
        if not math.isfinite(s_fk) or s_fk < 0.5:
            f1, f2, f3, f4, f5, f6 = 1.0, 0.0, 0.0, 0.0, 0.0, 0.0; s_fk = 1.0
            break
        S_new = rX + s_fk
        if abs(S_new - S) / S < 1e-12:
            S = S_new; break
        S = 0.5 * S + 0.5 * S_new

    fk = np.array([f1, f2, f3, f4, f5, f6])
    m = s_fk
    b_e = m * b_avg if toegel_vdw == 'mean_b' else (f1*b1 + f2*b2 + f3*b3 + f4*b4 + f5*b5 + f6*b6)
    N_d = np.zeros(7); N_d[1:] = fk
    u_v = mixture_internal_energy_J(T, N_d)
    return fk, m, b_e, u_v

def solve_water_chem_eq_conc(T, n_X, n_H2O_init):
    """Ideal-concentration chemical equilibrium (matches finite-rate K_c(T) identically)."""
    n_out = np.zeros(7); n_out[0] = n_X
    if n_H2O_init <= 1e5 or T < 1000.0:
        n_out[1] = n_H2O_init
        return n_out
    mu0 = species_mu0_over_RT(T)
    aH = np.array([0, 2, 1, 1, 0, 2, 0], dtype=float)
    aO = np.array([0, 1, 1, 0, 1, 0, 2], dtype=float)
    c_k = -(mu0 - aH * mu0[3] - aO * mu0[4])[1:]
    xH = math.log(max(0.2 * n_H2O_init, 1.0))
    xO = math.log(max(0.1 * n_H2O_init, 1.0))
    for _ in range(40):
        nk = np.exp(np.clip(aH[1:]*xH + aO[1:]*xO + c_k, -600.0, 100.0))
        fH = float(np.dot(aH[1:], nk)); fO = float(np.dot(aO[1:], nk))
        rH = math.log(max(fH, 1e-300) / (2.0 * n_H2O_init))
        rO = math.log(max(fO, 1e-300) / n_H2O_init)
        if abs(rH) < 1e-12 and abs(rO) < 1e-12:
            break
        J11 = float(np.dot(aH[1:]**2, nk)) / max(fH, 1e-300) + 1e-10
        J12 = float(np.dot(aH[1:]*aO[1:], nk)) / max(fH, 1e-300)
        J21 = float(np.dot(aO[1:]*aH[1:], nk)) / max(fO, 1e-300)
        J22 = float(np.dot(aO[1:]**2, nk)) / max(fO, 1e-300) + 1e-10
        det = J11 * J22 - J12 * J21
        dxH = -(J22 * rH - J12 * rO) / det; dxO = -(-J21 * rH + J11 * rO) / det
        st = max(abs(dxH), abs(dxO))
        if st > 5.0: dxH *= 5.0 / st; dxO *= 5.0 / st
        xH += dxH; xO += dxO
    n_out[1:] = np.exp(np.clip(aH[1:]*xH + aO[1:]*xO + c_k, -600.0, 100.0))
    return n_out

def compute_ipl_eV(T, n_e, n_i_tot, Z_bar=1.0, ipl_model='SP'):
    if ipl_model == 'none' or n_e <= 1e10:
        return 0.0
    lam_D = math.sqrt(EPS0 * K_B * T / (E_Q**2 * max(n_e + Z_bar * n_i_tot, 1.0)))
    dI_DH = E_Q**2 / (4.0 * math.pi * EPS0 * lam_D)
    if ipl_model == 'DH':
        return min(dI_DH / EV, 6.0)
    elif ipl_model == 'SP':
        x = dI_DH / (K_B * T)
        dI_SP = (K_B * T / (2.0 * (Z_bar + 1.0))) * ((3.0 * (Z_bar + 1.0) * x + 1.0)**(2.0/3.0) - 1.0)
        return min(dI_SP / EV, 6.0)
    elif ipl_model == 'EK':
        n_ch = max(n_e + n_i_tot, 1.0)
        r0 = (3.0 / (4.0 * math.pi * n_ch))**(1.0/3.0)
        n_cr = (3.0 / (4.0 * math.pi)) * (4.0 * math.pi * EPS0 * K_B * T / (2.0 * E_Q**2))**3
        dI = dI_DH if n_ch <= n_cr else (E_Q**2 / (4.0 * math.pi * EPS0 * r0))
        return min(dI / EV, 6.0)
    raise ValueError(f"Unknown ipl_model: {ipl_model}")

def solve_saha_mixture(T, n_vec, noble_gas='Ar', ipl_model='SP',
                       include_neg_ions=True, include_OH_minus=True, include_O2_minus=False):
    """Multi-species Saha ionization + self-consistent negative-ion charge neutrality (H-, O-, OH-, opt. O2-)."""
    if T < 2000.0:
        return dict(n_e=0.0, n_Xp=0.0, n_X2p=0.0, n_Hp=0.0, n_Op=0.0,
                    n_OHp=0.0, n_H2Op=0.0, n_O2p=0.0, n_Hm=0.0, n_Om=0.0, n_OHm=0.0, n_O2m=0.0,
                    n_X0=n_vec[0], n_H2O0=n_vec[1], n_OH0=n_vec[2], n_H0=n_vec[3],
                    n_O0=n_vec[4], n_H20=n_vec[5], n_O20=n_vec[6], dI_eV=0.0)

    p = NOBLE_PROPS[noble_gas]
    lam_th = math.sqrt(H_P**2 / (2.0 * math.pi * M_E * K_B * T))
    C_saha = 2.0 / (lam_th**3)

    r_X = _Z_Ar_plus(T) if noble_gas == 'Ar' else (_Z_Xe_plus(T) if noble_gas == 'Xe' else p['g1']/p['g0'])
    r_X2 = p['g2'] / r_X
    r_H = 0.5
    r_O = _Z_O_plus(T) / _Z_O_neutral(T)
    r_H2O = 2.0
    r_OH = 3.0 / _Z_OH_neutral(T)
    r_O2 = 4.0 / _Z_O2_neutral_el(T)

    # Exact Saha negative-ion attachment constants: n_{A-} = n_e * n_A * K_{A-}
    # K_{A-} = (Z_{A-} / (2 Z_A)) * lam_th^3 * exp(E_A / (k_B T))
    K_Hm  = 0.25 * (lam_th**3) * math.exp(0.754195 * EV / (K_B * T)) if include_neg_ions else 0.0
    K_Om  = (_Z_O_minus(T) / (2.0 * _Z_O_neutral(T))) * (lam_th**3) * math.exp(1.461113 * EV / (K_B * T)) if include_neg_ions else 0.0
    K_OHm = (1.0 / (2.0 * _Z_OH_neutral(T))) * (lam_th**3) * math.exp(1.8277 * EV / (K_B * T)) if (include_neg_ions and include_OH_minus) else 0.0
    K_O2m = (0.5 * _Z_O2_minus_over_O2(T)) * (lam_th**3) * math.exp(0.448 * EV / (K_B * T)) if (include_neg_ions and include_O2_minus) else 0.0

    nX, nH2O, nOH, nH, nO, nH2, nO2 = n_vec
    dI_eV = 0.0
    n_e = 0.0
    kT_eV = K_B * T / EV

    for _ in range(10):
        S_X   = C_saha * r_X   * math.exp(-max(p['I1'] - dI_eV, 1.0) / kT_eV)
        S_X2  = C_saha * r_X2  * math.exp(-max(p['I2'] - 2.0*dI_eV, 2.0) / kT_eV)
        S_H   = C_saha * r_H   * math.exp(-max(13.5984 - dI_eV, 1.0) / kT_eV)
        S_O   = C_saha * r_O   * math.exp(-max(13.6181 - dI_eV, 1.0) / kT_eV)
        S_H2O = C_saha * r_H2O * math.exp(-max(12.621  - dI_eV, 1.0) / kT_eV)
        S_OH  = C_saha * r_OH  * math.exp(-max(13.017  - dI_eV, 1.0) / kT_eV)
        S_O2  = C_saha * r_O2  * math.exp(-max(12.070  - dI_eV, 1.0) / kT_eV)

        def charge_res(log_ne):
            ne = math.exp(log_ne)
            dX = 1.0 + S_X/ne + (S_X*S_X2)/(ne*ne)
            qp = nX * (S_X/ne + 2.0*S_X*S_X2/(ne*ne)) / dX
            dH = 1.0 + S_H/ne + K_Hm*ne
            qp += nH * (S_H/ne) / dH; qn = nH * (K_Hm*ne) / dH
            dO = 1.0 + S_O/ne + K_Om*ne
            qp += nO * (S_O/ne) / dO; qn += nO * (K_Om*ne) / dO
            dOH = 1.0 + S_OH/ne + K_OHm*ne
            qp += nOH * (S_OH/ne) / dOH; qn += nOH * (K_OHm*ne) / dOH
            qp += nH2O * (S_H2O/ne) / (1.0 + S_H2O/ne)
            dO2 = 1.0 + S_O2/ne + K_O2m*ne
            qp += nO2  * (S_O2/ne) / dO2; qn += nO2 * (K_O2m*ne) / dO2
            return ne + qn - qp

        lo, hi = -20.0, math.log(max(2.0 * float(np.sum(n_vec)), 1e10))
        if charge_res(lo) >= 0.0:
            n_e = 0.0; dI_eV = 0.0; break
        n_e = math.exp(brentq(charge_res, lo, hi, xtol=1e-8))
        dX = 1.0 + S_X/n_e + (S_X*S_X2)/(n_e*n_e)
        n_Xp = nX * (S_X/n_e) / dX
        n_X2p = nX * (S_X*S_X2/(n_e*n_e)) / dX
        n_Hp = nH * (S_H/n_e) / (1.0 + S_H/n_e + K_Hm*n_e)
        n_Op = nO * (S_O/n_e) / (1.0 + S_O/n_e + K_Om*n_e)
        n_OHp = nOH * (S_OH/n_e) / (1.0 + S_OH/n_e + K_OHm*n_e)
        n_H2Op = nH2O * (S_H2O/n_e) / (1.0 + S_H2O/n_e)
        n_O2p = nO2 * (S_O2/n_e) / (1.0 + S_O2/n_e + K_O2m*n_e)
        n_i_tot = n_Xp + n_X2p + n_Hp + n_Op + n_OHp + n_H2Op + n_O2p
        Z_bar = (n_Xp + 4.0*n_X2p + n_Hp + n_Op + n_OHp + n_H2Op + n_O2p) / max(n_i_tot, 1.0)
        dI_new = compute_ipl_eV(T, n_e, n_i_tot, Z_bar=Z_bar, ipl_model=ipl_model)
        if abs(dI_new - dI_eV) < 1e-4:
            dI_eV = dI_new; break
        dI_eV = 0.25 * dI_eV + 0.75 * dI_new

    if n_e <= 0.0:
        return dict(n_e=0.0, n_Xp=0.0, n_X2p=0.0, n_Hp=0.0, n_Op=0.0,
                    n_OHp=0.0, n_H2Op=0.0, n_O2p=0.0, n_Hm=0.0, n_Om=0.0, n_OHm=0.0, n_O2m=0.0,
                    n_X0=nX, n_H2O0=nH2O, n_OH0=nOH, n_H0=nH, n_O0=nO, n_H20=nH2, n_O20=nO2, dI_eV=0.0)

    dX = 1.0 + S_X/n_e + (S_X*S_X2)/(n_e*n_e)
    n_X0 = nX / dX; n_Xp = n_X0 * (S_X/n_e); n_X2p = n_Xp * (S_X2/n_e)
    dH = 1.0 + S_H/n_e + K_Hm*n_e
    n_H0 = nH / dH; n_Hp = n_H0 * (S_H/n_e); n_Hm = n_H0 * (K_Hm*n_e)
    dO = 1.0 + S_O/n_e + K_Om*n_e
    n_O0 = nO / dO; n_Op = n_O0 * (S_O/n_e); n_Om = n_O0 * (K_Om*n_e)
    dOH = 1.0 + S_OH/n_e + K_OHm*n_e
    n_OH0 = nOH / dOH; n_OHp = n_OH0 * (S_OH/n_e); n_OHm = n_OH0 * (K_OHm*n_e)
    n_H2O0 = nH2O / (1.0 + S_H2O/n_e); n_H2Op = n_H2O0 * (S_H2O/n_e)
    dO2 = 1.0 + S_O2/n_e + K_O2m*n_e
    n_O20 = nO2 / dO2; n_O2p = n_O20 * (S_O2/n_e); n_O2m = n_O20 * (K_O2m*n_e)
    return dict(n_e=n_e, n_Xp=n_Xp, n_X2p=n_X2p, n_Hp=n_Hp, n_Op=n_Op,
                n_OHp=n_OHp, n_H2Op=n_H2Op, n_O2p=n_O2p, n_Hm=n_Hm, n_Om=n_Om, n_OHm=n_OHm, n_O2m=n_O2m,
                n_X0=n_X0, n_H2O0=n_H2O0, n_OH0=n_OH0, n_H0=n_H0, n_O0=n_O0,
                n_H20=nH2, n_O20=n_O20, dI_eV=dI_eV)

# ==============================================================================
# 3. Six-Channel Continuum Opacities (Wishart 1979, John 1988, Kasyanov-Starostin)
# ==============================================================================
_LAG_U, _LAG_W = np.polynomial.laguerre.laggauss(8)
_KRAMERS_FF_PREF = (4.0 * E_Q**6 / (3.0 * M_E * H_P * C_0 * (4.0 * np.pi * EPS0)**3)) * np.sqrt(2.0 * np.pi / (3.0 * M_E * K_B))

def planck_B_lambda(lam_m, T):
    x = np.clip(H_P * C_0 / (lam_m * K_B * T), 1e-12, 700.0)
    return (2.0 * H_P * C_0**2 / lam_m**5) / np.expm1(x)

def sigma_pd_Hminus(lam_m):
    """Wishart (MNRAS 187, 59P, 1979) / John (A&A 193, 189, 1988) H- photodetachment [m^2]."""
    lam_um = np.asarray(lam_m, dtype=float) * 1e6
    lam0 = 1.6419
    C = (152.519, 49.534, -118.858, 92.536, -34.194, 4.982)
    dx = np.maximum(1.0 / lam_um - 1.0 / lam0, 0.0)
    f = np.zeros_like(lam_um)
    for n, cn in enumerate(C, start=1):
        f += cn * dx**((n - 1) * 0.5)
    sig_cm2 = np.where(lam_um < lam0, 1e-18 * (lam_um**3) * (dx**1.5) * f, 0.0)
    return np.maximum(sig_cm2, 0.0) * 1e-4

def sigma_pd_Ominus(lam_m):
    """O- photodetachment [m^2]: 3P (1.4611 eV), 1D (3.4285 eV), 1S (5.6509 eV) thresholds."""
    E_eV = (H_P * C_0 / np.asarray(lam_m, dtype=float)) / EV
    dE1 = np.maximum(E_eV - 1.461113, 0.0)
    sig1 = 6.72 * np.sqrt(dE1 / (dE1 + 0.120)) * (1.0 - 0.03 * np.maximum(E_eV - 3.0, 0.0))
    dE2 = np.maximum(E_eV - 3.4285, 0.0)
    sig2 = 4.50 * np.sqrt(dE2 / (dE2 + 0.180))
    dE3 = np.maximum(E_eV - 5.6509, 0.0)
    sig3 = 1.50 * np.sqrt(dE3 / (dE3 + 0.200))
    return np.where(E_eV > 1.461113, np.maximum(sig1, 0.0) + sig2 + sig3, 0.0) * 1e-22

def sigma_pd_OHminus(lam_m):
    """OH- photodetachment [m^2]: threshold 1.8277 eV (Smith et al. 1997), plateau ~8.1-8.5 Mb (Branscomb 1966; Hlavenka et al. 2009)."""
    E_eV = (H_P * C_0 / np.asarray(lam_m, dtype=float)) / EV
    dE = np.maximum(E_eV - 1.8277, 0.0)
    return np.where(E_eV > 1.8277, 8.6 * (dE / (dE + 0.005))**0.25 / (1.0 + 0.04 * dE), 0.0) * 1e-22

def sigma_pd_O2minus(lam_m):
    """O2- photodetachment [m^2]: EA=0.448 eV (Ervin et al. 2003), rising to 2.4 Mb at 3.0 eV (Burch, Smith & Branscomb 1958; Lee & Smith 1979)."""
    E_eV = (H_P * C_0 / np.asarray(lam_m, dtype=float)) / EV
    dE = np.maximum(E_eV - 0.448, 0.0)
    return np.where(E_eV > 0.448, np.minimum(2.4 * (dE / 2.552)**1.2, 5.0), 0.0) * 1e-22

def kappa_Hminus_ff_john1988(lam_m, T, n_e, n_H0):
    """John (A&A 193, 189, 1988) Eq. (6) H- free-free (1e-29 cm^4/dyne; fits Bell & Berrington 1987 Table 1 to <0.5%)."""
    if n_e <= 0.0 or n_H0 <= 0.0:
        return np.zeros_like(lam_m, dtype=float)
    lam_um = np.asarray(lam_m, dtype=float) * 1e6
    theta = np.clip(5040.0 / T, 0.15, 3.6)
    A_a = (0.0, 2483.3460, -3449.8890, 2200.0400, -696.2710, 88.2830)
    B_a = (0.0, 285.8270, -1158.3820, 2427.7190, -1841.4000, 444.5170)
    C_a = (0.0, -2054.2910, 8746.5230, -13651.1050, 8624.9700, -1863.8640)
    D_a = (0.0, 2827.7760, -11485.6320, 16755.5240, -10051.5300, 2095.2880)
    E_a = (0.0, -1341.5370, 5303.6090, -7510.4940, 4400.0670, -901.7880)
    F_a = (0.0, 208.9520, -812.9390, 1132.7380, -655.0200, 132.9850)
    A_b = (518.1021, 473.2636, -482.2089, 115.5291, 0.0, 0.0)
    B_b = (-734.8666, 1443.4137, -737.1616, 169.6374, 0.0, 0.0)
    C_b = (1021.1775, -1977.3395, 1096.8827, -245.6490, 0.0, 0.0)
    D_b = (-479.0721, 922.3575, -521.1341, 114.2430, 0.0, 0.0)
    E_b = (93.1373, -178.9275, 101.7963, -21.9972, 0.0, 0.0)
    F_b = (-6.4285, 12.3600, -7.0571, 1.5097, 0.0, 0.0)
    val_a = np.zeros_like(lam_um); val_b = np.zeros_like(lam_um)
    for idx in range(6):
        pf = theta**((idx + 2) * 0.5)
        val_a += pf * (lam_um**2 * A_a[idx] + B_a[idx] + C_a[idx]/lam_um + D_a[idx]/lam_um**2 + E_a[idx]/lam_um**3 + F_a[idx]/lam_um**4)
        val_b += pf * (lam_um**2 * A_b[idx] + B_b[idx] + C_b[idx]/lam_um + D_b[idx]/lam_um**2 + E_b[idx]/lam_um**3 + F_b[idx]/lam_um**4)
    k_cgs = 1e-29 * np.where(lam_um > 0.3645, val_a, val_b)
    return np.maximum(k_cgs, 0.0) * 1e-3 * (n_e * K_B * T) * n_H0

_MT_TABLES = {
    'Ar':  (np.array([0.01,0.1,0.25,0.5,1.0,2.0,3.0,5.0,8.0,12.0,20.0,50.0]),
            np.array([4.5,1.2,0.15,0.55,1.5,3.4,5.5,9.5,14.0,16.0,12.5,7.0])),
    'Xe':  (np.array([0.01,0.1,0.4,0.6,1.0,1.5,2.0,3.0,5.0,7.5,12.0,20.0,50.0]),
            np.array([25.0,8.0,1.0,0.4,1.5,3.5,6.5,14.0,27.0,33.0,22.0,13.0,7.0])),
    'O':   (np.array([0.05,0.5,1.0,2.0,4.0,7.0,12.0,30.0]),
            np.array([1.5,3.0,4.5,5.8,6.8,7.2,6.8,4.5])),
    'H2O': (np.array([0.05,0.1,0.2,0.5,1.0,2.0,3.0,5.0,8.0,15.0,30.0]),
            np.array([250.,140.,80.,41.,21.,12.,9.5,8.5,8.0,6.5,4.5])),
    'H2':  (np.array([0.05,0.5,1.0,2.0,3.0,5.0,10.0,30.0]),
            np.array([9.0,11.5,13.0,16.5,16.0,13.5,9.0,3.5])),
    'O2':  (np.array([0.05,0.5,1.0,2.0,5.0,10.0,30.0]),
            np.array([1.5,3.5,4.5,6.0,7.0,8.0,5.0])),
}

def sigma_mt_species(species, E_eV):
    E = np.maximum(E_eV, 1e-3)
    if species == 'He':
        return 1e-20 * 6.3 / (1.0 + 0.055 * E**1.15)
    if species == 'OH':
        e_t, s_t = _MT_TABLES['H2O']
        return 0.80e-20 * np.interp(E, e_t, s_t)
    if species in _MT_TABLES:
        e_t, s_t = _MT_TABLES[species]
        return 1e-20 * np.interp(E, e_t, s_t)
    return np.zeros_like(E)

def kappa_ff0_kasyanov_starostin(lam_m, T, n_e, n_s, species):
    if n_e <= 0.0 or n_s <= 0.0:
        return np.zeros_like(lam_m, dtype=float)
    lam = np.asarray(lam_m, dtype=float)
    hnu = H_P * C_0 / lam
    kT = K_B * T
    eps_f = _LAG_U[None, :] * kT
    eps_i = hnu[:, None] + eps_f
    sig_f = sigma_mt_species(species, eps_f / EV)
    sig_i = sigma_mt_species(species, eps_i / EV)
    I_u = np.sum(_LAG_W[None, :] * np.sqrt(eps_i * eps_f) * (eps_i * sig_f + eps_f * sig_i), axis=1)
    pref = (n_e * n_s / (4.0 * np.pi)) * (8.0 * E_Q**2 / (3.0 * 4.0 * np.pi * EPS0 * C_0**3)) * (1.0 / np.sqrt(np.pi)) * (2.0 / M_E)**1.5 * (kT**(-0.5))
    return pref * I_u * (-np.expm1(-hnu / kT)) / (2.0 * H_P * C_0 / (lam**3))

def kappa_H_fb_exact(lam_m, T, n_e, n_Hp, dI_eV=0.0):
    if n_e <= 0.0 or n_Hp <= 0.0:
        return np.zeros_like(lam_m, dtype=float)
    lam = np.asarray(lam_m, dtype=float)
    nu = C_0 / lam
    hnu_eV = (H_P * nu) / EV
    kT_eV = K_B * T / EV
    Ry = 13.598434
    k_ff1 = (_KRAMERS_FF_PREF / np.sqrt(T)) * n_e * n_Hp * (nu**(-3)) * (-np.expm1(-hnu_eV / kT_eV))
    fac = np.zeros_like(lam)
    n_disc = min(max(2, int(np.floor(np.sqrt(Ry / max(dI_eV, 0.05))))), 5)
    for n in range(2, n_disc + 1):
        chi = Ry / (n * n)
        g_bf = 0.88 if n == 2 else (0.93 if n == 3 else 0.97)
        fac += np.where(hnu_eV >= max(chi - dI_eV, 0.0),
                        (2.0 * Ry / (kT_eV * n**3)) * g_bf * np.exp(np.clip(chi / kT_eV, 0.0, 50.0)), 0.0)
    chi_top = Ry / ((n_disc + 0.5)**2)
    if chi_top > dI_eV:
        fac += np.expm1(np.clip(np.minimum(hnu_eV, chi_top) / kT_eV, 0.0, 50.0))
    return k_ff1 * fac

def compute_continuum_kappas(lam_m, T, saha, noble_gas='Ar',
                             scale_Hminus=1.0, scale_Ominus=1.0, scale_OHminus=1.0,
                             include_OHminus=True, include_O2minus=False,
                             g_ff_heavy=1.2, use_biberman=True,
                             sig_pre=None):
    lam = np.asarray(lam_m, dtype=float)
    z = np.zeros_like(lam)
    n_e = saha['n_e']
    if n_e <= 1e6 or T < 2000.0:
        return dict(ff_ion=z.copy(), ff_neut=z.copy(), fb_ion=z.copy(),
                    fb_Hm=z.copy(), fb_Om=z.copy(), fb_OHm=z.copy(), fb_O2m=z.copy())
    nu = C_0 / lam
    hnu_eV = (H_P * nu) / EV
    kT_eV = K_B * T / EV
    stim = -np.expm1(-hnu_eV / kT_eV)
    k_base = (_KRAMERS_FF_PREF / math.sqrt(T)) * n_e * (nu**(-3)) * stim
    p = NOBLE_PROPS[noble_gas]
    dI = saha['dI_eV']

    g_ff_X = 1.15 if noble_gas == 'He' else g_ff_heavy
    n_i_light = saha['n_Hp'] + saha['n_Op'] + saha['n_OHp'] + saha['n_H2Op'] + saha['n_O2p']
    k_ff_ion = k_base * (g_ff_X * (saha['n_Xp'] + 4.0 * saha['n_X2p']) + 1.15 * n_i_light)

    k_fb_ion = kappa_H_fb_exact(lam, T, n_e, saha['n_Hp'], dI_eV=dI)
    xi_X = p['xi_fb'] if use_biberman else 1.0
    E_cut_X = max(p['I1'] - dI - p['E1'], 0.0)
    k_fb_ion += k_base * saha['n_Xp'] * xi_X * np.expm1(np.clip(np.minimum(hnu_eV, E_cut_X) / kT_eV, 0.0, 50.0))
    if saha['n_X2p'] > 0.0:
        E_cut_X2 = max(p['I2'] - 2.0*dI - 0.6*p['I2'], 0.0)
        k_fb_ion += k_base * 4.0 * saha['n_X2p'] * np.expm1(np.clip(np.minimum(hnu_eV, E_cut_X2) / kT_eV, 0.0, 50.0))
    if saha['n_Op'] > 0.0:
        E_cut_O = max(13.6181 - dI - 9.146, 0.0)
        k_fb_ion += k_base * saha['n_Op'] * np.expm1(np.clip(np.minimum(hnu_eV, E_cut_O) / kT_eV, 0.0, 50.0))
    n_mp = saha['n_OHp'] + saha['n_H2Op'] + saha['n_O2p']
    if n_mp > 0.0:
        k_fb_ion += k_base * n_mp * np.expm1(np.clip(np.minimum(hnu_eV, max(4.5 - dI, 0.0)) / kT_eV, 0.0, 50.0))

    k_ff_neut = kappa_ff0_kasyanov_starostin(lam, T, n_e, saha['n_X0'], noble_gas)
    if saha['n_H0'] > 0.0:
        k_ff_neut += kappa_Hminus_ff_john1988(lam, T, n_e, saha['n_H0'])
    for sp_k, sk in [('O', 'n_O0'), ('H2O', 'n_H2O0'), ('OH', 'n_OH0'), ('H2', 'n_H20'), ('O2', 'n_O20')]:
        if saha[sk] > 0.0:
            k_ff_neut += kappa_ff0_kasyanov_starostin(lam, T, n_e, saha[sk], sp_k)

    s_Hm = sigma_pd_Hminus(lam) if sig_pre is None else sig_pre[0]
    s_Om = sigma_pd_Ominus(lam) if sig_pre is None else sig_pre[1]
    s_OHm = sigma_pd_OHminus(lam) if sig_pre is None else sig_pre[2]
    s_O2m = sigma_pd_O2minus(lam) if sig_pre is None else sig_pre[3]
    k_fb_Hm  = scale_Hminus * saha['n_Hm'] * s_Hm * stim
    k_fb_Om  = scale_Ominus * saha['n_Om'] * s_Om * stim
    k_fb_OHm = (scale_OHminus * saha['n_OHm'] * s_OHm * stim) if include_OHminus else z.copy()
    k_fb_O2m = (saha.get('n_O2m', 0.0) * s_O2m * stim) if include_O2minus else z.copy()
    return dict(ff_ion=k_ff_ion, ff_neut=k_ff_neut, fb_ion=k_fb_ion,
                fb_Hm=k_fb_Hm, fb_Om=k_fb_Om, fb_OHm=k_fb_OHm, fb_O2m=k_fb_O2m)

# ==============================================================================
# 4. Exact Spherical Ray-Traced Radiative Transfer (LTE & General Non-LTE)
# ==============================================================================
_LEGG_CACHE = {}
def _get_leggauss_u(n_rays):
    val = _LEGG_CACHE.get(n_rays)
    if val is None:
        xi, wi = np.polynomial.legendre.leggauss(n_rays)
        val = (0.5 * (xi + 1.0), 0.5 * wi)
        _LEGG_CACHE[n_rays] = val
    return val

def raytrace_sphere(r_edges, T_shells, kappa_channels_shells, lam_m, n_rays=32):
    N = len(T_shells); R = r_edges[-1]; Nlam = len(lam_m)
    chans = list(kappa_channels_shells.keys())
    kappa_tot = np.zeros((N, Nlam))
    for c in chans:
        kappa_tot += kappa_channels_shells[c]
    B_sh = np.zeros((N, Nlam))
    for i in range(N):
        if T_shells[i] > 1000.0:
            B_sh[i] = planck_B_lambda(lam_m, T_shells[i])
    u, w_u = _get_leggauss_u(n_rays)
    p_vals = R * np.sqrt(u)
    z_ed = np.sqrt(np.maximum(r_edges[None, :]**2 - p_vals[:, None]**2, 0.0))
    ds = z_ed[:, 1:] - z_ed[:, :-1]
    order = np.concatenate([np.arange(N - 1, -1, -1), np.arange(0, N)])
    I_ch = {c: np.zeros((n_rays, Nlam)) for c in chans}
    tau_ac = np.zeros((n_rays, Nlam))
    for sh in order:
        L = ds[:, sh]; act = L > 0.0
        if not np.any(act): continue
        L_a = L[act, None]; kt = kappa_tot[sh][None, :]
        dtau = kt * L_a
        phi = np.where(dtau > 1e-6, -np.expm1(-dtau) / np.where(dtau > 1e-6, dtau, 1.0),
                       1.0 - 0.5*dtau + (dtau**2)/6.0)
        common = np.exp(-tau_ac[act]) * B_sh[sh][None, :] * L_a * phi
        for c in chans:
            I_ch[c][act] += common * kappa_channels_shells[c][sh][None, :]
        tau_ac[act] += dtau
    out = {}; tot = np.zeros(Nlam); pref = 4.0 * (np.pi**2) * (R**2)
    for c in chans:
        out[c] = pref * np.dot(w_u, I_ch[c]); tot += out[c]
    out['total'] = tot
    out['tau_diam'] = 2.0 * np.dot(np.diff(r_edges), kappa_tot)
    return out

def raytrace_sphere_nonlte(r_edges, j_channels_shells, kappa_tot_shells, lam_m, n_rays=24, u_split=None):
    N = kappa_tot_shells.shape[0]; R = r_edges[-1]; Nlam = len(lam_m)
    chans = list(j_channels_shells.keys())
    u0, w0 = _get_leggauss_u(n_rays)
    if u_split is not None and 0.0 < u_split < 1.0:
        u = np.concatenate([u_split * u0, u_split + (1.0 - u_split) * u0])
        w_u = np.concatenate([u_split * w0, (1.0 - u_split) * w0])
    else:
        u, w_u = u0, w0
    n_tot_rays = len(u)
    p_vals = R * np.sqrt(u)
    z_ed = np.sqrt(np.maximum(r_edges[None, :]**2 - p_vals[:, None]**2, 0.0))
    ds = z_ed[:, 1:] - z_ed[:, :-1]
    order = np.concatenate([np.arange(N - 1, -1, -1), np.arange(0, N)])
    I_ch = {c: np.zeros((n_tot_rays, Nlam)) for c in chans}
    tau_ac = np.zeros((n_tot_rays, Nlam))
    for sh in order:
        L = ds[:, sh]; act = L > 0.0
        if not np.any(act): continue
        L_a = L[act, None]; kt = kappa_tot_shells[sh][None, :]
        dtau = kt * L_a
        phi = np.where(dtau > 1e-6, -np.expm1(-dtau) / np.where(dtau > 1e-6, dtau, 1.0),
                       1.0 - 0.5*dtau + (dtau**2)/6.0)
        common = np.exp(-tau_ac[act]) * L_a * phi
        for c in chans:
            I_ch[c][act] += common * j_channels_shells[c][sh][None, :]
        tau_ac[act] += dtau
    out = {}; tot = np.zeros(Nlam); pref = 4.0 * (np.pi**2) * (R**2)
    for c in chans:
        out[c] = pref * np.dot(w_u, I_ch[c]); tot += out[c]
    out['total'] = tot
    return out

# ==============================================================================
# 5. Converged Multi-Shell Homobaric Water SBSL Solver (With Ionization Enthalpy EOS)
# ==============================================================================
_CHEM_TABLES = {}
_AR4 = np.arange(4)[None, :]

def _bspline3_vec(t, x):
    """Exact cubic B-spline basis & 1st derivative (Cox-de Boor, matches RectBivariateSpline to ~3e-16)."""
    n = len(t) - 4
    i = np.clip(np.searchsorted(t, x, side='right') - 1, 3, n - 1)
    ti = t[i]; ti1 = t[i + 1]; ti2 = t[i + 2]; ti3 = t[i + 3]; tim1 = t[i - 1]; tim2 = t[i - 2]
    inv1 = 1.0 / (ti1 - ti)
    b1_0 = (ti1 - x) * inv1; b1_1 = (x - ti) * inv1
    inv2_0 = 1.0 / (ti1 - tim1); inv2_1 = 1.0 / (ti2 - ti)
    b2_0 = (ti1 - x) * b1_0 * inv2_0
    b2_1 = (x - tim1) * b1_0 * inv2_0 + (ti2 - x) * b1_1 * inv2_1
    b2_2 = (x - ti) * b1_1 * inv2_1
    t0 = b2_0 / (ti1 - tim2); t1_ = b2_1 / (ti2 - tim1); t2_ = b2_2 / (ti3 - ti)
    B = np.empty((len(x), 4)); dB = np.empty((len(x), 4))
    B[:, 0] = (ti1 - x) * t0
    B[:, 1] = (x - tim2) * t0 + (ti2 - x) * t1_
    B[:, 2] = (x - tim1) * t1_ + (ti3 - x) * t2_
    B[:, 3] = (x - ti) * t2_
    dB[:, 0] = -3.0 * t0
    dB[:, 1] = 3.0 * (t0 - t1_)
    dB[:, 2] = 3.0 * (t1_ - t2_)
    dB[:, 3] = 3.0 * t2_
    return (i - 3)[:, None] + _AR4, B, dB

def _bspline3_scalar(t, x):
    """Exact scalar cubic B-spline basis & 1st derivative (zero Python/SciPy wrapper overhead)."""
    nm1 = len(t) - 5
    i = 3
    while i < nm1 and t[i + 1] <= x:
        i += 1
    ti = t[i]; ti1 = t[i + 1]; ti2 = t[i + 2]; ti3 = t[i + 3]; tim1 = t[i - 1]; tim2 = t[i - 2]
    inv1 = 1.0 / (ti1 - ti)
    b1_0 = (ti1 - x) * inv1; b1_1 = (x - ti) * inv1
    inv2_0 = 1.0 / (ti1 - tim1); inv2_1 = 1.0 / (ti2 - ti)
    b2_0 = (ti1 - x) * b1_0 * inv2_0
    b2_1 = (x - tim1) * b1_0 * inv2_0 + (ti2 - x) * b1_1 * inv2_1
    b2_2 = (x - ti) * b1_1 * inv2_1
    t0 = b2_0 / (ti1 - tim2); t1_ = b2_1 / (ti2 - tim1); t2_ = b2_2 / (ti3 - ti)
    by = np.array([(ti1 - x) * t0, (x - tim2) * t0 + (ti2 - x) * t1_,
                   (x - tim1) * t1_ + (ti3 - x) * t2_, (x - ti) * t2_])
    dby = np.array([-3.0 * t0, 3.0 * (t0 - t1_), 3.0 * (t1_ - t2_), 3.0 * t2_])
    return i - 3, by, dby

def _get_chem_table(noble_gas, toegel_vdw='species_b', include_ion_eos=True):
    key = (noble_gas, toegel_vdw, bool(include_ion_eos))
    if key in _CHEM_TABLES:
        return _CHEM_TABLES[key]
    T_grid = np.array([
        250., 600., 1000., 1450., 2000., 2600., 3300., 4100., 5000.,
        6100., 7400., 8900., 10600., 12600., 15000., 18000., 21500., 25500., 30000.
    ])
    logP_grid = np.linspace(3.0, 11.5, 13)
    Xv_grid = np.array([1e-4, 0.01, 0.05, 0.15, 0.30, 0.55])
    nT, nP, nX = len(T_grid), len(logP_grid), len(Xv_grid)
    mol_m = np.ones((nT, nP, nX)); b_e = np.zeros((nT, nP, nX)); u_m = np.zeros((nT, nP, nX))
    p = NOBLE_PROPS[noble_gas]
    b_vec = B_WATER_SP.copy(); b_vec[0] = p['b']

    for iX, Xv in enumerate(Xv_grid):
        rX = (1.0 - Xv) / Xv
        b_avg = (1.0 - Xv) * b_vec[0] + Xv * b_vec[1]
        for iT, T in enumerate(T_grid):
            for iP, lP in enumerate(logP_grid):
                P = 10.0**lP
                fk, m_n, b_ev, u_v = solve_water_chem_eq_TP(T, P, Xv, noble_gas, toegel_vdw)
                if include_ion_eos and T >= 3500.0:
                    btot = (rX + m_n) * b_avg if toegel_vdw == 'mean_b' else (rX * b_vec[0] + b_ev)
                    nv0 = P / ((rX + m_n) * K_B * T + P * btot / N_A)
                    nv = np.empty(7); nv[0] = rX * nv0; nv[1:] = fk * nv0
                    sa = solve_saha_mixture(T, nv, noble_gas, 'SP', False)
                    dm_e = sa['n_e'] / max(nv0, 1.0)
                    E_ion = (
                        sa['n_Xp']*p['I1'] + sa['n_X2p']*(p['I1']+p['I2'])
                        + sa['n_Hp']*13.5984 + sa['n_Op']*13.6181
                        + sa['n_OHp']*13.017 + sa['n_H2Op']*12.621 + sa['n_O2p']*12.070
                    ) * EV + 1.5 * sa['n_e'] * K_B * T
                    m_n += dm_e
                    u_v += E_ion * (N_A / max(nv0, 1.0))
                mol_m[iT, iP, iX] = m_n; b_e[iT, iP, iX] = b_ev; u_m[iT, iP, iX] = u_v

    sp_mol = [RectBivariateSpline(T_grid, logP_grid, mol_m[:, :, i], kx=3, ky=3) for i in range(nX)]
    sp_b   = [RectBivariateSpline(T_grid, logP_grid, b_e[:, :, i],   kx=3, ky=3) for i in range(nX)]
    sp_u   = [RectBivariateSpline(T_grid, logP_grid, u_m[:, :, i],   kx=3, ky=3) for i in range(nX)]
    tx, ty, _ = sp_mol[0].tck
    c_mol = np.stack([sp.tck[2].reshape(nT, nP) for sp in sp_mol], axis=0)
    c_b   = np.stack([sp.tck[2].reshape(nT, nP) for sp in sp_b],   axis=0)
    c_u   = np.stack([sp.tck[2].reshape(nT, nP) for sp in sp_u],   axis=0)
    tbl = dict(
        T_grid=T_grid, logP_grid=logP_grid, Xv_grid=Xv_grid, Xv_list=Xv_grid.tolist(),
        tx=tx, ty_list=ty.tolist(), c_mol=c_mol, c_b=c_b, c_u=c_u,
    )
    _CHEM_TABLES[key] = tbl
    return tbl

def water_liquid_props(T_inf):
    Tc = T_inf - 273.15
    return dict(
        P_sat=611.21 * math.exp((18.678 - Tc / 234.5) * (Tc / (257.14 + Tc))),
        rho_l=999.84 + 0.0679*Tc - 0.00909*Tc**2 + 1.0e-4*Tc**3,
        mu_l=2.414e-5 * 10.0**(247.8 / (T_inf - 140.0)),
        sigma=0.07564 - 1.48e-4*Tc - 2.4e-7*Tc**2,
        c_l=1402.4 + 5.037*Tc - 0.0581*Tc**2 + 3.34e-4*Tc**3,
        k_l=0.569 + 0.0018*Tc - 7.5e-6*Tc**2,
        cp_l=4217.0 - 2.5*Tc + 0.04*Tc**2,
        B_tait=3049.13e5, n_tait=7.15,
    )

def h2so4_85_liquid_props():
    return dict(P_sat=5.33, rho_l=1800.0, mu_l=0.025, sigma=0.055, c_l=1470.0,
                k_l=0.38, cp_l=1800.0, B_tait=4500e5, n_tait=7.0)

def solve_homobaric_bubble(R0, Pa, freq, T_inf=293.15, noble_gas='Ar', liquid='water',
                           N_shells=32, cluster_exp=1.5, include_vapor=True,
                           include_chem=True, toegel_vdw='species_b', include_ion_eos=True,
                           rtol=1e-7, atol=1e-10, full_cycle_multishell=False, strict_stage2_rtol=False):
    lprop = water_liquid_props(T_inf) if liquid == 'water' else h2so4_85_liquid_props()
    gprop = NOBLE_PROPS[noble_gas]
    P0 = P_ATM; omega = 2.0 * math.pi * freq; T_period = 1.0 / freq
    P_eq = P0 + 2.0 * lprop['sigma'] / R0
    P_v0 = lprop['P_sat'] if include_vapor else 0.0
    V0 = (4.0 / 3.0) * math.pi * R0**3
    b_X = gprop['b']; b_v = B_WATER_SP[1]
    N_tot0 = P_eq * V0 / (R_U * T_inf + P_eq * b_X)
    N_X_tot = N_tot0 * (max(P_eq - P_v0, 100.0) / P_eq)
    N_v_init = N_tot0 * (P_v0 / P_eq) if include_vapor else 0.0
    k300, k_exp, Dv0 = gprop['k300'], gprop['k_exp'], gprop['Dv0']
    rho_l, mu_l, sigma_l, P_sat_inf = lprop['rho_l'], lprop['mu_l'], lprop['sigma'], lprop['P_sat']
    B_t, n_t = lprop['B_tait'], lprop['n_tait']
    alpha_l = lprop['k_l'] / (rho_l * lprop['cp_l'])
    chem_table = _get_chem_table(noble_gas, toegel_vdw, include_ion_eos) if (include_vapor and include_chem) else None

    R_sc, t_sc = R0, 1e-6; V_sc = R_sc / t_sc; N_sc = N_X_tot; T_sc = 1000.0

    def _vapor_flux(R, Rd, P, T_w, N_v):
        if not include_vapor: return 0.0
        D_gv = Dv0 * (0.5*(T_w + T_inf)/300.0)**1.75 * (P0 / max(P, 100.0))
        l_bl = math.sqrt(R * D_gv / math.hypot(Rd, 0.1))
        l_diff = 1.0 / math.hypot(1.0 / max(l_bl, 1e-12), math.pi / max(R, 1e-12))
        dNv = 4.0 * math.pi * (R**2) * (D_gv / max(l_diff, 1e-12)) * (P_sat_inf/(R_U*T_inf) - N_v/((4.0/3.0)*math.pi*R**3))
        return 0.0 if (N_v < 1e-6 * N_X_tot and dNv < 0.0) else dNv

    def _gilmore_Rdd(t, R, Rd, P, dP_dt):
        P_s = -Pa * math.sin(omega * t); dPs = -Pa * omega * math.cos(omega * t)
        P_b = P - 2.0 * sigma_l / R - 4.0 * mu_l * Rd / R
        dPb = dP_dt + (2.0 * sigma_l * Rd + 4.0 * mu_l * Rd**2) / (R**2)
        Pb_eff = max(P_b, -0.9 * B_t)
        rho_b = rho_l * ((Pb_eff + B_t) / (P0 + B_t))**(1.0 / n_t)
        c_b = math.sqrt(n_t * (Pb_eff + B_t) / rho_b)
        H_b = (n_t / (n_t - 1.0)) * ((Pb_eff + B_t) / rho_b - (P0 + B_t) / rho_l)
        M = Rd / c_b
        lhs = (1.0 - M) * R + 4.0 * mu_l / (rho_b * c_b)
        rhs_v = (1.0 + M)*(H_b - P_s/rho_l) + (R/c_b)*(dPb/rho_b - dPs/rho_l) - 1.5*(1.0 - M/3.0)*Rd**2
        return rhs_v / max(lhs, 1e-12)

    def build_sys(N_cur):
        s = np.linspace(0.0, 1.0, N_cur + 1)
        f_sh = np.diff(1.0 - (1.0 - s)**cluster_exp); f_sh /= np.sum(f_sh)
        N_X_sh = N_X_tot * f_sh; n_base = 3 if include_vapor else 2

        def eval_thermo(T_arr, N_v_tot, R):
            N_v_sh = N_v_tot * f_sh; V_bub = (4.0 / 3.0) * math.pi * R**3
            X_v0 = N_v_tot / max(N_X_tot + N_v_tot, 1e-30)
            b_Xu = ((1.0 - X_v0)*b_X + X_v0*b_v) if (chem_table is not None and toegel_vdw == 'mean_b') else b_X
            b_vu = b_Xu if (chem_table is not None and toegel_vdw == 'mean_b') else b_v
            if chem_table is None or N_v_tot <= 0.0:
                N_tot = N_X_sh + N_v_sh; B_sh = N_X_sh * b_Xu + N_v_sh * b_vu
                P = float(R_U * np.dot(N_tot, T_arr) / max(V_bub - np.sum(B_sh), 1e-6 * V_bub))
                V_sh = B_sh + N_tot * R_U * T_arr / P
                dU_dT = 1.5 * R_U * N_X_sh + (N_v_sh * (3.0 + _vib_cv_R(T_arr, THETA_VIB['H2O'])) * R_U if N_v_tot > 0 else 0.0)
                alpha_i = N_tot * R_U / P; chi_i = -N_tot * R_U * T_arr / (P * P)
                return P, V_sh, alpha_i, chi_i, -P * chi_i, dU_dT + P * alpha_i

            B_init = float(np.sum(N_X_sh * b_Xu + N_v_sh * b_vu))
            P = R_U * float(np.dot(N_X_sh + N_v_sh, T_arr)) / max(V_bub - B_init, 0.02 * V_bub)
            if P < 1e3: P = 1e3
            elif P > 3e11: P = 3e11
            T_g = chem_table['T_grid']; lP_g = chem_table['logP_grid']; Xv_l = chem_table['Xv_list']
            lP_lo = float(lP_g[0]); lP_hi = float(lP_g[-1])
            Tc = np.clip(T_arr, T_g[0], T_g[-1])
            xv = Xv_l[0] if X_v0 < Xv_l[0] else (Xv_l[-1] if X_v0 > Xv_l[-1] else X_v0)
            iX = 0; nXm2 = len(Xv_l) - 2
            while iX < nXm2 and Xv_l[iX + 1] < xv:
                iX += 1
            w1 = (xv - Xv_l[iX]) / (Xv_l[iX + 1] - Xv_l[iX]); w0 = 1.0 - w1
            Cm = w0 * chem_table['c_mol'][iX] + w1 * chem_table['c_mol'][iX + 1]
            Cb = w0 * chem_table['c_b'][iX]   + w1 * chem_table['c_b'][iX + 1]
            Cu = w0 * chem_table['c_u'][iX]   + w1 * chem_table['c_u'][iX + 1]
            idx4, Bx, dBx = _bspline3_vec(chem_table['tx'], Tc)
            ty_l = chem_table['ty_list']
            inv_ln10 = 1.0 / math.log(10.0)
            eval_fresh = True
            for _ in range(15):
                lP = math.log10(P if P > 1.0 else 1.0)
                if lP < lP_lo: lP = lP_lo
                elif lP > lP_hi: lP = lP_hi
                iy0, by0, dby0 = _bspline3_scalar(ty_l, lP)
                cm_y = Cm[:, iy0:iy0+4] @ by0; cb_y = Cb[:, iy0:iy0+4] @ by0
                mm = np.sum(Bx * cm_y[idx4], axis=1)
                be = np.sum(Bx * cb_y[idx4], axis=1)
                N_tot = N_X_sh + N_v_sh * mm; B_sh = N_X_sh * b_Xu + N_v_sh * be
                V_sh = B_sh + N_tot * R_U * T_arr / P
                res = float(np.sum(V_sh)) - V_bub
                if abs(res) <= 1e-15 * V_bub:
                    eval_fresh = False
                    break
                cm_dy = Cm[:, iy0:iy0+4] @ dby0; cb_dy = Cb[:, iy0:iy0+4] @ dby0
                dml = np.sum(Bx * cm_dy[idx4], axis=1) * inv_ln10
                dbl = np.sum(Bx * cb_dy[idx4], axis=1) * inv_ln10
                dV = float(np.sum(N_v_sh * dbl + (N_v_sh * dml - N_tot) * R_U * T_arr / P))
                if dV >= -1e-30 * V_bub: dV = -float(np.sum(N_tot * R_U * T_arr / P))
                dlnP = -res / dV
                if dlnP < -1.5: dlnP = -1.5
                elif dlnP > 1.5: dlnP = 1.5
                P = P * math.exp(dlnP)
                if P < 1e3: P = 1e3
                elif P > 3e11: P = 3e11
                if abs(dlnP) < 1e-15: break

            if eval_fresh:
                lP = math.log10(P if P > 1.0 else 1.0)
                if lP < lP_lo: lP = lP_lo
                elif lP > lP_hi: lP = lP_hi
                iy0, by0, dby0 = _bspline3_scalar(ty_l, lP)
                cm_y = Cm[:, iy0:iy0+4] @ by0; cb_y = Cb[:, iy0:iy0+4] @ by0
                mm = np.sum(Bx * cm_y[idx4], axis=1)
                be = np.sum(Bx * cb_y[idx4], axis=1)
                N_tot = N_X_sh + N_v_sh * mm; B_sh = N_X_sh * b_Xu + N_v_sh * be
                V_sh = B_sh + N_tot * R_U * T_arr / P
            dlogP_dP = 1.0 / ((P if P > 1.0 else 1.0) * math.log(10.0))
            cu_y = Cu[:, iy0:iy0+4] @ by0
            cm_dy = Cm[:, iy0:iy0+4] @ dby0; cb_dy = Cb[:, iy0:iy0+4] @ dby0; cu_dy = Cu[:, iy0:iy0+4] @ dby0
            dmT = np.sum(dBx * cm_y[idx4], axis=1)
            dbT = np.sum(dBx * cb_y[idx4], axis=1)
            duT = np.sum(dBx * cu_y[idx4], axis=1)
            dmP = np.sum(Bx * cm_dy[idx4], axis=1) * dlogP_dP
            dbP = np.sum(Bx * cb_dy[idx4], axis=1) * dlogP_dP
            duP = np.sum(Bx * cu_dy[idx4], axis=1) * dlogP_dP
            dU_dT = 1.5 * R_U * N_X_sh + N_v_sh * duT; dU_dP = N_v_sh * duP
            alpha_i = N_v_sh * dbT + (N_tot + T_arr * N_v_sh * dmT) * R_U / P
            chi_i = N_v_sh * dbP + (N_v_sh * dmP * P - N_tot) * R_U * T_arr / (P * P)
            Cp_eff = np.maximum(dU_dT + P * alpha_i, 1.5 * R_U * N_X_sh)
            return P, V_sh, alpha_i, chi_i, -(dU_dP + P * chi_i), Cp_eff

        def rhs(tau, y):
            t = tau * t_sc; R = max(y[0] * R_sc, 1e-9); Rd = y[1] * V_sc
            N_v = max(y[2] * N_sc, 0.0) if include_vapor else 0.0
            T_arr = np.maximum(y[n_base:] * T_sc, 100.0)
            P, V_sh, alpha_i, chi_i, gamma_i, Cp_eff = eval_thermo(T_arr, N_v, R)
            r_ed = np.empty(N_cur + 1); r_ed[0] = 0.0
            r_ed[1:] = np.cbrt(np.maximum(3.0 * np.cumsum(V_sh) / (4.0 * math.pi), 0.0))
            r_mid = 0.5 * (r_ed[:-1] + r_ed[1:])
            X_v = (N_v / max(N_X_tot + N_v, 1e-30)) if include_vapor else 0.0
            dNv = _vapor_flux(R, Rd, P, T_arr[-1], N_v)
            k_sh = (1.0 - X_v) * (k300 * (T_arr / 300.0)**k_exp) + X_v * (0.0185 * (T_arr / 300.0)**1.15)
            Q_cond = np.zeros(N_cur)
            if N_cur > 1:
                kf = 2.0 * k_sh[:-1] * k_sh[1:] / np.maximum(k_sh[:-1] + k_sh[1:], 1e-12)
                flx = -4.0 * math.pi * (r_ed[1:-1]**2) * kf * (T_arr[1:] - T_arr[:-1]) / np.maximum(r_mid[1:] - r_mid[:-1], 1e-12)
                Q_cond[:-1] -= flx; Q_cond[1:] += flx
                dr_w = max(R - r_mid[-1], 1e-12)
            else:
                chi_g = k_sh[0] / max(Cp_eff[0] / ((4.0/3.0)*math.pi*R**3), 1e-6)
                l_th = math.sqrt(R * chi_g / math.hypot(Rd, 0.1))
                dr_w = 1.0 / math.hypot(1.0 / max(l_th, 1e-12), math.pi / max(R, 1e-12))
            del_l = 1.0 / math.hypot(1.0 / math.sqrt(alpha_l * R / math.hypot(Rd, 1.0)), 2.0 / max(R, 1e-12))
            Q_cond[-1] -= 4.0 * math.pi * (R**2) * (T_arr[-1] - T_inf) / (dr_w / max(k_sh[-1], 1e-12) + del_l / lprop['k_l'])
            if include_vapor:
                dNv_p = 0.5 * (dNv + math.hypot(dNv, 1e-12 * N_X_tot))
                Q_vap = (dNv_p * f_sh) * (4.0 * R_U) * (T_inf - T_arr)
                dV_dNv = f_sh * (b_v + R_U * T_arr / P)
            else:
                Q_vap = np.zeros(N_cur); dV_dNv = np.zeros(N_cur)
            Q_net = Q_cond + Q_vap
            dP_dt = (4.0*math.pi*(R**2)*Rd - dNv*float(np.sum(dV_dNv)) - float(np.sum(alpha_i*Q_net/Cp_eff))) / float(np.sum(alpha_i*(gamma_i/Cp_eff) + chi_i))
            dT_dt = (gamma_i * dP_dt + Q_net) / Cp_eff
            Rdd = _gilmore_Rdd(t, R, Rd, P, dP_dt)
            dy = np.empty_like(y)
            dy[0] = (Rd / R_sc) * t_sc; dy[1] = (Rdd / V_sc) * t_sc
            if include_vapor: dy[2] = (dNv / N_sc) * t_sc
            dy[n_base:] = (dT_dt / T_sc) * t_sc
            return dy

        return rhs, eval_thermo, f_sh, N_X_sh, n_base

    def _make_atol(dim, atol_scalar):
        # Velocity state y[1] = Rd / V_sc reaches O(200) and crosses 0 with |dy[1]/dtau| ~ 4e6
        # at minimum radius. Scaling atol[1] by 1000x (still ~1e-10 of peak velocity) avoids
        # BDF step-size underflow at the turnaround zero-crossing across NumPy/SciPy platforms.
        av = np.full(dim, atol_scalar, dtype=float)
        av[1] = atol_scalar * 1000.0
        return av

    tau_end = T_period / t_sc
    if not full_cycle_multishell:
        rhs1, _, _, _, nb1 = build_sys(1)
        y0_1 = np.empty(nb1 + 1); y0_1[0], y0_1[1] = 1.0, 0.0
        if include_vapor: y0_1[2] = N_v_init / N_sc
        y0_1[nb1] = T_inf / T_sc
        def ev_rmax(tau, y): return y[1] if tau > 0.1 * tau_end else 1.0
        ev_rmax.terminal = True; ev_rmax.direction = -1
        sol1 = solve_ivp(rhs1, (0.0, tau_end), y0_1, method='BDF', rtol=rtol,
                         atol=_make_atol(len(y0_1), atol), max_step=0.5, events=ev_rmax)
        assert sol1.success, sol1.message
        tau_N0 = sol1.t[-1]; R_max_val = float(sol1.y[0, -1] * R_sc)
        rhsN, evalN, f_sh, N_X_sh, nbN = build_sys(N_shells)
        y_N0 = np.empty(nbN + N_shells); y_N0[0], y_N0[1] = sol1.y[0, -1], sol1.y[1, -1]
        if include_vapor: y_N0[2] = sol1.y[2, -1]
        y_N0[nbN:] = sol1.y[nb1, -1]
    else:
        rhsN, evalN, f_sh, N_X_sh, nbN = build_sys(N_shells)
        y_N0 = np.empty(nbN + N_shells); y_N0[0], y_N0[1] = 1.0, 0.0
        if include_vapor: y_N0[2] = N_v_init / N_sc
        y_N0[nbN:] = T_inf / T_sc; tau_N0 = 0.0; R_max_val = R0

    win = 2.5e-9 if liquid == 'water' else 50.0e-9
    def ev_rmin(tr, y): return y[1] if y[0] < 0.75 else -1.0
    ev_rmin.terminal = True; ev_rmin.direction = 1
    rtol_s2 = rtol if strict_stage2_rtol else max(rtol, 1e-6)
    atol_s2 = atol if strict_stage2_rtol else max(atol, 1e-9)
    sol_col = solve_ivp(lambda tr, y: rhsN(tau_N0 + tr, y), (0.0, tau_end - tau_N0), y_N0,
                        method='BDF', rtol=rtol_s2, atol=_make_atol(len(y_N0), atol_s2),
                        max_step=0.25, events=ev_rmin)
    assert sol_col.success, sol_col.message
    if full_cycle_multishell: R_max_val = float(np.max(sol_col.y[0] * R_sc))
    t_col = (tau_N0 + sol_col.t) * t_sc; t_min_approx = t_col[-1]

    i_pre = max(0, np.searchsorted(t_col, t_min_approx - 2.0 * win) - 2)
    tau_a = tau_N0 + sol_col.t[i_pre]; tau_b = min(tau_end, (t_min_approx + 2.0 * win) / t_sc)
    max_dt_f = (0.04e-9 if liquid == 'water' else 0.5e-9) / t_sc
    sol_fine = solve_ivp(lambda tr, y: rhsN(tau_a + tr, y), (0.0, tau_b - tau_a), sol_col.y[:, i_pre].copy(),
                         method='BDF', rtol=min(rtol, 1e-8), atol=_make_atol(len(y_N0), min(atol, 1e-11)),
                         max_step=max_dt_f, dense_output=True)
    assert sol_fine.success, sol_fine.message
    t_fr = (tau_a + sol_fine.t) * t_sc
    t_min = float(t_fr[np.argmin(sol_fine.y[0])])

    if liquid == 'water':
        dt_g = np.unique(np.concatenate([
            np.linspace(-1.2e-9, -0.30e-9, 6),
            np.linspace(-0.30e-9, -0.14e-9, 6),
            np.linspace(-0.14e-9, 0.14e-9, 25),
            np.linspace(0.14e-9, 0.30e-9, 6),
            np.linspace(0.30e-9, 1.2e-9, 6),
        ]))
    else:
        dt_g = np.unique(np.concatenate([
            np.linspace(-35.0e-9, -12.0e-9, 15),
            np.linspace(-12.0e-9, 12.0e-9, 61),
            np.linspace(12.0e-9, 35.0e-9, 15),
        ]))
    t_ev = np.clip(t_min + dt_g, t_fr[0], t_fr[-1])
    Y_ev = sol_fine.sol(t_ev / t_sc - tau_a)
    Nt = len(t_ev); R_ev = Y_ev[0] * R_sc
    Nv_ev = np.maximum(Y_ev[2] * N_sc, 0.0) if include_vapor else np.zeros(Nt)
    T_ev = np.maximum(Y_ev[nbN:].T * T_sc, 100.0)
    P_ev = np.zeros(Nt); r_ed_ev = np.zeros((Nt, N_shells + 1))
    n_X_ev = np.zeros((Nt, N_shells)); n_v0_ev = np.zeros((Nt, N_shells))
    for k in range(Nt):
        Pk, V_sh, _, _, _, _ = evalN(T_ev[k], Nv_ev[k], R_ev[k])
        P_ev[k] = Pk
        r_ed_ev[k, 1:] = np.cbrt(np.maximum(3.0 * np.cumsum(V_sh) / (4.0 * math.pi), 0.0))
        n_X_ev[k] = (N_X_sh * N_A) / np.maximum(V_sh, 1e-30)
        n_v0_ev[k] = (Nv_ev[k] * f_sh * N_A) / np.maximum(V_sh, 1e-30)
    ip = int(np.argmax(T_ev[:, 0]))
    return dict(R0=R0, Pa=Pa, freq=freq, T_inf=T_inf, noble_gas=noble_gas, liquid=liquid,
                R_max=R_max_val, R_min=float(np.min(R_ev)), T_max_core=float(np.max(T_ev[:, 0])),
                P_max=float(np.max(P_ev)), X_v_trapped=float(Nv_ev[ip] / max(N_X_tot + Nv_ev[ip], 1e-30)),
                t_eval=t_ev, R_ev=R_ev, P_ev=P_ev, T_ev=T_ev, r_edges_ev=r_ed_ev,
                n_X_ev=n_X_ev, n_v0_ev=n_v0_ev, N_shells=N_shells,
                toegel_vdw=toegel_vdw, include_chem=include_chem)

def compute_bubble_radiation(hydro, lam_m=None, ipl_model='SP', include_neg_ions=True,
                             include_OHminus=True, include_O2minus=False,
                             scale_Hminus=1.0, scale_Ominus=1.0, scale_OHminus=1.0,
                             g_ff_heavy=1.2, use_biberman=True, n_rays=32):
    if lam_m is None:
        lam_m = np.linspace(200e-9, 800e-9, 49)
    toegel_vdw = hydro['toegel_vdw']; include_chem = hydro['include_chem']
    Nt = len(hydro['t_eval']); N_sh = hydro['N_shells']; Nlam = len(lam_m); ng = hydro['noble_gas']
    chans = ['ff_ion', 'ff_neut', 'fb_ion', 'fb_Hm', 'fb_Om', 'fb_OHm', 'fb_O2m']
    sig_pre = (sigma_pd_Hminus(lam_m), sigma_pd_Ominus(lam_m), sigma_pd_OHminus(lam_m), sigma_pd_O2minus(lam_m))

    ck = ('_cc', toegel_vdw, bool(include_chem))
    if ck not in hydro:
        nvg = np.zeros((Nt, N_sh, 7))
        for k in range(Nt):
            T_sh = hydro['T_ev'][k]
            if np.max(T_sh) < 4200.0: continue
            Pk = hydro['P_ev'][k]
            for i in range(N_sh):
                Ti = float(T_sh[i])
                if Ti < 3500.0: continue
                nXi, nv0i = float(hydro['n_X_ev'][k, i]), float(hydro['n_v0_ev'][k, i])
                nvg[k, i, 0] = nXi
                if include_chem and nv0i > 1e5:
                    f_sp, _, _, _ = solve_water_chem_eq_TP(Ti, Pk, nv0i/(nXi+nv0i), ng, toegel_vdw)
                    nvg[k, i, 1:] = f_sp * nv0i
                else:
                    nvg[k, i, 1] = nv0i
        hydro[ck] = nvg
    nvg = hydro[ck]

    sk = ('_sc', toegel_vdw, bool(include_chem), ipl_model, bool(include_neg_ions), bool(include_OHminus), bool(include_O2minus))
    if sk not in hydro:
        sg = [[None] * N_sh for _ in range(Nt)]
        for k in range(Nt):
            T_sh = hydro['T_ev'][k]
            if np.max(T_sh) < 4200.0: continue
            for i in range(N_sh):
                if T_sh[i] < 3500.0: continue
                sg[k][i] = solve_saha_mixture(float(T_sh[i]), nvg[k, i], ng, ipl_model, include_neg_ions, include_OHminus, include_O2minus)
        hydro[sk] = sg
    sg = hydro[sk]

    kk = ('_kc', sk, len(lam_m), float(lam_m[0]), float(lam_m[-1]), g_ff_heavy, bool(use_biberman))
    if kk not in hydro:
        kgrid = [None] * Nt
        peak_OH_c = 0.0; max_dI_c = 0.0
        for k in range(Nt):
            T_sh = hydro['T_ev'][k]
            if np.max(T_sh) < 4200.0: continue
            r_ed = hydro['r_edges_ev'][k]
            kap_sh = {c: np.zeros((N_sh, Nlam)) for c in chans}
            OH_k = 0.0
            for i in range(N_sh):
                sa = sg[k][i]
                if sa is None: continue
                OH_k += nvg[k, i, 2] * (4.0/3.0) * math.pi * (r_ed[i+1]**3 - r_ed[i]**3)
                if sa['dI_eV'] > max_dI_c: max_dI_c = sa['dI_eV']
                kp = compute_continuum_kappas(lam_m, float(T_sh[i]), sa, ng, 1.0, 1.0, 1.0,
                                              include_OHminus, include_O2minus, g_ff_heavy, use_biberman, sig_pre=sig_pre)
                for c in chans: kap_sh[c][i] = kp[c]
            if OH_k > peak_OH_c: peak_OH_c = OH_k
            kgrid[k] = kap_sh
        hydro[kk] = (kgrid, max_dI_c, peak_OH_c)
    kgrid, max_dI, peak_OH = hydro[kk]

    P_lam_t = {c: np.zeros((Nt, Nlam)) for c in chans}
    P_tot_t = np.zeros((Nt, Nlam)); tau_max = np.zeros(Nlam)
    for k in range(Nt):
        kap_base = kgrid[k]
        if kap_base is None: continue
        if scale_Hminus == 1.0 and scale_Ominus == 1.0 and scale_OHminus == 1.0:
            kap_sh = kap_base
        else:
            kap_sh = {
                'ff_ion': kap_base['ff_ion'], 'ff_neut': kap_base['ff_neut'],
                'fb_ion': kap_base['fb_ion'], 'fb_O2m': kap_base['fb_O2m'],
                'fb_Hm':  kap_base['fb_Hm']  * scale_Hminus,
                'fb_Om':  kap_base['fb_Om']  * scale_Ominus,
                'fb_OHm': kap_base['fb_OHm'] * scale_OHminus,
            }
        res = raytrace_sphere(hydro['r_edges_ev'][k], hydro['T_ev'][k], kap_sh, lam_m, n_rays=n_rays)
        for c in chans: P_lam_t[c][k] = res[c]
        P_tot_t[k] = res['total']; tau_max = np.maximum(tau_max, res['tau_diam'])

    t = hydro['t_eval']; E_ph = H_P * C_0 / lam_m
    P_t = np.trapezoid(P_tot_t, lam_m, axis=1)
    N_phot = float(np.trapezoid(np.trapezoid(P_tot_t / E_ph[None, :], lam_m, axis=1), t))
    frac = {}
    for c in chans:
        Nc = float(np.trapezoid(np.trapezoid(P_lam_t[c] / E_ph[None, :], lam_m, axis=1), t))
        frac[c] = Nc / max(N_phot, 1e-30)
    S_W_nm = hydro['freq'] * np.trapezoid(P_tot_t, t, axis=0) * 1e-9

    def calc_fwhm(t_a, y_a):
        ym = float(np.max(y_a))
        if ym <= 0.0: return 0.0
        ab = np.where(y_a >= 0.5 * ym)[0]
        if len(ab) < 2: return 0.0
        iL, iR = ab[0], ab[-1]
        tL = t_a[iL] if iL == 0 else t_a[iL-1] + (0.5*ym - y_a[iL-1])/(y_a[iL]-y_a[iL-1])*(t_a[iL]-t_a[iL-1])
        tR = t_a[iR] if iR == len(t_a)-1 else t_a[iR] + (0.5*ym - y_a[iR])/(y_a[iR+1]-y_a[iR])*(t_a[iR+1]-t_a[iR])
        return float((tR - tL) * 1e12)

    m_uv = (lam_m >= 300e-9) & (lam_m <= 400e-9)
    m_rd = (lam_m >= 590e-9) & (lam_m <= 650e-9)
    return dict(
        N_phot=N_phot, frac_phot=frac, S_lam_W_nm=S_W_nm, tau_diam_max=tau_max, max_dI_eV=max_dI,
        peak_OH=peak_OH, fwhm_ps=calc_fwhm(t, P_t),
        fwhm_uv_ps=calc_fwhm(t, np.trapezoid(P_tot_t[:, m_uv], lam_m[m_uv], axis=1)),
        fwhm_red_ps=calc_fwhm(t, np.trapezoid(P_tot_t[:, m_rd], lam_m[m_rd], axis=1)),
    )

# ==============================================================================
# 6. Official NIST ASD Ar I & Ar II Line Tables + 1D Compressible NS Solver
# ==============================================================================
AR_I_NIR_LINES = np.array([
    [696.5431, 6.40e6, 11.54835, 13.32786, 5, 3], [706.7218, 3.80e6, 11.54835, 13.30223, 5, 5],
    [714.7042, 6.30e5, 11.54835, 13.28264, 5, 3], [727.2936, 1.83e6, 11.62359, 13.32786, 3, 3],
    [738.3980, 8.50e6, 11.62359, 13.30223, 3, 5], [750.3869, 4.50e7, 11.82807, 13.47989, 3, 1],
    [751.4652, 4.00e7, 11.62359, 13.27304, 3, 1], [763.5106, 2.45e7, 11.54835, 13.17178, 5, 5],
    [772.3761, 5.20e6, 11.54835, 13.15314, 5, 3], [772.4207, 1.17e7, 11.72316, 13.32786, 1, 3],
    [794.8176, 1.86e7, 11.72316, 13.28264, 1, 3], [800.6157, 4.90e6, 11.62359, 13.17178, 3, 5],
    [801.4786, 9.30e6, 11.54835, 13.09487, 5, 5], [810.3693, 2.50e7, 11.62359, 13.15314, 3, 3],
    [811.5311, 3.30e7, 11.54835, 13.07572, 5, 7], [826.4522, 1.53e7, 11.82807, 13.32786, 3, 3],
    [840.8210, 2.23e7, 11.82807, 13.30223, 3, 5], [842.4648, 2.15e7, 11.62359, 13.09487, 3, 5],
    [852.1442, 1.39e7, 11.82807, 13.28264, 3, 3], [912.2967, 1.89e7, 11.54835, 12.90702, 5, 3],
])
AR_I_VIS_LINES = np.array([
    [415.8590, 1.40e6, 11.54835, 14.52891, 5, 5], [418.1884, 5.60e5, 11.72316, 14.68712, 1, 3],
    [419.0713, 2.80e5, 11.54835, 14.50607, 5, 5], [419.1029, 5.40e5, 11.72316, 14.68065, 1, 3],
    [419.8317, 2.57e6, 11.62359, 14.57595, 3, 1], [420.0674, 9.70e5, 11.54835, 14.49905, 5, 7],
    [425.9362, 3.98e6, 11.82807, 14.73812, 3, 1], [426.6286, 3.10e5, 11.62359, 14.52891, 3, 5],
    [427.2169, 8.00e5, 11.62359, 14.52491, 3, 3], [430.0101, 3.77e5, 11.62359, 14.50607, 3, 5],
    [433.3561, 5.70e5, 11.82807, 14.68829, 3, 5], [451.0733, 1.18e6, 11.82807, 14.57595, 3, 1],
])
AR_II_VIS_LINES = np.array([
    [413.1724, 8.50e7, 18.42655, 21.42649, 4, 2], [427.7528, 8.00e7, 18.45412, 21.35185, 6, 4],
    [433.1200, 5.74e7, 16.74853, 19.61031, 4, 4], [434.8064, 1.171e8, 16.64385, 19.49453, 6, 8],
    [437.0753, 6.60e7, 18.65654, 21.49257, 4, 4], [437.9667, 1.004e8, 16.81247, 19.64259, 2, 2],
    [440.0986, 3.04e7, 16.40651, 19.22293, 8, 6], [442.6001, 8.17e7, 16.74853, 19.54901, 4, 6],
    [443.0189, 5.69e7, 16.81247, 19.61031, 2, 4], [448.1811, 4.55e7, 18.73247, 21.49805, 6, 6],
    [454.5052, 4.71e7, 17.14021, 19.86716, 4, 4], [457.9350, 8.00e7, 17.26584, 19.97255, 2, 2],
    [458.9898, 6.64e7, 18.42655, 21.12704, 4, 6], [460.9567, 7.89e7, 18.45412, 21.14309, 6, 8],
    [465.7901, 8.92e7, 17.14021, 19.80119, 4, 2], [472.6868, 5.88e7, 17.14021, 19.76226, 4, 4],
    [473.5906, 5.80e7, 16.64385, 19.26109, 6, 4], [476.4865, 6.40e7, 17.26584, 19.86716, 2, 4],
    [480.6020, 7.80e7, 16.64385, 19.22293, 6, 6], [484.7810, 8.49e7, 16.74853, 19.30541, 4, 2],
    [487.9864, 8.23e7, 17.14021, 19.68005, 4, 6], [496.5080, 3.94e7, 17.26584, 19.76226, 2, 4],
    [500.9334, 1.51e7, 16.74853, 19.22293, 4, 6],
])

def ar_line_widths_vec_m(wl_nm, T, n_e, n_Ar, series='ArI_4p'):
    wl_m = wl_nm * 1e-9; m_Ar = NOBLE_PROPS['Ar']['M'] / N_A
    sig_Ar = math.pi * (2.0 * 188e-12)**2
    dnu_vdw = math.sqrt(8.0 * K_B * T / (math.pi**3 * m_Ar)) * sig_Ar * n_Ar
    c_vdw = 1.0 if series == 'ArI_4p' else (1.8 if series == 'ArI_5p' else 0.4)
    w_vdw = c_vdw * (wl_m**2 / C_0) * dnu_vdw
    ne_23 = n_e / 1e23; T4 = max(T / 1e4, 0.2)
    if series == 'ArI_4p':
        w_st = (0.0789 * (wl_nm / 763.51)**2 * (T4**0.33) * 1e-9) * ne_23 * (1.0 + min(0.8, 0.055 * max(ne_23, 1e-6)**0.25))
    elif series == 'ArI_5p':
        w_st = (0.25 * (wl_nm / 420.0)**2 * (T4**0.33) * 1e-9) * ne_23
    else:
        w_st = (0.035 * (wl_nm / 460.0)**2 * (T4**(-0.15)) * 1e-9) * ne_23
    return w_vdw + w_st + 0.17e-9, 0.36 * w_vdw + 0.35 * w_st

def compute_ar_line_kappas(lam_m, T, saha, T_exc_ArI=None, T_exc_ArII=None, include_dissolution=True, only_arII=False):
    lam = np.asarray(lam_m, dtype=float)
    k1 = np.zeros_like(lam); j1 = np.zeros_like(lam); k2 = np.zeros_like(lam); j2 = np.zeros_like(lam)
    if T < 2500.0: return k1, j1, k2, j2
    T1 = T if T_exc_ArI is None else T_exc_ArI
    T2 = T if T_exc_ArII is None else T_exc_ArII
    kT1 = K_B * T1 / EV; kT2 = K_B * T2 / EV
    Z0 = 1.0 + 12.0 * math.exp(-11.62 / kT1) + 36.0 * math.exp(-13.18 / kT1)
    Z1 = 4.0 + 2.0 * math.exp(-0.1775 / kT2) + 12.0 * math.exp(-16.7 / kT2)
    n_Ar0, n_Arp, n_e, dI = saha['n_X0'], saha['n_Xp'], saha['n_e'], saha['dI_eV']

    def add_v(arr, n_sp, Z_sp, kTe, I_lim, ser, k_out, j_out):
        if n_sp <= 0.0: return
        wl_nm, Aki, Ei, Ek, gi, gk = arr[:,0], arr[:,1], arr[:,2], arr[:,3], arr[:,4], arr[:,5]
        if include_dissolution:
            mg = (I_lim - dI) - Ek
            wd = np.where(mg > -0.5, 1.0 / (1.0 + np.exp(-np.clip(mg / 0.25, -50.0, 50.0))), 0.0)
            act = wd > 1e-6
            if not np.any(act): return
            wl_nm, Aki, Ei, Ek, gi, gk, wd = wl_nm[act], Aki[act], Ei[act], Ek[act], gi[act], gk[act], wd[act]
        else:
            wd = np.ones_like(wl_nm)
        wl0 = wl_nm * 1e-9
        wf, sh = ar_line_widths_vec_m(wl_nm, T, n_e, n_Ar0, ser)
        gam = 0.5 * wf; wlc = wl0 + sh
        nk = wd * n_sp * (gk / Z_sp) * np.exp(-Ek / kTe)
        ni = wd * n_sp * (gi / Z_sp) * np.exp(-Ei / kTe)
        jp = (1.0 / (4.0 * np.pi)) * nk * Aki * (H_P * C_0 / wl0)
        kp = (wl0**4 / (8.0 * np.pi * C_0)) * Aki * (gk / gi) * ni * np.maximum(1.0 - (gi*nk)/np.maximum(gk*ni, 1e-300), 1e-12)
        dl = lam[None, :] - wlc[:, None]
        phi = (gam[:, None] / np.pi) / (dl * dl + gam[:, None]**2)
        j_out += np.dot(jp, phi); k_out += np.dot(kp, phi)

    if not only_arII:
        add_v(AR_I_NIR_LINES, n_Ar0, Z0, kT1, NOBLE_PROPS['Ar']['I1'], 'ArI_4p', k1, j1)
        add_v(AR_I_VIS_LINES, n_Ar0, Z0, kT1, NOBLE_PROPS['Ar']['I1'], 'ArI_5p', k1, j1)
    add_v(AR_II_VIS_LINES, n_Arp, Z1, kT2, NOBLE_PROPS['Ar']['I2'] - dI, 'ArII_4p', k2, j2)
    return k1, j1, k2, j2

_AR_EOS_TBL = None
def get_ar_eos_tbl():
    global _AR_EOS_TBL
    if _AR_EOS_TBL is not None: return _AR_EOS_TBL
    M_Ar = NOBLE_PROPS['Ar']['M']; R_sp = R_U / M_Ar
    I1J = NOBLE_PROPS['Ar']['I1'] * EV; I2J = NOBLE_PROPS['Ar']['I2'] * EV
    T_g = np.concatenate([np.linspace(250., 5000., 16), np.linspace(5500., 22000., 28), np.linspace(24000., 100000., 25)])
    lr_g = np.linspace(-2.0, 3.2, 24)
    e_tab = np.zeros((len(T_g), len(lr_g))); z_tab = np.ones((len(T_g), len(lr_g)))
    for iR, lr in enumerate(lr_g):
        n_Ar = (10.0**lr) * N_A / M_Ar
        for iT, T in enumerate(T_g):
            a1 = a2 = 0.0
            if T >= 4500.0:
                s = solve_saha_mixture(T, np.array([n_Ar,0,0,0,0,0,0.]), 'Ar', 'SP', False)
                a1, a2 = s['n_Xp'] / n_Ar, s['n_X2p'] / n_Ar
            z = 1.0 + a1 + 2.0 * a2
            z_tab[iT, iR] = z
            e_tab[iT, iR] = 1.5 * z * R_sp * T + (a1 * I1J + a2 * (I1J + I2J)) * (N_A / M_Ar)
    _AR_EOS_TBL = dict(T_g=T_g, dT_g=np.diff(T_g), lr_g=lr_g, dlr_g=np.diff(lr_g),
                       e_tab=e_tab, z_tab=z_tab, R_sp=R_sp, b_sp=NOBLE_PROPS['Ar']['b']/M_Ar)
    return _AR_EOS_TBL

def _eval_ar_eos(e_arr, rho_arr):
    tbl = get_ar_eos_tbl(); R_sp, b_sp = tbl['R_sp'], tbl['b_sp']
    T_g, dT_g, lr_g, dlr_g = tbl['T_g'], tbl['dT_g'], tbl['lr_g'], tbl['dlr_g']
    e_tab, z_tab = tbl['e_tab'], tbl['z_tab']
    inv_1m = 1.0 / (1.0 - np.clip(rho_arr * b_sp, 0.0, 0.94))
    lr = np.clip(np.log10(np.maximum(rho_arr, 1e-6)), lr_g[0], lr_g[-1] - 1e-9)
    iR = np.clip(np.searchsorted(lr_g, lr, side='right') - 1, 0, len(lr_g) - 2)
    wR = (lr - lr_g[iR]) / dlr_g[iR]
    ec = (1.0 - wR[None, :]) * e_tab[:, iR] + wR[None, :] * e_tab[:, iR + 1]
    zc = (1.0 - wR[None, :]) * z_tab[:, iR] + wR[None, :] * z_tab[:, iR + 1]
    N = len(e_arr)
    cols = np.arange(N)
    k = np.clip(np.sum(ec <= e_arr[None, :], axis=0) - 1, 0, len(T_g) - 2)
    e0 = ec[k, cols]; e1 = ec[k + 1, cols]
    de = np.maximum(e1 - e0, 1e-12); wt = (e_arr - e0) / de
    dTk = dT_g[k]
    T = T_g[k] + wt * dTk
    z = zc[k, cols] + wt * (zc[k + 1, cols] - zc[k, cols])
    cv = np.maximum(de / dTk, 1.5 * R_sp)
    low = e_arr <= ec[0]
    if np.any(low):
        T[low] = np.maximum(e_arr[low] / (1.5 * R_sp), 100.0)
        z[low] = 1.0
        cv[low] = 1.5 * R_sp
    high = e_arr >= ec[-1]
    if np.any(high):
        deh = np.maximum((ec[-1, high] - ec[-2, high]) / dT_g[-1], 1.5 * R_sp)
        T[high] = T_g[-1] + (e_arr[high] - ec[-1, high]) / deh
        z[high] = zc[-1, high]
        cv[high] = deh
    P = z * rho_arr * R_sp * T * inv_1m
    cs = np.sqrt(np.maximum((1.0 + z * R_sp / cv) * P / np.maximum(rho_arr, 1e-12) * inv_1m, 100.0))
    return T, P, cs, cv

def _tridiag(a, b, c, d):
    al, bl, cl, dl = a.tolist(), b.tolist(), c.tolist(), d.tolist()
    n = len(dl); cp = [0.0] * n; dp = [0.0] * n
    b0 = bl[0]; cp[0] = cl[0] / b0; dp[0] = dl[0] / b0
    nm1 = n - 1
    for i in range(1, n):
        den = bl[i] - al[i] * cp[i - 1]
        if i < nm1: cp[i] = cl[i] / den
        dp[i] = (dl[i] - al[i] * dp[i - 1]) / den
    x = [0.0] * n; x[-1] = dp[-1]
    for i in range(n - 2, -1, -1): x[i] = dp[i] - cp[i] * x[i + 1]
    return np.array(x)

def solve_compressible_h2so4(R0, Pa, freq=28.0e3, T_inf=298.15, N_cells=48, save_dt_ns=0.75):
    """1D spherical Lagrangian compressible Navier-Stokes + Saha ionization EOS + Gilmore wall."""
    lprop = h2so4_85_liquid_props(); gp = NOBLE_PROPS['Ar']
    M_Ar = gp['M']; R_sp = R_U / M_Ar; b_sp = gp['b'] / M_Ar
    k300, k_exp = gp['k300'], gp['k_exp']
    P0 = P_ATM; omega = 2.0 * math.pi * freq; T_per = 1.0 / freq
    rho_l, mu_l, sigma_l, B_t, n_t = lprop['rho_l'], lprop['mu_l'], lprop['sigma'], lprop['B_tait'], lprop['n_tait']
    alpha_l = lprop['k_l'] / (rho_l * lprop['cp_l'])
    P_eq = P0 + 2.0 * sigma_l / R0
    m_tot = (P_eq * (4.0/3.0)*math.pi*R0**3 / (R_U * T_inf + P_eq * gp['b'])) * M_Ar

    def rhs1(t, y):
        R, Rd, T = max(y[0], 1e-9), y[1], max(y[2], 100.0)
        rho = m_tot / ((4.0/3.0)*math.pi*R**3); inv1 = 1.0 / max(1.0 - rho*b_sp, 1e-4)
        P = rho * R_sp * T * inv1; k_g = k300 * (T/300.0)**k_exp
        l_th = 1.0 / math.hypot(1.0 / math.sqrt(R*(k_g/(1.5*rho*R_sp))/math.hypot(Rd, 0.1)), math.pi/R)
        del_l = 1.0 / math.hypot(1.0 / math.sqrt(alpha_l*R/math.hypot(Rd, 1.0)), 2.0/R)
        Qw = -4.0*math.pi*R**2*(T - T_inf)/(l_th/k_g + del_l/lprop['k_l'])
        dT = (-P*4.0*math.pi*R**2*Rd + Qw)/(1.5*m_tot*R_sp)
        dP = P*(dT/T - 3.0*(Rd/R)*inv1)
        Ps = -Pa*math.sin(omega*t); dPs = -Pa*omega*math.cos(omega*t)
        Pb = P - 2.0*sigma_l/R - 4.0*mu_l*Rd/R; dPb = dP + (2.0*sigma_l*Rd + 4.0*mu_l*Rd**2)/(R**2)
        Pbe = max(Pb, -0.9*B_t); rhob = rho_l*((Pbe+B_t)/(P0+B_t))**(1.0/n_t)
        cb = math.sqrt(n_t*(Pbe+B_t)/rhob); Hb = (n_t/(n_t-1.0))*((Pbe+B_t)/rhob - (P0+B_t)/rho_l)
        M = Rd/cb
        return [Rd, ((1+M)*(Hb-Ps/rho_l) + (R/cb)*(dPb/rhob-dPs/rho_l) - 1.5*(1-M/3)*Rd**2)/max((1-M)*R+4*mu_l/(rhob*cb),1e-12), dT]

    def ev_ho(t, y): return (y[0] - 2.2*R0) if (y[1] < -1.0 and t > 0.1*T_per) else 1.0
    ev_ho.terminal = True; ev_ho.direction = -1
    s1 = solve_ivp(rhs1, (0.0, T_per), [R0, 0.0, T_inf], method='BDF', rtol=1e-8, atol=1e-11, max_step=0.25e-6, events=ev_ho)
    R_max_v = float(np.max(s1.y[0])); t_now = float(s1.t[-1])
    R_in, Rd_in, T_in = float(s1.y[0,-1]), float(s1.y[1,-1]), float(s1.y[2,-1])

    r_n = np.linspace(0.0, R_in, N_cells + 1); u_n = (r_n / R_in) * Rd_in
    V_c0 = (4.0/3.0)*math.pi*(r_n[1:]**3 - r_n[:-1]**3)
    m_c = (m_tot / ((4.0/3.0)*math.pi*R_in**3)) * V_c0; m_c *= m_tot / np.sum(m_c)
    m_n = np.zeros(N_cells + 1); m_n[1:N_cells] = 0.5 * (m_c[:-1] + m_c[1:])
    e_c = np.full(N_cells, 1.5 * R_sp * T_in)
    E0 = 0.5*float(np.dot(m_n[1:N_cells], u_n[1:N_cells]**2)) + float(np.dot(m_c, e_c))
    W_cum = 0.0; Q_cum = 0.0

    def forces(t, rn, un, ec, Pwp, dtp):
        Vc = (4.0/3.0)*math.pi*np.maximum(rn[1:]**3 - rn[:-1]**3, 1e-36)
        rhoc = m_c / Vc
        Tc, Pc, csc, cvc = _eval_ar_eos(ec, rhoc)
        duc = un[1:] - un[:-1]; dV = 4.0*math.pi*(rn[1:]**2*un[1:] - rn[:-1]**2*un[:-1])
        qc = np.where((dV < 0.0) & (duc < 0.0), 1.5*rhoc*(duc**2) + 0.15*rhoc*csc*np.abs(duc), 0.0)
        mug = 2.27e-5 * (Tc / 300.0)**0.72
        Pt = Pc + qc - (4.0/3.0) * mug * (dV / Vc)
        an = np.zeros(N_cells + 1)
        an[1:N_cells] = -4.0*math.pi*(rn[1:N_cells]**2)*(Pt[1:] - Pt[:-1]) / m_n[1:N_cells]
        R, Rd, Pw = rn[-1], un[-1], float(Pt[-1])
        dPw = (Pw - Pwp)/dtp if (dtp > 0.0 and Pwp is not None) else -5.0*Pc[-1]*Rd/max(R, 1e-12)
        Ps = -Pa*math.sin(omega*t); dPs = -Pa*omega*math.cos(omega*t)
        Pb = Pw - 2.0*sigma_l/R - 4.0*mu_l*Rd/R; dPb = dPw + (2.0*sigma_l*Rd + 4.0*mu_l*Rd**2)/(R**2)
        Pbe = max(Pb, -0.9*B_t); rhob = rho_l*((Pbe+B_t)/(P0+B_t))**(1.0/n_t)
        cb = math.sqrt(n_t*(Pbe+B_t)/rhob); Hb = (n_t/(n_t-1.0))*((Pbe+B_t)/rhob - (P0+B_t)/rho_l)
        M = Rd/cb
        an[-1] = ((1+M)*(Hb-Ps/rho_l) + (R/cb)*(dPb/rhob-dPs/rho_l) - 1.5*(1-M/3)*Rd**2)/max((1-M)*R+4*mu_l/(rhob*cb),1e-12)
        return an, -(Pt * dV) / m_c, Tc, Pc, csc, cvc, rhoc, Pw

    def cond_step(rn, un, ec, Tc, cvc, dt):
        kc = k300 * (Tc / 300.0)**k_exp; rm = 0.5*(rn[:-1] + rn[1:])
        kf = 2.0*kc[:-1]*kc[1:]/np.maximum(kc[:-1]+kc[1:], 1e-12)
        Gi = 4.0*math.pi*(rn[1:N_cells]**2)*kf/np.maximum(rm[1:]-rm[:-1], 1e-12)
        R, Rd = rn[-1], un[-1]
        del_l = 1.0/math.hypot(1.0/math.sqrt(alpha_l*R/math.hypot(Rd, 1.0)), 2.0/R)
        Gw = 4.0*math.pi*(R**2)/(max(R-rm[-1],1e-12)/max(kc[-1],1e-12) + del_l/lprop['k_l'])
        Cc = m_c * cvc; a = np.zeros(N_cells); b = Cc.copy(); c = np.zeros(N_cells); d = Cc * Tc
        b[:-1] += dt*Gi; c[:-1] = -dt*Gi; b[1:] += dt*Gi; a[1:] = -dt*Gi; b[-1] += dt*Gw; d[-1] += dt*Gw*T_inf
        Tn = _tridiag(a, b, c, d)
        Qi = -Gi*(Tn[1:] - Tn[:-1]); Qw = Gw*(Tn[-1] - T_inf)
        dE = np.zeros(N_cells); dE[:-1] -= dt*Qi; dE[1:] += dt*Qi; dE[-1] -= dt*Qw
        return ec + dE / m_c, Qw * dt

    snaps = []; passed = False; t_min_e = None; next_sv = None
    T_max_c = T_in; P_max_c = 0.0; P_max_w = 0.0; M_max = 0.0; Pwp = None; dtp = 0.0
    for _ in range(120000):
        a1, de1, T1, P1, cs1, cv1, rho1, Pw1 = forces(t_now, r_n, u_n, e_c, Pwp, dtp)
        dr = np.maximum(r_n[1:] - r_n[:-1], 1e-11)
        dt = min(0.25 * float(np.min(dr / np.maximum(cs1 + np.maximum(np.abs(u_n[:-1]), np.abs(u_n[1:])), 10.0))), 2.0e-9)
        mc = float(np.max(np.abs(u_n[1:]) / np.maximum(cs1, 1.0)))
        if mc > M_max: M_max = mc
        if T1[0] > T_max_c: T_max_c = float(T1[0])
        if P1[0] > P_max_c: P_max_c = float(P1[0])
        if P1[-1] > P_max_w: P_max_w = float(P1[-1])
        if (not passed) and u_n[-1] > 0.0 and r_n[-1] < 0.8 * R0:
            passed = True; t_min_e = t_now
        if r_n[-1] < 1.25 * R0 or np.max(T1) > 2500.0 or passed:
            if next_sv is None or t_now >= next_sv:
                snaps.append(dict(t=t_now, R=float(r_n[-1]), r_edges=r_n.copy(), T=T1.copy(),
                                  n_Ar=(rho1 * N_A / M_Ar).copy()))
                next_sv = t_now + (save_dt_ns*1e-9 if np.max(T1) > 4500.0 else 4.0*save_dt_ns*1e-9)
        if passed and (t_now - t_min_e) >= 35.0e-9:
            break
        rm = r_n + 0.5*dt*u_n; um = u_n + 0.5*dt*a1; em = np.maximum(e_c + 0.5*dt*de1, 1.5*R_sp*100.0)
        a2, de2, T2, _, _, cv2, _, Pw2 = forces(t_now + 0.5*dt, rm, um, em, Pw1, 0.5*dt)
        r_n = r_n + dt*um; u_n = u_n + dt*a2; e_c = np.maximum(e_c + dt*de2, 1.5*R_sp*100.0)
        W_cum += -Pw2 * 4.0*math.pi*(rm[-1]**2) * um[-1] * dt
        e_c, dQw = cond_step(r_n, u_n, e_c, T2, cv2, dt)
        Q_cum += dQw; Pwp = Pw1; dtp = dt; t_now += dt

    E1 = 0.5*float(np.dot(m_n[1:N_cells], u_n[1:N_cells]**2)) + float(np.dot(m_c, e_c))
    E_err = abs((E1 - E0) - (W_cum - Q_cum)) / max(abs(W_cum), abs(E1), 1e-18)
    m_err = abs(float(np.sum(m_c)) - m_tot) / m_tot
    R_min_v = float(min(s['R'] for s in snaps))
    return dict(R_max=R_max_v, R_min=R_min_v, T_max_core=T_max_c, P_max_core=P_max_c, P_max_wall=P_max_w,
                max_mach=M_max, mass_err=m_err, energy_err=E_err, snapshots=snaps)

LAM_H2SO4 = np.unique(np.concatenate([
    np.linspace(220e-9, 405e-9, 18), np.linspace(410e-9, 506e-9, 241),
    np.linspace(515e-9, 685e-9, 16), np.linspace(690e-9, 755e-9, 110),
    np.linspace(756e-9, 771e-9, 81), np.linspace(772e-9, 860e-9, 140),
]))
LAM_CONT_C = np.linspace(220e-9, 860e-9, 60)

def compute_h2so4_spectrum(snaps, freq=28.0e3, n_rays=20, T_exc_ArII_override=None):
    times = np.array([s['t'] for s in snaps]); Nt = len(times); Nlam = len(LAM_H2SO4)
    P_tot = np.zeros((Nt, Nlam)); P_co = np.zeros((Nt, Nlam)); P_c1 = np.zeros((Nt, Nlam))
    tau_max = np.zeros(Nlam)
    i_tp = int(np.argmax([float(s['T'][0]) for s in snaps]))
    nAr_core = float(snaps[i_tp]['n_Ar'][0])
    sa_pk = solve_saha_mixture(float(snaps[i_tp]['T'][0]), np.array([nAr_core,0,0,0,0,0,0.]), 'Ar', 'SP', False)
    ne_core = float(sa_pk['n_e'])
    for k, s in enumerate(snaps):
        T_sh = s['T']
        if np.max(T_sh) < 5000.0: continue
        r_ed = s['r_edges']; nAr_sh = s['n_Ar']; N = len(T_sh)
        jc = np.zeros((N, Nlam)); j1 = np.zeros((N, Nlam)); j2 = np.zeros((N, Nlam))
        kc = np.zeros((N, Nlam)); kc1 = np.zeros((N, Nlam)); kt = np.zeros((N, Nlam))
        jc_c = np.zeros((N, len(LAM_CONT_C))); kc_c = np.zeros((N, len(LAM_CONT_C)))
        for i in range(N):
            Ti = float(T_sh[i])
            if Ti < 4800.0: continue
            sa = solve_saha_mixture(Ti, np.array([float(nAr_sh[i]),0,0,0,0,0,0.]), 'Ar', 'SP', False)
            kp = compute_continuum_kappas(LAM_CONT_C, Ti, sa, 'Ar')
            kc_i_c = kp['ff_ion'] + kp['ff_neut'] + kp['fb_ion']
            kc_c[i] = kc_i_c; jc_c[i] = kc_i_c * planck_B_lambda(LAM_CONT_C, Ti)
            kc_i = np.interp(LAM_H2SO4, LAM_CONT_C, kc_i_c)
            kc[i] = kc_i; jc[i] = kc_i * planck_B_lambda(LAM_H2SO4, Ti)
            T2 = Ti if T_exc_ArII_override is None else max(Ti, T_exc_ArII_override)
            k1_i, j1_i, k2_i, j2_i = compute_ar_line_kappas(LAM_H2SO4, Ti, sa, Ti, T2, True)
            j1[i] = j1_i; j2[i] = j2_i; kc1[i] = kc_i + k1_i; kt[i] = kc_i + k1_i + k2_i
        rt = raytrace_sphere_nonlte(r_ed, {'t': jc + j1 + j2, '2': j2}, kt, LAM_H2SO4, n_rays=n_rays)
        P_tot[k] = rt['t']
        P_co[k] = np.interp(LAM_H2SO4, LAM_CONT_C, raytrace_sphere_nonlte(r_ed, {'c': jc_c}, kc_c, LAM_CONT_C, n_rays=n_rays)['c'])
        if np.max(j2) > 1e-10 * max(float(np.max(jc)), 1e-30):
            P_c1[k] = raytrace_sphere_nonlte(r_ed, {'1': jc + j1}, kc1, LAM_H2SO4, n_rays=n_rays)['1']
        else:
            P_c1[k] = rt['t'] - rt['2']
        tau_max = np.maximum(tau_max, 2.0 * np.dot(np.diff(r_ed), kc))

    St = freq * np.trapezoid(P_tot, times, axis=0) * 1e-9
    S0 = freq * np.trapezoid(P_co,  times, axis=0) * 1e-9
    S1 = freq * np.trapezoid(P_c1,  times, axis=0) * 1e-9
    mv = (LAM_H2SO4 >= 220e-9) & (LAM_H2SO4 <= 800e-9)
    Eph = H_P * C_0 / LAM_H2SO4
    Pt = np.trapezoid(P_tot[:, mv], LAM_H2SO4[mv], axis=1)
    N_ph = float(np.trapezoid(np.trapezoid(P_tot[:, mv]/Eph[None, mv], LAM_H2SO4[mv], axis=1), times))
    ym = float(np.max(Pt)); fwhm_ns = 0.0
    if ym > 0:
        ab = np.where(Pt >= 0.5*ym)[0]
        if len(ab) >= 2:
            iL, iR = ab[0], ab[-1]
            tL = times[iL] if iL == 0 else times[iL-1]+(0.5*ym-Pt[iL-1])/(Pt[iL]-Pt[iL-1])*(times[iL]-times[iL-1])
            tR = times[iR] if iR == len(times)-1 else times[iR]+(0.5*ym-Pt[iR])/(Pt[iR+1]-Pt[iR])*(times[iR+1]-times[iR])
            fwhm_ns = float((tR - tL)*1e9)
    def ec(sn, sd, lo, hi):
        m = (LAM_H2SO4 >= lo*1e-9) & (LAM_H2SO4 <= hi*1e-9)
        r = (sn[m] - sd[m]) / np.maximum(sd[m], 1e-30); ix = int(np.argmax(r))
        return float(r[ix]), float(LAM_H2SO4[m][ix]*1e9)
    c_nir, _ = ec(S1, S0, 690, 860); c_v1, _ = ec(S1, S0, 410, 453); c_v2, wl2 = ec(St, S1, 453, 505)
    m7 = (LAM_H2SO4 >= 756e-9) & (LAM_H2SO4 <= 771e-9); l7 = LAM_H2SO4[m7]*1e9; ex7 = S1[m7] - S0[m7]
    w763 = 0.0
    if np.max(ex7) > 0.05 * np.max(S0[m7]):
        hm = 0.5*np.max(ex7); ab7 = np.where(ex7 >= hm)[0]
        if len(ab7) >= 2:
            iL, iR = ab7[0], ab7[-1]
            wL = l7[iL] if iL == 0 else l7[iL-1]+(hm-ex7[iL-1])/(ex7[iL]-ex7[iL-1])*(l7[iL]-l7[iL-1])
            wR = l7[iR] if iR == len(l7)-1 else l7[iR]+(hm-ex7[iR])/(ex7[iR+1]-ex7[iR])*(l7[iR+1]-l7[iR])
            w763 = float(wR - wL)
    return dict(N_phot=N_ph, fwhm_ns=fwhm_ns, c_nir=c_nir, c_v1=c_v1, c_v2=c_v2, wl2=wl2,
                w763=w763, S450_pW=float(S0[np.argmin(np.abs(LAM_H2SO4-450e-9))]*1e12),
                tau300=float(tau_max[np.argmin(np.abs(LAM_H2SO4-300e-9))]), nAr_core=nAr_core, ne_core=ne_core)


# ==============================================================================
# 7. Parallel Worker Helpers (Picklable Top-Level Functions; Bit-Identical Physics)
# ==============================================================================
def fmt_f(r, show_o2=False):
    f = r['frac_phot']
    s = f"ffi={f['ff_ion']*100:4.1f}% ff0={f['ff_neut']*100:4.1f}% fbi={f['fb_ion']*100:4.1f}% H-={f['fb_Hm']*100:4.1f}% O-={f['fb_Om']*100:4.1f}% OH-={f['fb_OHm']*100:4.1f}%"
    if show_o2 or f.get('fb_O2m', 0.0) > 1e-4:
        s += f" O2-={f.get('fb_O2m', 0.0)*100:4.2f}%"
    return s

_SENS_LIST = [
    ("Baseline (SP, H-/O-/OH-)",  dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("No OH- (H-/O- only)",       dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=False, include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("No neg ions (#10096 lim)",  dict(ipl_model='SP',   include_neg_ions=False, include_OHminus=False, include_O2minus=False, scale_Hminus=0.0, scale_Ominus=0.0,  scale_OHminus=0.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("0.5x H-/O-/OH-",            dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=0.5, scale_Ominus=0.5,  scale_OHminus=0.5,  g_ff_heavy=1.2, use_biberman=True)),
    ("2.0x H-/O-/OH-",            dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=2.0, scale_Ominus=2.0,  scale_OHminus=2.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("O- -35% / +35% (low)",      dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=0.65, scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("O- -35% / +35% (high)",     dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.35, scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("OH- -35% / +35% (low)",     dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=0.65, g_ff_heavy=1.2, use_biberman=True)),
    ("OH- -35% / +35% (high)",    dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.35, g_ff_heavy=1.2, use_biberman=True)),
    ("+ O2- (0.448 eV, Burch58)", dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=True,  scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("IPL = none",                dict(ipl_model='none', include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("IPL = DH",                  dict(ipl_model='DH',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("IPL = EK",                  dict(ipl_model='EK',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=True)),
    ("Heavy-ion g_ff=2.5 (HF02)", dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=2.5, use_biberman=True)),
    ("Hydrogenic fb (xi=1)",      dict(ipl_model='SP',   include_neg_ions=True,  include_OHminus=True,  include_O2minus=False, scale_Hminus=1.0, scale_Ominus=1.0,  scale_OHminus=1.0,  g_ff_heavy=1.2, use_biberman=False)),
]

def _w_build_table(spec):
    if spec[0] == 'chem':
        _, ng, tv, ion = spec
        return spec, _get_chem_table(ng, tv, ion)
    return spec, get_ar_eos_tbl()

def _w_suite2_job(job):
    tag = job[0]
    if tag == 'ss1':
        h = solve_homobaric_bubble(4.5e-6, 1.2e5, 26.5e3, 298.0, 'Ar', 'water', N_shells=20, include_vapor=False, include_chem=False)
        return (tag, dict(R_max=h['R_max'], R_min=h['R_min'], T_max_core=h['T_max_core']))
    if tag == 'ss2':
        h = solve_homobaric_bubble(4.5e-6, 1.2e5, 26.5e3, 298.0, 'Ar', 'water', N_shells=20, include_vapor=True, include_chem=False)
        return (tag, dict(R_max=h['R_max'], R_min=h['R_min'], T_max_core=h['T_max_core'], X_v_trapped=h['X_v_trapped']))
    if tag == 'ss3':
        h = solve_homobaric_bubble(4.5e-6, 1.2e5, 26.5e3, 298.0, 'Ar', 'water', N_shells=20, include_vapor=True, include_chem=True, toegel_vdw='none', include_ion_eos=False)
        return (tag, dict(R_max=h['R_max'], R_min=h['R_min'], T_max_core=h['T_max_core']))
    if tag == 'N':
        Nsh = job[1]
        h_c = solve_homobaric_bubble(4.5e-6, 1.35*P_ATM, 26.5e3, 293.15, 'Ar', 'water', N_shells=Nsh, toegel_vdw='species_b')
        r_c = compute_bubble_radiation(h_c, ipl_model='SP', include_neg_ions=True)
        if Nsh == 20:
            r_ray64 = compute_bubble_radiation(h_c, n_rays=64)
            r_lam121 = compute_bubble_radiation(h_c, lam_m=np.linspace(200e-9, 800e-9, 121))
            r_no = compute_bubble_radiation(h_c, ipl_model='SP', include_neg_ions=False, include_OHminus=False)
            # Keep compact _cc cache for Suite 3 Ar 293 sensitivity, drop heavy _sc/_kc before IPC
            h_keep = {k: v for k, v in h_c.items() if not (isinstance(k, tuple) and k[0] in ('_sc', '_kc'))}
            return (tag, Nsh, h_keep, r_c, r_no, r_ray64, r_lam121)
        return (tag, Nsh, dict(T_max_core=h_c['T_max_core'], R_min=h_c['R_min']), r_c)
    if tag == 'rtol8':
        h_rt8 = solve_homobaric_bubble(4.5e-6, 1.35*P_ATM, 26.5e3, 293.15, 'Ar', 'water', N_shells=16, toegel_vdw='species_b', rtol=1e-8, atol=1e-11, strict_stage2_rtol=True)
        r_rt8 = compute_bubble_radiation(h_rt8)
        return (tag, r_rt8['N_phot'])
    if tag == 'rtol9':
        h_rt9 = solve_homobaric_bubble(4.5e-6, 1.35*P_ATM, 26.5e3, 293.15, 'Ar', 'water', N_shells=16, toegel_vdw='species_b', rtol=1e-9, atol=1e-12, strict_stage2_rtol=True)
        r_rt9 = compute_bubble_radiation(h_rt9)
        return (tag, r_rt9['N_phot'])
    if tag == 'fc':
        h_fc = solve_homobaric_bubble(4.5e-6, 1.35*P_ATM, 26.5e3, 293.15, 'Ar', 'water', N_shells=16, toegel_vdw='species_b', full_cycle_multishell=True)
        r_fc = compute_bubble_radiation(h_fc)
        return (tag, r_fc['N_phot'])
    raise ValueError(f"Unknown Suite 2 job: {job}")

def _w_suite3_canon(args):
    gas, Tinf, tv, do_sens, do_o2 = args
    h = solve_homobaric_bubble(4.5e-6, 1.35*P_ATM, 26.5e3, Tinf, gas, 'water', N_shells=20, toegel_vdw=tv)
    r = compute_bubble_radiation(h, ipl_model='SP', include_neg_ions=True, include_OHminus=True)
    r_no = compute_bubble_radiation(h, ipl_model='SP', include_neg_ions=False, include_OHminus=False)
    r_o2 = compute_bubble_radiation(h, ipl_model='SP', include_neg_ions=True, include_OHminus=True, include_O2minus=True) if do_o2 else None
    ip = int(np.argmax(h['T_ev'][:, 0]))
    f_pk = None
    if do_o2:
        nXi, nv0i = float(h['n_X_ev'][ip, 0]), float(h['n_v0_ev'][ip, 0])
        f_pk, _, _, _ = solve_water_chem_eq_TP(float(h['T_ev'][ip, 0]), float(h['P_ev'][ip]), nv0i/(nXi+nv0i), gas, tv)
    sens_res = [(lbl, compute_bubble_radiation(h, **kw)) for lbl, kw in _SENS_LIST] if do_sens else None
    return ((gas, Tinf, tv), dict(X_v_trapped=h['X_v_trapped'], T_max_core=h['T_max_core'], P_max=h['P_max'], f_pk=f_pk), r, r_no, r_o2, sens_res)

def _w_suite3_yuan06(args):
    tag, gas, Tinf, Pa_atm, tv, do_o2, do_noipl = args
    h = solve_homobaric_bubble(4.5e-6, Pa_atm*P_ATM, 26.5e3, Tinf, gas, 'water', N_shells=20, toegel_vdw=tv)
    r = compute_bubble_radiation(h, ipl_model='SP', include_neg_ions=True, include_OHminus=True)
    r_o2 = compute_bubble_radiation(h, ipl_model='SP', include_neg_ions=True, include_OHminus=True, include_O2minus=True) if do_o2 else None
    r_ni = compute_bubble_radiation(h, ipl_model='none', include_neg_ions=True, include_OHminus=True) if do_noipl else None
    ip = int(np.argmax(h['T_ev'][:, 0]))
    nXi, nv0i = float(h['n_X_ev'][ip, 0]), float(h['n_v0_ev'][ip, 0])
    f_pk, _, _, _ = solve_water_chem_eq_TP(float(h['T_ev'][ip, 0]), float(h['P_ev'][ip]), nv0i/(nXi+nv0i), gas, tv)
    return (tag, dict(X_v_trapped=h['X_v_trapped'], T_max_core=h['T_max_core'], P_max=h['P_max'], f_pk=f_pk), r, r_o2, r_ni)

def _w_suite3_sens_only(h):
    return [(lbl, compute_bubble_radiation(h, **kw)) for lbl, kw in _SENS_LIST]

def _w_suite3_kinetics(h_wa):
    t_k = h_wa['t_eval']; Tc_k = h_wa['T_ev'][:,0]; nX_k = h_wa['n_X_ev'][:,0]; nv0_k = h_wa['n_v0_ev'][:,0]
    def rhs_kin(ts, f):
        Ti = float(np.interp(ts, t_k, Tc_k))
        if Ti < 1200.0: return np.zeros(6)
        nXi = float(np.interp(ts, t_k, nX_k)); nv0i = float(np.interp(ts, t_k, nv0_k))
        cv0 = nv0i / N_A; csp = np.maximum(f, 0.0) * cv0; cM = nXi/N_A + float(np.sum(csp))
        kf1 = 1e-6*3.5e16*math.exp(-52900/Ti); kf2 = 1e-6*2.2e14*math.exp(-48300/Ti)
        kf3 = 1e-6*1.8e18*(Ti**-1)*math.exp(-59380/Ti); kf4 = 1e-6*8.5e18*(Ti**-1)*math.exp(-50830/Ti)
        kf5 = 1e-6*2.0e14*math.exp(-8450/Ti); kf6 = 1e-6*5.1e4*(Ti**2.67)*math.exp(-3160/Ti)
        kf7 = 1e-6*2.2e8*(Ti**1.51)*math.exp(-1726/Ti); kf8 = 1e-6*1.5e9*(Ti**1.14)*math.exp(-50/Ti)
        m0 = species_mu0_over_RT(Ti)[1:]
        Kc1 = math.exp(m0[0]-m0[2]-m0[1])/N_A; Kc2 = math.exp(m0[4]-2*m0[2])/N_A
        Kc3 = math.exp(m0[5]-2*m0[3])/N_A;     Kc4 = math.exp(m0[1]-m0[3]-m0[2])/N_A
        Kc5 = math.exp(m0[2]+m0[5]-m0[1]-m0[3]); Kc6 = math.exp(m0[3]+m0[4]-m0[1]-m0[2])
        Kc7 = math.exp(m0[1]+m0[4]-m0[0]-m0[2]); Kc8 = math.exp(2*m0[1]-m0[0]-m0[3])
        cH2O, cOH, cH, cO, cH2, cO2 = csp
        r1 = kf1*cM*(cH2O-cH*cOH/Kc1); r2 = kf2*cM*(cH2-cH*cH/Kc2)
        r3 = kf3*cM*(cO2-cO*cO/Kc3);   r4 = kf4*cM*(cOH-cO*cH/Kc4)
        r5 = kf5*(cH*cO2-cOH*cO/Kc5);  r6 = kf6*(cO*cH2-cOH*cH/Kc6)
        r7 = kf7*(cOH*cH2-cH2O*cH/Kc7);r8 = kf8*(cOH*cOH-cH2O*cO/Kc8)
        return np.array([-r1+r7+r8, r1-r4+r5+r6-r7-2*r8, r1+2*r2+r4-r5+r6+r7, 2*r3+r4+r5-r6+r8, -r2-r6-r7, -r3-r5])/cv0
    sol_k = solve_ivp(rhs_kin, (t_k[0], t_k[-1]), [1,0,0,0,0,0.], method='BDF', t_eval=t_k, rtol=1e-7, atol=1e-10)
    ip_wa = int(np.argmax(Tc_k))
    f_kin = np.maximum(sol_k.y[:, ip_wa], 0.0)
    f_eqc = solve_water_chem_eq_conc(float(Tc_k[ip_wa]), float(nX_k[ip_wa]), float(nv0_k[ip_wa]))[1:] / nv0_k[ip_wa]
    kin_lag = float(np.max(np.abs(f_kin - f_eqc)))
    return float(Tc_k[ip_wa]), f_eqc, f_kin, kin_lag

def _w_suite4_case(args):
    tag, R0, Pa, freq, T_inf, gas, tv, lam_m = args
    h = solve_homobaric_bubble(R0, Pa, freq, T_inf, gas, 'water', N_shells=20, toegel_vdw=tv)
    r = compute_bubble_radiation(h, lam_m=lam_m, ipl_model='SP', include_neg_ions=True, include_OHminus=True)
    return (tag, dict(R0=h['R0'], R_max=h['R_max'], R_min=h['R_min'],
                      T_max_core=h['T_max_core'], X_v_trapped=h['X_v_trapped']), r)

def _w_suite5_cns(args):
    lbl, R0_u, Pa_b, Nc, keep_snaps = args
    res = solve_compressible_h2so4(R0_u*1e-6, Pa_b*BAR, 28.0e3, 298.15, N_cells=Nc, save_dt_ns=1.0)
    sp = compute_h2so4_spectrum(res['snapshots'], 28.0e3)
    if not keep_snaps:
        res = {k: v for k, v in res.items() if k != 'snapshots'}
    return (lbl, res, sp)

def _w_suite5_hopkins(args):
    lbl, R0_u, Pa_a, lam_m, use_ion = args
    if use_ion:
        hx = solve_homobaric_bubble(R0_u*1e-6, Pa_a*P_ATM, 37.8e3, 298.15, 'Xe', 'h2so4_85', N_shells=24,
                                    include_vapor=True, include_chem=True, toegel_vdw='species_b', include_ion_eos=True)
    else:
        hx = solve_homobaric_bubble(R0_u*1e-6, Pa_a*P_ATM, 37.8e3, 298.15, 'Xe', 'h2so4_85', N_shells=24,
                                    include_vapor=False, include_chem=False)
    rx = compute_bubble_radiation(hx, lam_m=lam_m, ipl_model='SP', include_neg_ions=False)
    return (lbl, dict(R_max=hx['R_max'], R0=hx['R0'], R_min=hx['R_min'], T_max_core=hx['T_max_core'],
                      X_v_trapped=hx['X_v_trapped']), rx)

def _w_suite5_lte_zone(args):
    T_c, f_R_list, R_ct, T_shv, P_shv, sa_sh = args
    nAr_c = P_shv / (K_B * T_c * 1.5)
    for _ in range(4):
        sa_c = solve_saha_mixture(T_c, np.array([nAr_c,0,0,0,0,0,0.]), 'Ar', 'SP', False)
        nAr_c = P_shv / ((1.0 + sa_c['n_e']/max(nAr_c,1.0))*K_B*T_c + P_shv*NOBLE_PROPS['Ar']['b']/N_A)
    sa_c = solve_saha_mixture(T_c, np.array([nAr_c,0,0,0,0,0,0.]), 'Ar', 'SP', False)
    jc = np.zeros((2, len(LAM_H2SO4))); j1 = np.zeros_like(jc); j2 = np.zeros_like(jc)
    k0 = np.zeros_like(jc); k1 = np.zeros_like(jc); kt = np.zeros_like(jc)
    for idx, (Ti, sa) in enumerate([(T_c, sa_c), (T_shv, sa_sh)]):
        kp = compute_continuum_kappas(LAM_CONT_C, Ti, sa, 'Ar')
        kc = np.interp(LAM_H2SO4, LAM_CONT_C, kp['ff_ion'] + kp['ff_neut'] + kp['fb_ion'])
        k1i, j1i, k2i, j2i = compute_ar_line_kappas(LAM_H2SO4, Ti, sa, include_dissolution=True)
        jc[idx] = kc * planck_B_lambda(LAM_H2SO4, Ti); j1[idx] = j1i; j2[idx] = j2i
        k0[idx] = kc; k1[idx] = kc + k1i; kt[idx] = kc + k1i + k2i
    mN = (LAM_H2SO4>=690e-9)&(LAM_H2SO4<=860e-9); m1 = (LAM_H2SO4>=410e-9)&(LAM_H2SO4<=453e-9); m2 = (LAM_H2SO4>=453e-9)&(LAM_H2SO4<=505e-9)
    i300 = int(np.argmin(np.abs(LAM_H2SO4-300e-9))); i500 = int(np.argmin(np.abs(LAM_H2SO4-500e-9)))
    rows = []
    for f_R in f_R_list:
        r_ed = np.array([0.0, f_R * R_ct, R_ct])
        u_sp = f_R * f_R
        St = raytrace_sphere_nonlte(r_ed, {'t': jc+j1+j2}, kt, LAM_H2SO4, n_rays=16, u_split=u_sp)['t']
        S1 = raytrace_sphere_nonlte(r_ed, {'1': jc+j1},    k1, LAM_H2SO4, n_rays=16, u_split=u_sp)['1']
        S0 = raytrace_sphere_nonlte(r_ed, {'0': jc},       k0, LAM_H2SO4, n_rays=16, u_split=u_sp)['0']
        cn = float(np.max((S1[mN]-S0[mN])/S0[mN])); c1 = float(np.max((S1[m1]-S0[m1])/S0[m1])); c2 = float(np.max((St[m2]-S1[m2])/S1[m2]))
        slp = float(S0[i300]/S0[i500])
        rows.append((f_R, T_c, cn, c1, c2, slp))
    return rows


def main():
    global _AR_EOS_TBL
    n_workers = min(8, os.cpu_count() or 1)
    mp_ctx = mp.get_context('fork') if 'fork' in mp.get_all_start_methods() else mp.get_context()

    # ==========================================================================
    # SUITE 1: Analytical Identities, Literature Opacities & Thermodynamics
    # ==========================================================================
    print("=" * 100)
    print("SUITE 1: ANALYTICAL IDENTITIES, WISHART/JOHN OPACITIES, RAY-TRACER & MAXWELL CHECK")
    print("=" * 100)

    # 1A. Wishart (1979) Table 1 H- photodetachment (7 exact published wavelengths, 200-1200 nm)
    wishart_wl = np.array([200., 300., 400., 500., 600., 850., 1200.]) * 1e-9
    wishart_Mb = np.array([9.453, 16.19, 23.02, 29.23, 34.32, 40.01, 28.87])
    err_wish = float(np.max(np.abs(sigma_pd_Hminus(wishart_wl)*1e22 - wishart_Mb) / wishart_Mb))
    print(f"  [1A] Wishart (1979) H- sigma_pd (7 wavelengths, 200-1200 nm): max rel err = {err_wish*100:.3f}%")
    assert err_wish < 0.006, f"Wishart H- error too large: {err_wish}"

    # 1B. Bell & Berrington (1987, J. Phys. B 20, 801) Table 1 H- ff [1e-26 cm^4/dyne] & John (1988) Eq. (6) + Sec. 4 check,
    #     plus Dalgarno & Lane (1966, ApJ 145, 623) Eq. (20) He- ff benchmark.
    bb_lam_um = np.array([0.2278, 0.3038, 0.3645, 0.5063, 0.7595, 0.9113, 1.8227])
    bb_refs = [
        (10080.0, np.array([0.0228, 0.0364, 0.0520, 0.0965, 0.208, 0.293, 1.11])),
        (5040.0,  np.array([0.0499, 0.0789, 0.108,  0.195,  0.409, 0.576, 2.17])),
        (2520.0,  np.array([0.110,  0.169,  0.225,  0.390,  0.774, 1.06,  3.80])),
    ]
    max_bb_err = 0.0
    for T_j, ref_j in bb_refs:
        k_ff_1e26 = (1e3 * kappa_Hminus_ff_john1988(bb_lam_um * 1e-6, T_j, 1.0, 1.0) / (K_B * T_j)) / 1e-26
        max_bb_err = max(max_bb_err, float(np.max(np.abs(k_ff_1e26 - ref_j) / ref_j)))
    # Check John (1988) Sec. 4 (p. 191) ff/(bf+ff) ratios at 0.90 um: 34% (10080 K), 6% (5040 K), <1% (2520 K)
    ff_shares = []
    for T_j in (10080.0, 5040.0, 2520.0):
        lam_j = np.array([0.90e-6])
        lam_th = math.sqrt(H_P**2 / (2.0 * math.pi * M_E * K_B * T_j))
        EA_john = H_P * C_0 / 1.6419e-6
        k_bf_cgs = float(1e3 * (0.25 * lam_th**3 / (K_B * T_j)) * math.exp(EA_john/(K_B*T_j)) * sigma_pd_Hminus(lam_j)[0] * (-math.expm1(-H_P*C_0/(lam_j[0]*K_B*T_j))))
        k_ff_cgs = float(1e3 * kappa_Hminus_ff_john1988(lam_j, T_j, 1.0, 1.0)[0] / (K_B * T_j))
        ff_shares.append(100.0 * k_ff_cgs / (k_bf_cgs + k_ff_cgs))
    # Check Kas'yanov-Starostin He- ff vs Dalgarno & Lane (1966) Eq. (20) at T=6300 K, a=1.50 (lam=1.523 um): 2.804e-27 cm^4/dyne
    k_he_dl = float(1e3 * kappa_ff0_kasyanov_starostin(np.array([1.52275e-6]), 6300.0, 1.0, 1.0, 'He')[0] / (K_B * 6300.0))
    err_he_dl = abs(k_he_dl / 2.8043e-27 - 1.0)
    print(f"  [1B] Bell & Berrington (1987) / John (1988) Eq.6 H- ff (2520-10080 K, 0.23-1.82 um): max rel err = {max_bb_err*100:.3f}% | "
          f"John Sec.4 ff/(bf+ff)@0.9um = {ff_shares[0]:.1f}%/{ff_shares[1]:.1f}%/{ff_shares[2]:.2f}% (34%/6%/<1%) | KS He vs DL66 = {err_he_dl*100:.2f}%")
    assert max_bb_err < 0.006 and abs(ff_shares[0] - 34.0) < 1.0 and abs(ff_shares[1] - 6.0) < 0.5 and ff_shares[2] < 1.0 and err_he_dl < 0.06

    # 1B+. Absolute O-, OH- (Hlavenka et al. JCP 130, 061105, 2009) & O2- (Burch, Smith & Branscomb PR 112, 171, 1958) cross-section checks
    s_O_662  = float(sigma_pd_Ominus(662e-9)) * 1e22
    s_O_532  = float(sigma_pd_Ominus(532e-9)) * 1e22
    s_OH_662 = float(sigma_pd_OHminus(662e-9)) * 1e22
    s_OH_632 = float(sigma_pd_OHminus(632e-9)) * 1e22
    s_O2_3eV = float(sigma_pd_O2minus(H_P * C_0 / (3.0 * EV))) * 1e22
    print(f"  [1B+] Hlavenka (2009) O-(662/532nm)={s_O_662:.2f}/{s_O_532:.2f} Mb (meas 5.9+-0.2/6.3+-0.2), "
          f"OH-(662/632nm)={s_OH_662:.2f}/{s_OH_632:.2f} Mb (meas 8.5+-0.3/8.1+-0.7); Burch (1958) O2-(3.0eV)={s_O2_3eV:.2f} Mb (meas 2.4)")
    assert abs(s_O_662 - 5.9) < 0.25 and abs(s_O_532 - 6.3) < 0.25
    assert abs(s_OH_662 - 8.5) < 0.35 and abs(s_OH_632 - 8.1) < 0.70
    assert abs(s_O2_3eV - 2.4) < 0.05

    # 1C. Exact Saha-Kirchhoff Detailed Balance for H-, O-, OH-, O2- & Charge Neutrality
    T_db = 10000.0; n_db = np.array([1e28, 1e27, 1e27, 2e27, 1e27, 0.0, 5e26])
    s_db = solve_saha_mixture(T_db, n_db, 'Ar', 'SP', True, True, True)
    lt = math.sqrt(H_P**2 / (2.0 * math.pi * M_E * K_B * T_db))
    err_Hm  = abs(s_db['n_Hm']  / (s_db['n_e']*s_db['n_H0']*0.25*lt**3*math.exp(0.754195*EV/(K_B*T_db))) - 1.0)
    err_Om  = abs(s_db['n_Om']  / (s_db['n_e']*s_db['n_O0']*(_Z_O_minus(T_db)/(2*_Z_O_neutral(T_db)))*lt**3*math.exp(1.461113*EV/(K_B*T_db))) - 1.0)
    err_OHm = abs(s_db['n_OHm'] / (s_db['n_e']*s_db['n_OH0']*(1.0/(2*_Z_OH_neutral(T_db)))*lt**3*math.exp(1.8277*EV/(K_B*T_db))) - 1.0)
    err_O2m = abs(s_db['n_O2m'] / (s_db['n_e']*s_db['n_O20']*(0.5*_Z_O2_minus_over_O2(T_db))*lt**3*math.exp(0.448*EV/(K_B*T_db))) - 1.0)
    err_q = abs((s_db['n_e'] + s_db['n_Hm'] + s_db['n_Om'] + s_db['n_OHm'] + s_db['n_O2m']) / (s_db['n_Xp']+2*s_db['n_X2p']+s_db['n_Hp']+s_db['n_Op']+s_db['n_OHp']+s_db['n_H2Op']+s_db['n_O2p']) - 1.0)
    print(f"  [1C] Exact Saha-Kirchhoff balance: H-={err_Hm:.1e}, O-={err_Om:.1e}, OH-={err_OHm:.1e}, O2-={err_O2m:.1e}, charge={err_q:.1e}")
    assert max(err_Hm, err_Om, err_OHm, err_O2m) < 1e-12 and err_q < 1e-7

    # 1D. Analytical Ray-Tracer Check vs Brenner RMP 2002 Eq. (68) (tau = 1e-4 .. 30)
    R_t = 1e-6; lam_t = np.array([250e-9, 450e-9, 700e-9]); B_t = planck_B_lambda(lam_t, 12000.0)
    max_rt_err = 0.0; max_sp_err = 0.0
    for tau in [1e-4, 0.1, 1.0, 5.0, 30.0]:
        kap = tau / (2.0 * R_t)
        rt = raytrace_sphere(np.linspace(0, R_t, 33), np.full(32, 12000.0),
                             {'a': np.full((32, 3), 0.35*kap), 'b': np.full((32, 3), 0.65*kap)}, lam_t, n_rays=32)
        kR = 0.5 * tau
        P_ex = 4.0 * math.pi**2 * R_t**2 * B_t * (1.0 + math.exp(-2*kR)/kR + math.expm1(-2*kR)/(2*kR**2))
        max_rt_err = max(max_rt_err, float(np.max(np.abs(rt['total'] - P_ex) / P_ex)))
        max_sp_err = max(max_sp_err, float(np.max(np.abs(rt['a']/rt['total'] - 0.35))))
    print(f"  [1D] Ray-tracer vs Brenner RMP 2002 Eq. (68) (tau=1e-4..30): max rel err = {max_rt_err:.2e}, split err = {max_sp_err:.2e}")
    assert max_rt_err < 1e-4 and max_sp_err < 1e-14
    # Verify piecewise u_split ray-tracer on a small core (f_R = 0.03) with optically thin core+shell
    f_tc = 0.03; r_2z = np.array([0.0, f_tc*R_t, R_t])
    j_2z = np.array([[1e12, 1e12, 1e12], [1e6, 1e6, 1e6]]); k_2z = np.full((2, 3), 1e-8)
    rt_2z = raytrace_sphere_nonlte(r_2z, {'t': j_2z}, k_2z, lam_t, n_rays=16, u_split=f_tc*f_tc)['t']
    P_2z_ex = 4.0 * math.pi * ((4.0/3.0)*math.pi*(f_tc*R_t)**3 * j_2z[0] + (4.0/3.0)*math.pi*(R_t**3 - (f_tc*R_t)**3) * j_2z[1])
    err_2z = float(np.max(np.abs(rt_2z - P_2z_ex) / P_2z_ex))
    print(f"  [1D+] Piecewise two-zone ray-tracer (f_R=0.03 thin limit): max rel err = {err_2z:.2e}")
    assert err_2z < 1e-4

    # 1E. Exact Maxwell Thermodynamic Identity for (T, P) species_b & mean_b Chemistry
    for tv in ['species_b', 'mean_b']:
        T0, P0_m, Xv0 = 7500.0, 3.0e9, 0.25
        bv = B_WATER_SP.copy(); bv[0] = NOBLE_PROPS['Ar']['b']
        bav = (1-Xv0)*bv[0] + Xv0*bv[1]; rX = (1-Xv0)/Xv0
        def HV(T_, P_):
            _, m_, be_, uv_ = solve_water_chem_eq_TP(T_, P_, Xv0, 'Ar', tv)
            bt = (rX + m_)*bav if tv == 'mean_b' else (rX*bv[0] + be_)
            V = bt + (rX + m_)*R_U*T_/P_; U = 1.5*rX*R_U*T_ + uv_
            return U + P_*V, V
        dT, dP = 1e-3*T0, 1e-4*P0_m
        H0, V0 = HV(T0, P0_m)
        lhs = (HV(T0, P0_m+dP)[0] - HV(T0, P0_m-dP)[0])/(2*dP) - V0
        rhs = -T0 * (HV(T0+dT, P0_m)[1] - HV(T0-dT, P0_m)[1])/(2*dT)
        merr = abs(lhs - rhs) / abs(rhs)
        print(f"  [1E] Maxwell identity ({tv:9s}): rel err = {merr*100:.3f}%")
        assert merr < 0.005

    # 1F. Flannigan PRL 2006 Ar I 763.51 nm Broadening Calibration & NIST Kirchhoff Check
    wf763, _ = ar_line_widths_vec_m(np.array([763.5106]), 10000.0, 3.8e23, 1.0e27, 'ArI_4p')
    w_lor_nm = float((wf763[0] - 0.17e-9) * 1e9)
    s_ar = solve_saha_mixture(12000.0, np.array([1.2e27,0,0,0,0,0,0.]), 'Ar', 'SP', False)
    k1_t, j1_t, k2_t, j2_t = compute_ar_line_kappas(np.array([763.5106e-9, 487.9864e-9]), 12000.0, s_ar)
    r_k1 = float(j1_t[0] / (k1_t[0] * planck_B_lambda(763.5106e-9, 12000.0)))
    r_k2 = float(j2_t[1] / (k2_t[1] * planck_B_lambda(487.9864e-9, 12000.0)))
    print(f"  [1F] Ar I 763.51 nm Lorentzian FWHM = {w_lor_nm:.3f} nm (Flannigan PRL06: 0.94 nm); Kirchhoff ArI={r_k1:.4f}, ArII={r_k2:.4f}")
    assert abs(w_lor_nm - 0.94) < 0.03 and abs(r_k1 - 1.0) < 0.01 and abs(r_k2 - 1.0) < 0.01

    # Pre-build all 8 chemistry spline tables + Ar Saha EOS table in parallel so forked workers share them copy-on-write
    table_specs = [
        ('chem', 'Ar', 'species_b', True),
        ('chem', 'Ar', 'mean_b',    True),
        ('chem', 'Ar', 'none',      True),
        ('chem', 'Ar', 'none',      False),
        ('chem', 'He', 'species_b', True),
        ('chem', 'He', 'mean_b',    True),
        ('chem', 'Xe', 'species_b', True),
        ('chem', 'Xe', 'mean_b',    True),
        ('ar_eos',),
    ]
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pre_pool:
        for spec, tbl in pre_pool.map(_w_build_table, table_specs):
            if spec[0] == 'chem':
                _CHEM_TABLES[(spec[1], spec[2], bool(spec[3]))] = tbl
            else:
                _AR_EOS_TBL = tbl

    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as pool:
        # ======================================================================
        # SUITE 2: Storey-Szeri Benchmark & <1% Spatial / Temporal / Ray Convergence
        # ======================================================================
        print("\n" + "=" * 100)
        print("SUITE 2: STOREY-SZERI BENCHMARK & VERIFIED <1% SPATIAL / TEMPORAL / ANGULAR CONVERGENCE")
        print("=" * 100)

        # Longest-processing-time-first dispatch across all 10 independent Suite 2 runs
        s2_jobs = [('N', 64), ('N', 48), ('fc',), ('rtol9',), ('rtol8',), ('N', 20), ('N', 16), ('ss3',), ('ss2',), ('ss1',)]
        s2_out = {}
        for item in pool.map(_w_suite2_job, s2_jobs):
            if item[0] == 'N':
                s2_out[('N', item[1])] = item[2:]
            else:
                s2_out[item[0]] = item[1]

        h_ss1, h_ss2, h_ss3 = s2_out['ss1'], s2_out['ss2'], s2_out['ss3']
        print(f"  Storey-Szeri Case I  (pure Ar)  : Rmax={h_ss1['R_max']*1e6:5.2f} Rmin={h_ss1['R_min']*1e6:.3f} um Tcore={h_ss1['T_max_core']:6.0f} K (Yuan05: 25.4/0.88, 17900 K; SS00: 28.0/0.80, 20900 K)")
        print(f"  Storey-Szeri Case II (vap,nch)  : Rmax={h_ss2['R_max']*1e6:5.2f} Rmin={h_ss2['R_min']*1e6:.3f} um Tcore={h_ss2['T_max_core']:6.0f} K Xv={h_ss2['X_v_trapped']*100:.1f}% (Yuan05: 28.7/0.76, 7.7%; SS00: 31.3/0.70, 14%)")
        print(f"  Storey-Szeri Case III(vap+chem) : Rmax={h_ss3['R_max']*1e6:5.2f} Rmin={h_ss3['R_min']*1e6:.3f} um Tcore={h_ss3['T_max_core']:6.0f} K (Yuan05: 28.9/0.70, 8900 K; SS00: 31.7/0.65, 7000 K)")
        assert abs(h_ss2['R_max']*1e6 - 28.7) < 0.3 and abs(h_ss2['R_min']*1e6 - 0.76) < 0.04

        conv_N = {}
        for Nsh in [16, 20, 48, 64]:
            h_c, r_c = s2_out[('N', Nsh)][0], s2_out[('N', Nsh)][1]
            conv_N[Nsh] = (h_c, r_c)
            f = r_c['frac_phot']
            print(f"  Spatial N={Nsh:2d} | Tcore={h_c['T_max_core']:7.2f} K Rmin={h_c['R_min']*1e6:.4f} um | "
                  f"Nphot={r_c['N_phot']:.4e} FWHM={r_c['fwhm_ps']:5.2f} ps | H-={f['fb_Hm']*100:4.1f}% O-={f['fb_Om']*100:4.1f}% OH-={f['fb_OHm']*100:4.1f}%")
        dN_48_64 = abs(conv_N[64][1]['N_phot'] / conv_N[48][1]['N_phot'] - 1.0)
        dT_48_64 = abs(conv_N[64][0]['T_max_core'] / conv_N[48][0]['T_max_core'] - 1.0)
        dT_20_64 = abs(conv_N[20][0]['T_max_core'] / conv_N[64][0]['T_max_core'] - 1.0)
        print(f"  -> Shell convergence N=48->64: |dN|={dN_48_64*100:.2f}% (<1%!), |dT|={dT_48_64*100:.3f}% (N=20 vs 64: |dT|={dT_20_64*100:.2f}%)")
        assert dN_48_64 < 0.01 and dT_48_64 < 0.002

        _, _, r_no_ar293, r_ray64, r_lam121 = s2_out[('N', 20)]
        dN_rt = abs(s2_out['rtol8'] / conv_N[16][1]['N_phot'] - 1.0)
        dN_rt9 = abs(s2_out['rtol9'] / s2_out['rtol8'] - 1.0)
        dN_fc = abs(conv_N[16][1]['N_phot'] / s2_out['fc'] - 1.0)
        dN_ray = abs(r_ray64['N_phot'] / conv_N[20][1]['N_phot'] - 1.0)
        dN_lam = abs(r_lam121['N_phot'] / conv_N[20][1]['N_phot'] - 1.0)
        print(f"  -> Temporal rtol=1e-7->1e-8: |dN|={dN_rt*100:.4f}% (1e-8->1e-9: {dN_rt9*100:.4f}%) | 2-stage vs full-cycle: {dN_fc*100:.2f}% | "
              f"n_rays 32->64: {dN_ray*100:.4f}% | Nlam 49->121: {dN_lam*100:.4f}%  [t={time.time()-T_GLOBAL_START:.1f}s]")
        assert dN_rt < 0.002 and dN_rt9 < 0.001 and dN_fc < 0.01 and dN_ray < 0.006 and dN_lam < 0.002

        # ======================================================================
        # SUITE 3: Water SBSL Channel Dominance, Excluded-Volume EOS, Sensitivity & Kinetics
        # ======================================================================
        print("\n" + "=" * 100)
        print("SUITE 3: WATER SBSL (R0=4.5 um, Pa=1.35 atm, 26.5 kHz, N=20, ION-ENTHALPY EOS, OH- IN BASELINE)")
        print("         Channel dominance across He/Ar/Xe, 293/278 K, chemistry EOS, sensitivity, kinetics & Yu An (2006) tests")
        print("=" * 100)

        canon_order = [
            ('He',293.15,'species_b'), ('He',293.15,'mean_b'), ('He',278.15,'species_b'),
            ('Ar',293.15,'species_b'), ('Ar',293.15,'none'), ('Ar',293.15,'mean_b'),
            ('Ar',278.15,'species_b'), ('Ar',278.15,'mean_b'),
            ('Xe',293.15,'species_b'), ('Xe',293.15,'mean_b'), ('Xe',278.15,'species_b'),
        ]
        sens_keys = [('Ar', 293.15, 'species_b'), ('Ar', 278.15, 'species_b'), ('He', 293.15, 'species_b'), ('Xe', 293.15, 'species_b')]

        # Submit heavy integrated canonical+sensitivity tasks FIRST, plus Ar293 sensitivity, kinetics & Yu An (2006) comparison runs concurrently
        s3_canon_tasks = [
            ('Ar', 278.15, 'species_b', True,  False),
            ('He', 293.15, 'species_b', True,  False),
            ('Xe', 293.15, 'species_b', True,  False),
            ('He', 293.15, 'mean_b',    False, False),
            ('He', 278.15, 'species_b', False, False),
            ('Ar', 293.15, 'none',      False, True),
            ('Ar', 293.15, 'mean_b',    False, True),
            ('Ar', 278.15, 'mean_b',    False, False),
            ('Xe', 293.15, 'mean_b',    False, False),
            ('Xe', 278.15, 'species_b', False, False),
        ]
        s3_yuan_tasks = [
            ('Ar 34C 1.35atm species_b', 'Ar', 307.15, 1.35, 'species_b', True,  False),
            ('Ar 34C 1.35atm none',      'Ar', 307.15, 1.35, 'none',      True,  False),
            ('Ar  0C 1.35atm species_b', 'Ar', 273.15, 1.35, 'species_b', False, True),
            ('Ar  0C 1.20atm species_b', 'Ar', 273.15, 1.20, 'species_b', False, True),
            ('Ar  5C 1.20atm species_b', 'Ar', 278.15, 1.20, 'species_b', False, True),
            ('He  0C 1.35atm species_b', 'He', 273.15, 1.35, 'species_b', False, True),
            ('Xe  0C 1.35atm species_b', 'Xe', 273.15, 1.35, 'species_b', False, True),
        ]
        f_ar293_sens = pool.submit(_w_suite3_sens_only, conv_N[20][0])
        f_ar293_kin  = pool.submit(_w_suite3_kinetics, conv_N[20][0])
        f_s3_canon   = [pool.submit(_w_suite3_canon, t) for t in s3_canon_tasks]
        f_s3_yuan    = [pool.submit(_w_suite3_yuan06, t) for t in s3_yuan_tasks]

        h_ar293 = conv_N[20][0]
        ip293 = int(np.argmax(h_ar293['T_ev'][:, 0]))
        nX293, nv293 = float(h_ar293['n_X_ev'][ip293, 0]), float(h_ar293['n_v0_ev'][ip293, 0])
        f_pk_ar293, _, _, _ = solve_water_chem_eq_TP(float(h_ar293['T_ev'][ip293, 0]), float(h_ar293['P_ev'][ip293]), nv293/(nX293+nv293), 'Ar', 'species_b')
        h_ar293_sum = dict(X_v_trapped=h_ar293['X_v_trapped'], T_max_core=h_ar293['T_max_core'], P_max=h_ar293['P_max'], f_pk=f_pk_ar293)
        canon = {('Ar', 293.15, 'species_b'): (h_ar293_sum, conv_N[20][1], r_no_ar293, None)}
        sens_results = {}
        for fut in f_s3_canon:
            key, h_sum, r, r_no, r_o2, s_res = fut.result()
            canon[key] = (h_sum, r, r_no, r_o2)
            if s_res is not None:
                sens_results[key] = s_res
        sens_results[('Ar', 293.15, 'species_b')] = f_ar293_sens.result()
        # Attach O2- sensitivity result for Ar 293 species_b from its sensitivity list
        r_o2_ar293 = dict(sens_results[('Ar', 293.15, 'species_b')])["+ O2- (0.448 eV, Burch58)"]
        canon[('Ar', 293.15, 'species_b')] = (h_ar293_sum, conv_N[20][1], r_no_ar293, r_o2_ar293)
        T_pk_wa, f_eqc, f_kin, kin_lag = f_ar293_kin.result()
        yuan_results = [fut.result() for fut in f_s3_yuan]

        for key in canon_order:
            h, r, r_no, _ = canon[key]
            ho  = (r['frac_phot']['fb_Hm'] + r['frac_phot']['fb_Om']) * 100.0
            oh  = r['frac_phot']['fb_OHm'] * 100.0
            tot = ho + oh
            print(f"  {key[0]:2s} {key[1]:6.2f}K {key[2]:9s} | Xv={h['X_v_trapped']*100:4.1f}% T={h['T_max_core']:6.0f}K | "
                  f"Nph={r['N_phot']:.2e} ({r['N_phot']/r_no['N_phot']:.2f}x noNeg) FWHM={r['fwhm_ps']:5.1f}ps "
                  f"tau300={r['tau_diam_max'][8]:.2e} | {fmt_f(r)} [HO={ho:4.1f}% ALL={tot:4.1f}%]")

        # Verify key baseline physics assertions (with OH- included in baseline):
        f_spb = canon[('Ar',293.15,'species_b')][1]['frac_phot']
        f_non = canon[('Ar',293.15,'none')][1]['frac_phot']
        f_mnb = canon[('Ar',293.15,'mean_b')][1]['frac_phot']
        ho_spb, all_spb = f_spb['fb_Hm']+f_spb['fb_Om'], f_spb['fb_Hm']+f_spb['fb_Om']+f_spb['fb_OHm']
        ho_non, all_non = f_non['fb_Hm']+f_non['fb_Om'], f_non['fb_Hm']+f_non['fb_Om']+f_non['fb_OHm']
        ho_mnb, all_mnb = f_mnb['fb_Hm']+f_mnb['fb_Om'], f_mnb['fb_Hm']+f_mnb['fb_Om']+f_mnb['fb_OHm']
        assert 0.59 < ho_spb < 0.64 and all_spb > 0.75 and f_spb['fb_OHm'] > 0.15
        assert 0.43 < ho_non < 0.48 and all_non > 0.58 and f_non['fb_OHm'] > 0.13
        assert ho_mnb < 0.09 and all_mnb < 0.18
        assert canon[('Ar',278.15,'species_b')][1]['frac_phot']['fb_ion'] > 0.40

        for skey in sens_keys:
            h = canon[skey][0]
            print(f"\n  --- Sensitivity Matrix: {skey[0]} {skey[1]:.2f} K ({skey[2]}, Tcore={h['T_max_core']:.0f} K) ---")
            for lbl, r in sens_results[skey]:
                ho  = (r['frac_phot']['fb_Hm'] + r['frac_phot']['fb_Om']) * 100.0
                att = (ho + (r['frac_phot']['fb_OHm'] + r['frac_phot'].get('fb_O2m', 0.0)) * 100.0)
                lead = max(r['frac_phot'], key=r['frac_phot'].get)
                print(f"    {lbl:26s} | Nph={r['N_phot']:.3e} dI={r['max_dI_eV']:4.2f}eV | {fmt_f(r)} | HO={ho:4.1f}% att={att:4.1f}% lead={lead}")
                if skey == ('Ar', 293.15, 'species_b') and lbl == "0.5x H-/O-/OH-":
                    assert att > 62.0, "Even at 0.5x cross sections, H-/O-/OH- must remain >62% in warm Ar species_b"

        print(f"\n  --- Quantitative Comparison with Yu An (Phys. Rev. E 74, 026304, 2006) ---")
        print("  [3B-1] Self-consistent O2- 7th-channel sensitivity (EA=0.448 eV, Burch 1958 cross section) in 20C Ar across EOS:")
        for tv in ['species_b', 'none', 'mean_b']:
            h, r, _, r_o2 = canon[('Ar', 293.15, tv)]
            fp = h['f_pk']
            fo = r_o2['frac_phot']
            print(f"    Ar 20C {tv:9s} | T={h['T_max_core']:6.0f}K P={h['P_max']/1e8:5.1f}kbar | "
                  f"f_peak=[OH:{fp[1]:.3f} H:{fp[2]:.3f} O:{fp[3]:.3f} O2:{fp[5]:.4f}] | "
                  f"O2- share={fo['fb_O2m']*100:4.2f}% (H-={fo['fb_Hm']*100:4.1f}% O-={fo['fb_Om']*100:4.1f}% OH-={fo['fb_OHm']*100:4.1f}%)")
            assert fo['fb_O2m'] < 0.02, f"Unexpectedly large equilibrium O2- share: {fo['fb_O2m']}"

        print("  [3B-2] 34C Ar (OH- shift) and 0C/5C Ar, He, Xe drive & IPL crossover:")
        for tag, h, r, r_o2, r_ni in yuan_results:
            fp = h['f_pk']; f = r['frac_phot']
            ho = (f['fb_Hm'] + f['fb_Om']) * 100.0; oh = f['fb_OHm'] * 100.0
            extra = ""
            if r_o2 is not None:
                extra += f" | +O2-: O2-={r_o2['frac_phot']['fb_O2m']*100:4.2f}% (f_O2={fp[5]:.4f})"
            if r_ni is not None:
                fn = r_ni['frac_phot']
                extra += f" | noIPL: fbi={fn['fb_ion']*100:4.1f}% ff0={fn['ff_neut']*100:4.1f}% HO={(fn['fb_Hm']+fn['fb_Om'])*100:4.1f}%"
            print(f"    {tag:24s} | Xv={h['X_v_trapped']*100:4.1f}% T={h['T_max_core']:6.0f}K | "
                  f"Nph={r['N_phot']:.2e} fbi={f['fb_ion']*100:4.1f}% ff0={f['ff_neut']*100:4.1f}% HO={ho:4.1f}% OH-={oh:4.1f}%{extra}")

        print("  [3B-3] Local single-state (Xv, T) crossover at P=120 kbar (explaining cold Ar/He vs Yu An 2006):")
        lam_loc = np.linspace(200e-9, 800e-9, 49); Eph_loc = H_P * C_0 / lam_loc
        for gas in ['Ar', 'He']:
            for Xv in [0.02, 0.08, 0.15]:
                for T_loc in [11000.0, 14000.0, 18000.0]:
                    P_loc = 1.2e10
                    fk, m_l, be_l, _ = solve_water_chem_eq_TP(T_loc, P_loc, Xv, gas, 'species_b')
                    rX_l = (1.0 - Xv) / Xv
                    btot_l = rX_l * NOBLE_PROPS[gas]['b'] + be_l
                    nv0_l = P_loc / ((rX_l + m_l) * K_B * T_loc + P_loc * btot_l / N_A)
                    nv_l = np.zeros(7); nv_l[0] = rX_l * nv0_l; nv_l[1:] = fk * nv0_l
                    sa_l = solve_saha_mixture(T_loc, nv_l, gas, 'SP', True, True, False)
                    kp_l = compute_continuum_kappas(lam_loc, T_loc, sa_l, gas, include_OHminus=True)
                    B_l = planck_B_lambda(lam_loc, T_loc)
                    ph_l = {c: float(np.trapezoid(kp_l[c] * B_l / Eph_loc, lam_loc)) for c in kp_l}
                    tot_l = sum(ph_l.values())
                    print(f"    {gas} Xv={Xv*100:4.1f}% T={T_loc:5.0f}K (alpha={sa_l['n_e']/(nv0_l*(rX_l+m_l))*100:4.2f}%) | "
                          f"ff0={100*ph_l['ff_neut']/tot_l:4.1f}% fbi={100*ph_l['fb_ion']/tot_l:4.1f}% HO={100*(ph_l['fb_Hm']+ph_l['fb_Om'])/tot_l:4.1f}% OH-={100*ph_l['fb_OHm']/tot_l:4.1f}%")

        print(f"\n  Finite-rate 8-reaction kinetics check at warm Ar peak (T={T_pk_wa:.0f} K):")
        print(f"    EQ(ideal-conc): H={f_eqc[2]:.4f} O={f_eqc[3]:.4f} OH={f_eqc[1]:.4f} H2O={f_eqc[0]:.4f}")
        print(f"    FINITE-RATE   : H={f_kin[2]:.4f} O={f_kin[3]:.4f} OH={f_kin[1]:.4f} H2O={f_kin[0]:.4f} (max |df|={kin_lag:.2e})")
        assert kin_lag < 5e-3, f"Unexpected chemical lag at 170 kbar peak: {kin_lag}"
        print(f"  [Suite 3 elapsed: {time.time()-T_GLOBAL_START:.1f}s]")

        # ======================================================================
        # SUITE 4: Five Matched NIST-Calibrated Water SBSL Experiments (Ion-Enthalpy EOS)
        # ======================================================================
        print("\n" + "=" * 100)
        print("SUITE 4: FIVE MATCHED NIST-CALIBRATED WATER SBSL EXPERIMENTS (N=20, ION-ENTHALPY EOS)")
        print("=" * 100)

        lam_ds = np.linspace(200e-9, 750e-9, 45)
        lam_49 = np.linspace(200e-9, 800e-9, 49) # 12.5 nm spacing: idx 0=200nm, idx 8=300nm, idx 16=400nm, idx 24=500nm
        s4_jobs = [
            (('ds', 'species_b', '22C'), 2.643e-6, 1.50*P_ATM, 52.0e3, 295.15, 'Ar', 'species_b', lam_ds),
            (('ds', 'species_b', '03C'), 3.588e-6, 1.50*P_ATM, 52.0e3, 276.15, 'Ar', 'species_b', lam_ds),
            (('ds', 'none',      '22C'), 2.643e-6, 1.50*P_ATM, 52.0e3, 295.15, 'Ar', 'none',      lam_ds),
            (('ds', 'none',      '03C'), 3.588e-6, 1.50*P_ATM, 52.0e3, 276.15, 'Ar', 'none',      lam_ds),
            (('ds', 'mean_b',    '22C'), 2.643e-6, 1.50*P_ATM, 52.0e3, 295.15, 'Ar', 'mean_b',    lam_ds),
            (('ds', 'mean_b',    '03C'), 3.588e-6, 1.50*P_ATM, 52.0e3, 276.15, 'Ar', 'mean_b',    lam_ds),
            (('vz', 'Xe', 1.35),         5.5e-6,   1.35*P_ATM, 42.0e3, 296.15, 'Xe', 'species_b', lam_49),
            (('vz', 'Xe', 1.45),         5.5e-6,   1.45*P_ATM, 42.0e3, 296.15, 'Xe', 'species_b', lam_49),
            (('vz', 'He', 1.50),         4.5e-6,   1.50*P_ATM, 42.0e3, 296.15, 'He', 'species_b', lam_49),
            (('vz', 'He', 1.60),         4.5e-6,   1.60*P_ATM, 42.0e3, 296.15, 'He', 'species_b', lam_49),
            (('hop',),                   6.4e-6,   1.75*P_ATM, 39.7e3, 274.15, 'Xe', 'species_b', lam_49),
        ]
        s4_res = {tag: (h, r) for tag, h, r in pool.map(_w_suite4_case, s4_jobs)}

        for tv in ['species_b', 'none', 'mean_b']:
            h22, r22 = s4_res[('ds', tv, '22C')]
            h03, r03 = s4_res[('ds', tv, '03C')]
            ho22 = (r22['frac_phot']['fb_Hm'] + r22['frac_phot']['fb_Om']) * 100.0
            oh22 = r22['frac_phot']['fb_OHm'] * 100.0
            all22 = ho22 + oh22
            print(f"  Didenko02 [{tv:9s}] 22C: Rmax={h22['R_max']*1e6:.1f} T={h22['T_max_core']:6.0f}K Nph={r22['N_phot']:.2e} (meas 8.1e3, {r22['N_phot']/8.1e3:.2f}x) FWHM={r22['fwhm_ps']:.1f}ps (UV={r22['fwhm_uv_ps']:.1f}/R={r22['fwhm_red_ps']:.1f}) | {fmt_f(r22)} [HO={ho22:4.1f}% ALL={all22:4.1f}%]")
            print(f"  Didenko02 [{tv:9s}]  3C: Rmax={h03['R_max']*1e6:.1f} T={h03['T_max_core']:6.0f}K Nph={r03['N_phot']:.2e} (meas 7.5e4, {r03['N_phot']/7.5e4:.2f}x) FWHM={r03['fwhm_ps']:.1f}ps (UV={r03['fwhm_uv_ps']:.1f}/R={r03['fwhm_red_ps']:.1f}) | 3C/22C={r03['N_phot']/r22['N_phot']:.1f}x (meas 9.3x)")
            assert abs(h22['R_max']*1e6 - 28.9) < 0.3 and abs(h03['R_max']*1e6 - 30.5) < 0.3

        for gas, Pa_a in [('Xe', 1.35), ('Xe', 1.45), ('He', 1.50), ('He', 1.60)]:
            h, r = s4_res[('vz', gas, Pa_a)]
            S200, S400 = r['S_lam_W_nm'][0]*1e12, r['S_lam_W_nm'][16]*1e12
            print(f"  Vazquez01 {gas:2s} Pa={Pa_a:.2f}atm | Rc={h['R_min']*1e6:.3f}um Xv={h['X_v_trapped']*100:4.1f}% T={h['T_max_core']:6.0f}K | "
                  f"Nph={r['N_phot']:.2e} S200={S200:.2e} S400={S400:.2e}pW/nm FWHM={r['fwhm_ps']:5.1f}ps (UV={r['fwhm_uv_ps']:.1f}/R={r['fwhm_red_ps']:.1f}) tau400={r['tau_diam_max'][16]:.2e}")

        h_hop, r_hop = s4_res[('hop',)]
        S300_h, S500_h = r_hop['S_lam_W_nm'][8]*1e12, r_hop['S_lam_W_nm'][24]*1e12
        print(f"  Hopkins05 1C 4torr Xe | Rmax/R0={h_hop['R_max']/h_hop['R0']:.2f} (meas 9.3) Rc={h_hop['R_min']*1e6:.3f}um T={h_hop['T_max_core']:6.0f}K | "
              f"S300={S300_h:.1f} (meas ~150) S500={S500_h:.1f} (meas ~70) pW/nm FWHM={r_hop['fwhm_ps']:.1f}ps tau300={r_hop['tau_diam_max'][8]:.2f} | {fmt_f(r_hop)}")
        assert abs(h_hop['R_max']/h_hop['R0'] - 9.3) < 0.4 and 0.6 < S300_h/150.0 < 1.5 and 0.7 < S500_h/70.0 < 1.4 and r_hop['tau_diam_max'][8] > 1.0
        print(f"  [Suite 4 elapsed: {time.time()-T_GLOBAL_START:.1f}s]")

        # ======================================================================
        # SUITE 5: 85 wt% H2SO4 — 1D Compressible NS, NIST Ar I/II, Hopkins Xe, Two-Zone & Non-LTE Observations
        # ======================================================================
        print("\n" + "=" * 100)
        print("SUITE 5: 85 wt% H2SO4 — 1D COMPRESSIBLE NS + SAHA EOS, NIST Ar I/II, HOPKINS Xe, TWO-ZONE & NON-LTE")
        print("=" * 100)

        cns_order = [
            ("CNS 1.35 bar (R0=13, N=40)",      13.0, 1.35, 40, False),
            ("CNS Mie DIM 1.40 bar (N=48)",     13.0, 1.40, 48, False),
            ("CNS Mie DIM 1.40 bar (N=64)",     13.0, 1.40, 64, True),
            ("CNS 1.50 bar (R0=13, N=40)",      13.0, 1.50, 40, False),
            ("CNS Mie HIGH 1.70 bar (R0=17)",   17.0, 1.70, 40, False),
            ("CNS Raw HYD 2.20 bar (R0=13)",    13.0, 2.20, 40, False),
        ]
        hop_h2so4_order = [
            ("4 torr Xe [no-ion]  (R0=5.5, 1.65atm)",   5.5,  1.65, lam_49, False),
            ("50 torr Xe [no-ion] (R0=15.5, 1.55atm)", 15.5,  1.55, lam_49, False),
            ("4 torr Xe [ionEOS]  (R0=5.5, 1.65atm)",   5.5,  1.65, lam_49, True),
            ("50 torr Xe [ionEOS] (R0=15.5, 1.55atm)", 15.5,  1.55, lam_49, True),
        ]
        # Dispatch all 6 CNS + 4 Hopkins Xe H2SO4 runs concurrently
        f_cns = [pool.submit(_w_suite5_cns, c) for c in sorted(cns_order, key=lambda x: -x[3])]
        f_hop = [pool.submit(_w_suite5_hopkins, h) for h in hop_h2so4_order]

        cns_table = {}
        for fut in f_cns:
            lbl, res, sp = fut.result()
            cns_table[lbl] = (res, sp)
        hop_h2so4_table = {lbl: (hx, rx) for lbl, hx, rx in (f.result() for f in f_hop)}

        for lbl, _, _, _, _ in cns_order:
            res, sp = cns_table[lbl]
            print(f"  {lbl:30s} | Rmax={res['R_max']*1e6:4.1f} Rc={res['R_min']*1e6:4.2f}um T={res['T_max_core']:6.0f}K "
                  f"Pc={res['P_max_core']/1e5:5.0f}bar nAr={sp['nAr_core']*1e-6:.2e} ne={sp['ne_core']*1e-6:.2e} M={res['max_mach']:.2f} E={res['energy_err']:.1e} | "
                  f"Nph={sp['N_phot']:.2e} FWHM={sp['fwhm_ns']:4.1f}ns | C_NIR={sp['c_nir']:6.2f} w763={sp['w763']:4.2f}nm "
                  f"C_vArI={sp['c_v1']:5.3f} C_ArII={sp['c_v2']:.2e} S450={sp['S450_pW']:.2e}pW tau300={sp['tau300']:.2e}")
            assert res['mass_err'] < 1e-14 and res['energy_err'] < 1e-6
            assert sp['c_v2'] < 1e-3, f"Strict LTE 1D CNS must stay <1e-3 on Ar II contrast, got {sp['c_v2']}"

        r48, s48 = cns_table["CNS Mie DIM 1.40 bar (N=48)"]
        r64, s64 = cns_table["CNS Mie DIM 1.40 bar (N=64)"]
        assert abs(r64['T_max_core']/r48['T_max_core'] - 1.0) < 0.003
        assert abs(s64['c_nir']/s48['c_nir'] - 1.0) < 0.005
        assert r64['max_mach'] < 0.40  # subsonic, no spherical shock at 1.40 bar!
        assert cns_table["CNS Mie HIGH 1.70 bar (R0=17)"][1]['N_phot'] / s64['N_phot'] > 500.0
        assert cns_table["CNS Raw HYD 2.20 bar (R0=13)"][1]['c_nir'] < 1.0

        print("\n  --- Hopkins et al. (PRL 2005) Xe in 85 wt% H2SO4 (disagreement with experiment documented) ---")
        for lbl, R0_u, _, _, use_ion in hop_h2so4_order:
            hx, rx = hop_h2so4_table[lbl]
            S400_x = rx['S_lam_W_nm'][16] * 1e12
            print(f"  Hopkins05 H2SO4 {lbl:38s} | Rc={hx['R_min']*1e6:.2f}um T={hx['T_max_core']:6.0f}K "
                  f"Nph={rx['N_phot']:.2e} S400={S400_x:6.1f}pW/nm FWHM={rx['fwhm_ps']*1e-3:5.2f}ns tau300={rx['tau_diam_max'][8]:.3f}")
        r_h4_no = hop_h2so4_table["4 torr Xe [no-ion]  (R0=5.5, 1.65atm)"][1]
        r_h50_no = hop_h2so4_table["50 torr Xe [no-ion] (R0=15.5, 1.55atm)"][1]
        r_h4_in = hop_h2so4_table["4 torr Xe [ionEOS]  (R0=5.5, 1.65atm)"][1]
        r_h50_in = hop_h2so4_table["50 torr Xe [ionEOS] (R0=15.5, 1.55atm)"][1]
        print(f"  -> 50/4 torr photon ratio: no-ion = {r_h50_no['N_phot']/r_h4_no['N_phot']:.2f}x (more photons at 4 torr!), "
              f"ionEOS = {r_h50_in['N_phot']/r_h4_in['N_phot']:.2f}x (Hopkins05 meas: ~100x increase, 4 torr <0.5 ns & 10 kK BB, 50 torr ~10 ns & 7 kK BB)")
        assert r_h50_no['tau_diam_max'][8] < 0.2 and r_h50_in['tau_diam_max'][8] < 0.2  # standard bremsstrahlung optically thin at 50 torr

        # Test 1: Exploratory Static Two-Zone Isobaric LTE Core-Shell Grid (piecewise exact ray-tracing)
        print("\n  --- Exploratory Static Two-Zone Isobaric LTE Grid (T_shell=9500 K, n_Ar=1e21 cm^-3, Rc=3.1 um; piecewise GL rays) ---")
        R_ct = 3.1e-6; T_shv = 9500.0; nAr_shv = 1.0e27
        P_shv = nAr_shv * K_B * T_shv / (1.0 - nAr_shv * NOBLE_PROPS['Ar']['b'] / N_A)
        sa_sh = solve_saha_mixture(T_shv, np.array([nAr_shv,0,0,0,0,0,0.]), 'Ar', 'SP', False)
        f_R_grid = [0.03, 0.05, 0.06, 0.07, 0.08, 0.10, 0.15, 0.20, 0.35]
        T_c_grid = [25000.0, 28000.0, 30000.0, 31000.0, 32000.0, 33000.0, 35000.0, 40000.0]
        lte_jobs = [(T_c, f_R_grid, R_ct, T_shv, P_shv, sa_sh) for T_c in T_c_grid]
        lte_map = {}
        for rows in pool.map(_w_suite5_lte_zone, lte_jobs):
            for f_R, T_c, cn, c1, c2, slp in rows:
                lte_map[(f_R, T_c)] = (cn, c1, c2, slp)
        # Print concise representative subset plus full matched-contrast summary
        for T_c in [25000.0, 28000.0, 30000.0, 31000.0, 32000.0, 33000.0, 35000.0, 40000.0]:
            for f_R in [0.03, 0.05, 0.06, 0.07, 0.08, 0.10, 0.20, 0.35]:
                if T_c in (25000.0, 28000.0, 35000.0, 40000.0) and f_R not in (0.05, 0.07, 0.10, 0.20):
                    continue
                cn, c1, c2, slp = lte_map[(f_R, T_c)]
                print(f"    f_R={f_R:.2f} T_core={T_c:6.0f}K (vol={(f_R**3)*100:6.4f}%) | C_NIR={cn:6.2f} C_vArI={c1:5.3f} C_ArII={c2:.4f} I300/I500={slp:.2f}")
        matched_pts = [(f_R, T_c) for (f_R, T_c), (cn, c1, c2, _) in lte_map.items()
                       if 10.0 <= cn <= 30.0 and 0.12 <= c2 <= 0.30 and 0.04 <= c1 <= 0.15]
        print(f"    Grid points (out of {len(lte_map)}) with C_NIR in [10,30], C_vArI in [0.04,0.15], C_ArII in [0.12,0.30]: "
              + ", ".join(f"(f_R={fr:.2f}, {tc/1e3:.0f}kK)" for fr, tc in sorted(matched_pts)))
        # Shell-temperature sensitivity check at (f_R=0.07, T_core=31 kK)
        for T_sh_alt in [9000.0, 10000.0]:
            P_alt = nAr_shv * K_B * T_sh_alt / (1.0 - nAr_shv * NOBLE_PROPS['Ar']['b'] / N_A)
            sa_alt = solve_saha_mixture(T_sh_alt, np.array([nAr_shv,0,0,0,0,0,0.]), 'Ar', 'SP', False)
            _, _, cn_a, c1_a, c2_a, slp_a = _w_suite5_lte_zone((31000.0, [0.07], R_ct, T_sh_alt, P_alt, sa_alt))[0]
            print(f"    Shell sensitivity (f_R=0.07, T_core=31kK, T_shell={T_sh_alt:.0f}K): C_NIR={cn_a:6.2f} C_vArI={c1_a:5.3f} C_ArII={c2_a:.4f} I300/I500={slp_a:.2f}")
        assert 12.0 < lte_map[(0.07, 31000.0)][0] < 24.0 and 0.15 < lte_map[(0.07, 31000.0)][2] < 0.25
        assert lte_map[(0.20, 32000.0)][0] < 2.0  # large hot core suppresses Ar I NIR contrast!

    # Test 2: Non-LTE Electron Excitation Estimate T_exc*(Ar II) for C_ArII = 0.20 on 1.40 bar CNS (N=64)
    print("\n  --- Non-LTE Electron Excitation Numerical Estimate on Converged 1.40 bar CNS (N=64) ---")
    lam_vis2 = np.linspace(453e-9, 505e-9, 209)
    snaps64 = r64['snapshots']; t64 = np.array([s['t'] for s in snaps64])
    pre_s64 = []
    for s in snaps64:
        if np.max(s['T']) < 5000.0: pre_s64.append(None); continue
        N = len(s['T']); jc1 = np.zeros((N, len(lam_vis2))); kc1 = np.zeros_like(jc1); sas = [None]*N
        for i in range(N):
            Ti = float(s['T'][i])
            if Ti < 4800.0: continue
            sa = solve_saha_mixture(Ti, np.array([float(s['n_Ar'][i]),0,0,0,0,0,0.]), 'Ar', 'SP', False)
            sas[i] = sa
            kp = compute_continuum_kappas(lam_vis2, Ti, sa, 'Ar')
            kc = kp['ff_ion'] + kp['ff_neut'] + kp['fb_ion']
            k1i, j1i, _, _ = compute_ar_line_kappas(lam_vis2, Ti, sa, Ti, Ti, True)
            jc1[i] = kc * planck_B_lambda(lam_vis2, Ti) + j1i; kc1[i] = kc + k1i
        P1 = raytrace_sphere_nonlte(s['r_edges'], {'1': jc1}, kc1, lam_vis2, n_rays=16)['1']
        pre_s64.append((s['r_edges'], s['T'], sas, jc1, kc1, P1))
    S1_ref = np.trapezoid(np.array([p[5] if p is not None else np.zeros(len(lam_vis2)) for p in pre_s64]), t64, axis=0)

    def eval_cArII_nlte(T_exc2):
        Pt = np.zeros((len(snaps64), len(lam_vis2)))
        for k, p in enumerate(pre_s64):
            if p is None: continue
            r_ed, Tsh, sas, jc1, kc1, _ = p
            N = len(Tsh); j2 = np.zeros((N, len(lam_vis2))); k2 = np.zeros_like(j2)
            for i in range(N):
                if sas[i] is None: continue
                _, _, k2[i], j2[i] = compute_ar_line_kappas(lam_vis2, float(Tsh[i]), sas[i], float(Tsh[i]), max(float(Tsh[i]), T_exc2), True, only_arII=True)
            Pt[k] = raytrace_sphere_nonlte(r_ed, {'t': jc1 + j2}, kc1 + k2, lam_vis2, n_rays=16)['t']
        St = np.trapezoid(Pt, t64, axis=0)
        return float(np.max((St - S1_ref) / np.maximum(S1_ref, 1e-30)))

    T_exc_star = brentq(lambda Te: eval_cArII_nlte(Te) - 0.20, 15000.0, 20000.0, xtol=10.0)
    kTe_star = K_B * T_exc_star / EV
    f_hot_5eV = math.exp(-19.7 * (1.0 / kTe_star - 1.0 / 5.0))
    f_hot_4eV = math.exp(-19.7 * (1.0 / kTe_star - 1.0 / 4.0))
    print(f"    Exact non-LTE root for C_ArII = 0.200: T_exc*(Ar II) = {T_exc_star:.0f} K (kT = {kTe_star:.2f} eV)")
    print(f"    Equivalent suprathermal tail fraction: f_hot(5 eV) = {f_hot_5eV:.2e}, f_hot(4 eV) = {f_hot_4eV:.2e}")
    assert 16500.0 < T_exc_star < 18500.0 and 5e-5 < f_hot_5eV < 2e-4

    elapsed = time.time() - T_GLOBAL_START
    print("\n" + "=" * 100)
    print(f"ALL PC-000332 VERIFICATION ASSERTIONS PASSED! Total runtime: {elapsed:.2f} s (< 300 s limit)")
    print("=" * 100)
    assert elapsed < 300.0, f"Runtime exceeded 5-minute limit: {elapsed:.1f}s"


if __name__ == '__main__':
    main()
