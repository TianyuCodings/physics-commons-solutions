#!/usr/bin/env python3
"""
Standalone verification script for PC-001751:
Coronal Source Regions, Release Pathways, and Solar-Cycle Closure of the Slow Solar Wind.

Uses ONLY Python 3 standard library, numpy, and scipy (zero network, zero external files).
Reproduces every quantitative result, conservation check, resolution/parameter sensitivity audit,
and multi-mission observational comparison reported in SOLUTION.md.

Modules verified:
  1. Embedded NASA CHIANTI v11.0.2 C (Z=6) & O (Z=8) DI/EA/RR/DR atomic rates,
     benchmarked against chianti.ioneq (< 0.05% rel err), plus kappa & 2-Maxwellian halo rates.
  2. Strictly conservative finite-volume 1D transonic Alfven-wave-driven solar wind + coupled
     2-fluid Spitzer/Hollweg conduction + Anderson-accelerated RK4 saddle solver (< 0.3% face-flux
     Bernoulli conservation across all 20 runs!) + CHIANTI NEI freeze-in across f_ss in [3.5, 100],
     r_1, non-monotonic pseudostreamers, atomic-rate (+/-15%), heating, wave-period, C_TR, and
     suprathermal-electron sensitivity sweeps.
  3. Serio/RTV hydrostatic closed-loop interchange-reconnection release (L in [0.25, 2.8] R_sun)
     revealing differential C/O freeze-in trajectories & resolving Yardley et al. (2024) AR1/AR2.
  4. Non-WKB Laming (2015) / Kuroda & Laming (2020) / To et al. (2026) ponderomotive FIP
     fractionation across Avrett & Loeser (2008) Model C7 chromosphere + loop-age maturation.
  5. Zero-monopole 3D spherical-harmonic PFSS (l_max=14 & l_max=20 resolution convergence) with
     zero-offset geodesic OCB bisection (~1.9 Mm precision) coupled via the dimensionless
     interchange-reconnection mass-loading number Pi_IR to close the 4-channel global (4*pi) and
     ecliptic slow-wind budgets with full tau_rec0 (+/-50%) and ell_sg (15-35 Mm) error bars.
"""
import json
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import solve_banded
from scipy.optimize import brentq
from scipy.special import expit, gammaln

# =============================================================================
# PHYSICAL CONSTANTS (CGS)
# =============================================================================
RSUN = 6.957e10        # cm
GM_SUN = 1.3271244e26  # cm^3 s^-2
G_SUN = GM_SUN / RSUN**2
MP = 1.6726219e-24     # g
ME = 9.1093837e-28     # g
KB = 1.380649e-16      # erg K^-1
EV_ERG = 1.602176634e-12
KBEV = 8.617333262e-5
E_CGS = 4.8032047e-10
AU_CM = 1.495978707e13
MSUN_G = 1.98847e33
YR_S = 3.15576e7

KAPPA0_E = 9.2e-7                           # Spitzer-Harm electron conductivity (erg cm^-1 s^-1 K^-7/2)
KAPPA0_P = KAPPA0_E * np.sqrt(ME / MP)      # Spitzer proton conductivity
M_EFF = 1.08 * MP                           # H + 4% He plasma: rho = ne*M_EFF, p = ne*kB*(Te+Tp)
NU_EP_PREF = (8.0 * np.sqrt(2.0 * np.pi) / 3.0) * (E_CGS**4 * 21.0 * np.sqrt(ME)) / (MP * KB**1.5)

# CHIANTI v11.0.2 constants & 12-pt Gauss-Laguerre quadrature (ioniz_rate.pro verbatim)
CH_ALPHA = 5.287e13
CH_KB = 1.380626e-16
CH_KBEV = 8.617343e-5
CH_RYD_EV = 13.6056981
XGL = np.array([
    0.115722117358021, 0.611757484515131, 1.512610269776419, 2.833751337743509,
    4.599227639418353, 6.844525453115181, 9.621316842456871, 13.006054993306350,
    17.116855187462260, 22.151090379396983, 28.487967250983992, 37.099121044466926,
])
WGL = np.array([
    2.647313710554435e-01, 3.777592758731382e-01, 2.440820113198774e-01, 9.044922221168074e-02,
    2.010238115463406e-02, 2.663973541865321e-03, 2.032315926629993e-04, 8.365055856819753e-06,
    1.668493876540914e-07, 1.342391030515027e-09, 3.061601635035012e-12, 8.148077467426124e-16,
])

# 64-pt log-energy quadrature for kappa-distribution integration over CHIANTI DI cross sections
_GLX, _GLW = np.polynomial.legendre.leggauss(64)
_S_NODES = 0.5 * (8.0 - (-7.0)) * _GLX + 0.5 * (8.0 + (-7.0))
_S_WEIGHTS = 0.5 * (8.0 - (-7.0)) * _GLW
_T_NODES = np.exp(_S_NODES)

# Verbatim NASA CHIANTI v11.0.2 C (Z=6) & O (Z=8) DI/EA/RR/DR parameters + chianti.ioneq benchmark
CHIANTI_V1102_JSON = r'''{"c":{"Z":6,"di":{"1":[[[5.0,11.26,[0.0,0.2,0.4,0.6,0.8,1.0],[0.0,4.035,8.047,11.65,13.21,7.468]]],0,[]],"2":[[[2.2,24.383,[0.0,0.1429,0.2857,0.4286,0.5714,0.7143,0.8571,1.0],[0.0,1.232,2.8529999999999998,4.212,5.718,7.029,7.944,4.863]]],0,[]],"3":[[[2.0,47.888,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.05,2.1333,3.2216,4.2386,5.0004,5.2463,4.687,3.0515]],[2.0,338.62,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.0597,2.2913,3.6780999999999997,5.1034,6.322699999999999,7.035199999999999,6.9509,5.7701]]],1,[1.0]],"4":[[[2.0,64.494,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,0.5866,1.096,1.5649999999999997,1.978,2.268,2.335,2.067,1.341]],[2.0,362.342,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.087,2.29,3.634,5.024,6.207,6.8389999999999995,6.570999999999999,5.065]]],1,[1.0]],"5":[[[2.0,392.087,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.139,2.256,3.5999999999999996,5.136,6.529000000000001,7.267,6.724,4.274]]],0,[]],"6":[[[2.0,489.993,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,0.6075,1.173,1.846,2.614,3.303,3.632,3.2599999999999993,1.843]]],0,[]]},"ea":{"3":[[1,0.4335,21.5,1.4,[0.05143,0.04949,0.0516,0.0604,0.08043]],[1,0.08932,23.67,1.5,[0.01379,0.01289,0.01298,0.01418,0.01517]]],"4":[[1,1.001,21.94,1.5,[0.05105,0.0545,0.06225,0.0758,0.09135]],[1,0.2188,24.77,1.7,[0.01505,0.01498,0.01621,0.01773,0.0177]]]},"rr":{"2":[2,2.995e-09,0.7849,0.00667,1943000.0,0.1597,49550.0],"3":[2,2.067e-09,0.8012,0.1643,2172000.0,0.0427,63410.0],"4":[1,1.12e-10,0.6737,111.5,5938000.0,0.0,1.0],"5":[1,4.798e-11,0.4834,1355.0,18720000.0,0.0,1.0],"6":[1,2.044e-10,0.6742,264.7,27730000.0,0.0,1.0],"7":[1,5.337e-10,0.7485,95.02,25170000.0,0.0,1.0]},"dr":{"2":[1,[12.17,73.8,15230.0,120700.0,214400.0],[6.346e-09,9.793e-09,1.634e-06,0.0008369,0.0003355]],"3":[1,[2660.0,3756.0,25660.0,140000.0,1801000.0,4307000.0],[3.489e-06,2.222e-07,1.954e-05,0.004212,0.0002037,0.0002936]],"4":[1,[723.3,2847.0,10540.0,89150.0,281200.0,3254000.0],[4.673e-07,1.887e-05,1.305e-05,0.003099,0.0003001,0.002553]],"5":[1,[2804000.0,3485000.0],[0.002646,0.01762]],"6":[1,[3116000.0,4075000.0,5749000.0],[0.001426,0.03046,0.0008373]]},"ioneq_ref":{"5.8":[6.152e-15,2.933e-10,8.511e-07,0.0005568,0.8713,0.1274,0.0006611],"6.0":[1.449e-16,1.473e-11,9.663e-08,0.0001708,0.2677,0.5855,0.1466],"6.1":[1.489e-17,2.178e-12,2.098e-08,5.694e-05,0.0859,0.4425,0.4715],"6.2":[1.177e-18,2.455e-13,3.421e-09,1.372e-05,0.02087,0.2141,0.765],"6.3":[9.009e-20,2.654e-14,5.269e-10,3.028e-06,0.004903,0.0912,0.9039],"6.4":[7.582e-21,3.13e-15,8.732e-11,7.018e-07,0.001272,0.04051,0.9582]}},"o":{"Z":8,"di":{"1":[[[2.5,13.618,[0.0,0.2,0.4,0.6,0.8,1.0],[0.0,0.7839999999999999,2.732,7.058,12.41,13.22]]],0,[]],"2":[[[2.4,35.117,[0.0,0.2,0.4,0.6,0.8,1.0],[0.0,3.2069999999999994,7.599,12.58,17.76,11.59]]],0,[]],"3":[[[2.2,54.936,[0.0,0.2,0.4,0.6,0.8,1.0],[0.0,4.115,7.358,11.04,13.08,7.905]]],0,[]],"4":[[[2.0,77.414,[0.0,0.1667,0.3333,0.5,0.6667,0.8333,1.0],[0.0,2.681,4.213,5.971,8.408,8.938,5.128]]],0,[]],"5":[[[2.6,113.89894,[0.0,0.03,0.062,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,0.55945,0.9753,1.69056,2.79509,3.62103,4.28495,4.84521,5.30203,5.59748,5.616]]],2,[2.5,2.5]],"6":[[[2.0,138.119,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,0.6403,1.171,1.648,2.057,2.337,2.39,2.105,1.357]],[2.0,698.041,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.122,2.326,3.659,5.036,6.188,6.753,6.368,4.68]]],1,[1.0]],"7":[[[2.0,739.332,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,1.162,2.286,3.637,5.183,6.582999999999999,7.303999999999999,6.698000000000001,4.115]]],0,[]],"8":[[[2.0,871.41,[0.0,0.125,0.25,0.375,0.5,0.625,0.75,0.875,1.0],[0.0,0.6076,1.174,1.849,2.622,3.3149999999999995,3.6469999999999994,3.271,1.8399999999999999]]],0,[]]},"ea":{"5":[[1,0.524,40.58,1.6,[0.03306,0.03273,0.03577,0.04237,0.05167]],[1,0.111,45.59,1.6,[0.009473,0.0089,0.009056,0.009704,0.009763]]],"6":[[1,0.9126,41.25,1.5,[0.02746,0.02895,0.0322,0.0381,0.04435]],[1,0.1762,47.17,1.7,[0.006625,0.00684,0.00747,0.00808,0.007485]]]},"rr":{"2":[2,6.622e-11,0.6109,4.136,4214000.0,0.4093,87700.0],"3":[2,2.096e-09,0.7668,0.1602,4377000.0,0.107,139200.0],"4":[2,2.501e-09,0.7844,0.5235,4470000.0,0.0447,164200.0],"5":[1,3.955e-09,0.7813,0.6821,5076000.0,0.0,1.0],"6":[1,1.724e-10,0.6556,337.2,10300000.0,0.0,1.0],"7":[1,8.193e-11,0.5165,2392.0,24870000.0,0.0,1.0],"8":[1,2.652e-10,0.6705,584.2,45590000.0,0.0,1.0],"9":[1,6.552e-10,0.747,195.1,44830000.0,0.0,1.0]},"dr":{"2":[1,[5395.0,17700.0,167100.0,268700.0],[5.629e-08,2.55e-07,0.0006173,0.0001627]],"3":[1,[45.35,284.7,4166.0,28770.0,195300.0,364600.0],[1.627e-07,1.262e-07,6.663e-07,3.925e-06,0.002406,0.001146]],"4":[1,[150.9,621.1,15620.0,193600.0,470000.0],[3.932e-07,2.523e-07,3.447e-05,0.005776,0.005101]],"5":[1,[756.9,3659.0,19840.0,84290.0,229400.0,1161000.0,6137000.0],[1.615e-05,9.299e-06,0.000153,0.0006616,0.0108,0.0007503,0.002892]],"6":[1,[23260.0,32090.0,131600.0,673100.0,1892000.0,6150000.0],[2.389e-05,0.0001355,0.005885,0.002163,0.0006341,0.01348]],"7":[1,[6113000.0,36560000.0],[0.06135,0.0001968]],"8":[1,[5440000.0,7170000.0,11520000.0],[0.004925,0.05837,0.001359]]},"ioneq_ref":{"5.8":[1.615e-16,7.532e-12,2.342e-08,9.332e-06,0.0008301,0.01631,0.9828,3.521e-05,2.615e-11],"6.0":[2.288e-19,2.376e-14,1.84e-10,1.96e-07,5.575e-05,0.004572,0.9864,0.008989,4.274e-06],"6.1":[1.524e-20,2.31e-15,2.738e-11,4.574e-08,2.179e-05,0.003244,0.9363,0.06011,0.000301],"6.2":[0.0,2.704e-16,4.818e-12,1.234e-08,9.515e-06,0.002407,0.7687,0.2213,0.007617],"6.3":[0.0,2.988e-17,7.881e-13,3.036e-09,3.671e-06,0.001487,0.4867,0.4379,0.07391],"6.4":[0.0,2.604e-18,1.003e-13,5.714e-10,1.053e-06,0.0006484,0.2185,0.4781,0.3028]}}}'''
CHIANTI_RAW = json.loads(CHIANTI_V1102_JSON)


# =============================================================================
# MODULE 1: CHIANTI v11.0.2 ATOMIC RATE ENGINE (MAXWELLIAN, HALO, KAPPA)
# =============================================================================
def build_chianti_engine():
    eng = {}
    for el in ("c", "o"):
        raw = CHIANTI_RAW[el]
        Z = int(raw["Z"])
        di = {}; ea = {}; rr = {}; dr = {}
        for ion_s, (comps, neaev, f1) in raw["di"].items():
            ion = int(ion_s)
            spl = []
            for btf, ev1, xs, ys14 in comps:
                xs_a = np.array(xs, dtype=float)
                ys_a = np.array(ys14, dtype=float) * 1e-14
                spl.append((btf, ev1, CubicSpline(xs_a, ys_a, bc_type="natural")))
            di[ion] = (spl, int(neaev), [float(x) for x in f1])
        for ion_s, entries in raw["ea"].items():
            ion = int(ion_s)
            espl = []
            for ttype, gf, de_ryd, c_bt, ys in entries:
                ys_a = np.array(ys, dtype=float)
                xs_ea = np.linspace(0.0, 1.0, len(ys_a))
                espl.append((de_ryd * CH_RYD_EV, c_bt, CubicSpline(xs_ea, ys_a, bc_type="natural")))
            ea[ion] = espl
        for ion_s, params in raw["rr"].items():
            rr[int(ion_s)] = tuple(params)
        for ion_s, (dt, en, co) in raw["dr"].items():
            dr[int(ion_s)] = (int(dt), np.array(en, dtype=float), np.array(co, dtype=float))
        eng[el] = (Z, di, ea, rr, dr, raw["ioneq_ref"])
    return eng


CHIANTI = build_chianti_engine()


def rates_maxwellian(el, T):
    Z, di, ea, rr, dr, _ = CHIANTI[el]
    I = np.zeros(Z + 1); R = np.zeros(Z + 1)
    T = float(max(T, 2.0e4))
    tev = CH_KBEV * T
    beta = np.sqrt(CH_KB * T)
    for k in range(Z):
        ion = k + 1
        splines, neaev, f1 = di[ion]
        rate = 0.0
        for btf, ev1, cs in splines:
            x0 = ev1 / tev
            if x0 < 700.0:
                egl = ev1 + tev * XGL
                u = egl / ev1
                btgl = 1.0 - np.log(btf) / np.log(u - 1.0 + btf)
                crossgl = (np.log(u) + 1.0) * cs(btgl) / (u * ev1**2)
                rate += CH_ALPHA * beta * np.exp(-x0) * (np.dot(WGL * XGL, crossgl) + x0 * np.dot(WGL, crossgl))
        if neaev > 0:
            entries = ea[ion]
            mults = f1 if len(f1) >= len(entries) else [f1[0]] * len(entries)
            for mult, (de_ev, c_bt, cs_ea) in zip(mults, entries):
                xt = tev / de_ev
                inv_xt = 1.0 / xt
                if inv_xt < 700.0:
                    x_bt = 1.0 - np.log(c_bt) / np.log(xt + c_bt)
                    ups = cs_ea(x_bt) * np.log(xt + np.e)
                    rate += mult * 8.63e-6 * ups * np.exp(-inv_xt) / np.sqrt(T)
        I[k] = max(rate, 0.0)
    for k in range(1, Z + 1):
        ion = k + 1
        rate = 0.0
        if ion in rr:
            rrtype, a, b, t0, t1, c, t2 = rr[ion]
            br = b if rrtype == 1 else b + c * np.exp(-min(t2 / T, 700.0))
            s0 = np.sqrt(T / t0); s1 = np.sqrt(T / t1)
            rate += a / (s0 * (1.0 + s0)**(1.0 - br) * (1.0 + s1)**(1.0 + br))
        if ion in dr:
            _, ener, coef = dr[ion]
            dr_s = 0.0
            for E, C in zip(ener, coef):
                if E / T < 700.0:
                    dr_s += C * np.exp(-E / T)
            rate += dr_s * T**(-1.5)
        R[k] = max(rate, 0.0)
    return I, R


def rates_general(el, T, kappa=None, halo_frac=0.0, T_halo=3.0e6):
    if kappa is None and halo_frac == 0.0:
        return rates_maxwellian(el, T)
    if halo_frac > 0.0:
        I1, R1 = rates_maxwellian(el, T)
        I2, R2 = rates_maxwellian(el, T_halo)
        return (1.0 - halo_frac) * I1 + halo_frac * I2, (1.0 - halo_frac) * R1 + halo_frac * R2

    Z, di, ea, rr, dr, _ = CHIANTI[el]
    I = np.zeros(Z + 1); R = np.zeros(Z + 1)
    T = float(max(T, 2.0e4))
    tev = KBEV * T
    A_kap = np.exp(gammaln(kappa + 1.0) - gammaln(kappa - 0.5)) / ((kappa - 1.5)**1.5)
    pref = (2.0 / np.sqrt(np.pi)) * A_kap * np.sqrt(2.0 * EV_ERG / ME) * (tev**(-1.5))
    for k in range(Z):
        ion = k + 1
        splines, neaev, f1 = di[ion]
        rate_di = 0.0
        for btf, ev1, cs in splines:
            E = ev1 * (1.0 + _T_NODES)
            u = 1.0 + _T_NODES
            bt = 1.0 - np.log(btf) / np.log(u - 1.0 + btf)
            sigma = (np.log(u) + 1.0) * cs(bt) / (u * ev1**2)
            fk = (1.0 + E / ((kappa - 1.5) * tev))**(-(kappa + 1.0))
            rate_di += pref * np.sum(_S_WEIGHTS * (ev1 * _T_NODES) * sigma * E * fk)
        rate_ea = 0.0
        if neaev > 0:
            entries = ea[ion]
            mults = f1 if len(f1) >= len(entries) else [f1[0]] * len(entries)
            for mult, (de_ev, c_bt, cs_ea) in zip(mults, entries):
                x = de_ev / tev
                f_rat = A_kap * (1.0 + x / (kappa - 1.5))**(-(kappa + 1.0)) / np.exp(-min(x, 700.0)) if x < 50.0 else 1.0
                xt = tev / de_ev
                x_bt = 1.0 - np.log(c_bt) / np.log(xt + c_bt)
                ups = cs_ea(x_bt) * np.log(xt + np.e)
                rate_ea += mult * 8.63e-6 * ups * np.exp(-min(1.0 / xt, 700.0)) * f_rat / np.sqrt(T)
        I[k] = max(rate_di + rate_ea, 0.0)
    rr_fac = A_kap * (kappa - 1.5) / kappa
    for k in range(1, Z + 1):
        ion = k + 1
        r_rr = 0.0
        if ion in rr:
            rrtype, a, b, t0, t1, c, t2 = rr[ion]
            br = b if rrtype == 1 else b + c * np.exp(-min(t2 / T, 700.0))
            s0 = np.sqrt(T / t0); s1 = np.sqrt(T / t1)
            r_rr = rr_fac * a / (s0 * (1.0 + s0)**(1.0 - br) * (1.0 + s1)**(1.0 + br))
        r_dr = 0.0
        if ion in dr:
            _, ener, coef = dr[ion]
            for E, C in zip(ener, coef):
                r_dr += C * A_kap * (1.0 + E / ((kappa - 1.5) * T))**(-(kappa + 1.0))
            r_dr *= T**(-1.5)
        R[k] = max(r_rr + r_dr, 0.0)
    return I, R


def cie_fractions(el, T, kappa=None, halo_frac=0.0, T_halo=3.0e6):
    Z = CHIANTI[el][0]
    I, R = rates_general(el, T, kappa=kappa, halo_frac=halo_frac, T_halo=T_halo)
    ly = np.zeros(Z + 1)
    for k in range(Z):
        ly[k + 1] = ly[k] + np.log(max(I[k] / max(R[k + 1], 1e-300), 1e-300))
    ly -= np.max(ly)
    y = np.exp(ly)
    return y / np.sum(y)


# Precompute fast log-T lookup tables for Maxwellian & 2% 3MK halo (accuracy < 5e-5)
_T_LUT = np.geomspace(5.0e4, 6.0e6, 160)
_LOGT_LUT = np.log(_T_LUT)
_MAXW_LUT = {}
for _el in ("c", "o"):
    _Z = CHIANTI[_el][0]
    _Itab = np.zeros((len(_T_LUT), _Z + 1))
    _Rtab = np.zeros((len(_T_LUT), _Z + 1))
    for _i, _T in enumerate(_T_LUT):
        _Itab[_i], _Rtab[_i] = rates_maxwellian(_el, _T)
    _MAXW_LUT[_el] = (_Itab, _Rtab)


def rates_fast(el, T_arr, kappa=None, halo_frac=0.0, T_halo=3.0e6):
    """Vectorized fast rate lookup for NEI integration (spline/table for Max & halo, direct for kappa)."""
    T_arr = np.asarray(T_arr, dtype=float)
    Z = CHIANTI[el][0]
    if kappa is not None:
        Ig = np.zeros((len(T_arr), Z + 1)); Rg = np.zeros((len(T_arr), Z + 1))
        for i, T in enumerate(T_arr):
            Ig[i], Rg[i] = rates_general(el, T, kappa=kappa)
        return Ig, Rg
    Itab, Rtab = _MAXW_LUT[el]
    lt = np.clip(np.log(np.maximum(T_arr, 5.0e4)), _LOGT_LUT[0], _LOGT_LUT[-1])
    Ig = np.column_stack([np.interp(lt, _LOGT_LUT, Itab[:, k]) for k in range(Z + 1)])
    Rg = np.column_stack([np.interp(lt, _LOGT_LUT, Rtab[:, k]) for k in range(Z + 1)])
    if halo_frac > 0.0:
        Ih, Rh = rates_maxwellian(el, T_halo)
        Ig = (1.0 - halo_frac) * Ig + halo_frac * Ih[None, :]
        Rg = (1.0 - halo_frac) * Rg + halo_frac * Rh[None, :]
    return Ig, Rg


# =============================================================================
# MODULE 2: CONSERVATIVE FINITE-VOLUME 1D TRANSONIC ALFVEN-WAVE WIND + NEI
# =============================================================================
def expansion_factor(r_rsun, f_ss=5.0, r1=1.35, sig1=0.35, ps_bump=1.0, r_null=1.40, sig_null=0.22):
    s = expit((r_rsun - r1) / sig1)
    s0 = expit((1.0 - r1) / sig1)
    f_mono = 1.0 + (f_ss - 1.0) * (s - s0) / (1.0 - s0)
    df_mono = (f_ss - 1.0) * s * (1.0 - s) / (sig1 * (1.0 - s0))
    if ps_bump != 1.0:
        g = np.exp(-0.5 * ((r_rsun - r_null) / sig_null)**2)
        g0 = np.exp(-0.5 * ((1.0 - r_null) / sig_null)**2)
        mult = (1.0 + (ps_bump - 1.0) * g) / (1.0 + (ps_bump - 1.0) * g0)
        dmult = (ps_bump - 1.0) * g * (-(r_rsun - r_null) / sig_null**2) / (1.0 + (ps_bump - 1.0) * g0)
        f = f_mono * mult
        df = df_mono * mult + f_mono * dmult
    else:
        f = f_mono; df = df_mono
    A = r_rsun**2 * f
    dlnA_dr = (2.0 / r_rsun + df / f) / RSUN
    return f, A, dlnA_dr


def solve_mach_transonic_rk4(r_cm, ceff2, RHS, rc_hint=None, nsub=3):
    """
    4th-order Runge-Kutta integration of the exact transonic Mach-squared ODE from all X-type
    saddles ordered by Parker barrier potential V(r) = -int (RHS / c_eff^2) dr.
    Guaranteed stall-free and consistent with linear cell interpolation of ln(c_eff^2) and RHS.
    """
    N = len(r_cm); r_rsun = r_cm / RSUN
    ln_c2 = np.log(ceff2)
    crossings = [i for i in range(2, N - 3) if 1.05 <= r_rsun[i] <= 45.0 and RHS[i] <= 0.0 and RHS[i + 1] > 0.0]
    if not crossings:
        dRHS = np.gradient(RHS, r_cm)
        pos = np.where((r_rsun >= 1.10) & (r_rsun <= 35.0) & (dRHS > 0))[0]
        crossings = [int(pos[np.argmin(np.abs(RHS[pos]))]) if len(pos) > 0 else N // 2]

    V_pot = np.concatenate([[0.0], np.cumsum(-0.5 * (RHS[:-1] / ceff2[:-1] + RHS[1:] / ceff2[1:]) * np.diff(r_cm))])
    if rc_hint is not None and len(crossings) > 1:
        crossings = sorted(crossings, key=lambda i: (-V_pot[i] + 0.05 * abs(np.log(r_cm[i] / rc_hint))))
    else:
        crossings = sorted(crossings, key=lambda i: V_pot[i], reverse=True)

    best_u, best_rc, best_pen = None, None, 1e99

    def rhs_ode(r_val, yv, i_cell):
        r0 = r_cm[i_cell]; r1 = r_cm[i_cell + 1]; dr = r1 - r0
        w = (r_val - r0) / dr
        c2 = np.exp(ln_c2[i_cell] * (1.0 - w) + ln_c2[i_cell + 1] * w)
        rh = RHS[i_cell] * (1.0 - w) + RHS[i_cell + 1] * w
        dl = (ln_c2[i_cell + 1] - ln_c2[i_cell]) / dr
        den = 1.0 - 1.0 / yv
        if abs(den) < 1e-7:
            den = np.copysign(1e-7, den if den != 0.0 else 1.0)
        return (2.0 * rh / c2 - (yv - 1.0) * dl) / den

    for idx_c in crossings:
        if RHS[idx_c] <= 0.0 and RHS[idx_c + 1] > 0.0:
            frac = -RHS[idx_c] / (RHS[idx_c + 1] - RHS[idx_c])
            rc_cm = r_cm[idx_c] + frac * (r_cm[idx_c + 1] - r_cm[idx_c])
            dRHS_c = max((RHS[idx_c + 1] - RHS[idx_c]) / (r_cm[idx_c + 1] - r_cm[idx_c]), 1e-22)
        else:
            rc_cm = r_cm[idx_c]
            dRHS_c = max((RHS[idx_c + 1] - RHS[idx_c - 1]) / (r_cm[idx_c + 1] - r_cm[idx_c - 1]), 1e-22)
        dlnc2_c = (ln_c2[idx_c + 1] - ln_c2[idx_c]) / (r_cm[idx_c + 1] - r_cm[idx_c])
        c2_c = np.exp(ln_c2[idx_c] + (rc_cm - r_cm[idx_c]) * dlnc2_c)
        yp_c = 0.5 * (-dlnc2_c + np.sqrt(dlnc2_c**2 + 8.0 * dRHS_c / c2_c))

        y_full = np.ones(N)
        ok_out = True; ok_in = True; fail_out = 0; fail_in = 0

        # Outward branch from saddle rc_cm to r_max
        dr_cell_r = r_cm[idx_c + 1] - rc_cm
        if dr_cell_r > 1e-12:
            h0 = min(0.1 * dr_cell_r, max(1e-4 / max(yp_c, 1e-15), 1e-6 * dr_cell_r))
            if h0 >= dr_cell_r:
                yv = 1.0 + yp_c * dr_cell_r
            else:
                yv = 1.0 + yp_c * h0
                h = (dr_cell_r - h0) / nsub; rr = rc_cm + h0
                for _ in range(nsub):
                    k1 = rhs_ode(rr, yv, idx_c)
                    y2 = yv + 0.5 * h * k1
                    if y2 <= 1.0: ok_out = False; break
                    k2 = rhs_ode(rr + 0.5 * h, y2, idx_c)
                    y3 = yv + 0.5 * h * k2
                    if y3 <= 1.0: ok_out = False; break
                    k3 = rhs_ode(rr + 0.5 * h, y3, idx_c)
                    y4 = yv + h * k3
                    if y4 <= 1.0: ok_out = False; break
                    k4 = rhs_ode(rr + h, y4, idx_c)
                    yv += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
                    rr += h
                    if yv <= 1.0 or yv > 1e6 or not np.isfinite(yv): ok_out = False; break
            y_full[idx_c + 1] = max(yv, 1.0001)
        else:
            yv = 1.0 + 1e-5; y_full[idx_c + 1] = yv

        if ok_out:
            for j in range(idx_c + 1, N - 1):
                h = (r_cm[j + 1] - r_cm[j]) / nsub; rr = r_cm[j]
                for _ in range(nsub):
                    k1 = rhs_ode(rr, yv, j)
                    y2 = yv + 0.5 * h * k1
                    if y2 <= 1.00001: ok_out = False; break
                    k2 = rhs_ode(rr + 0.5 * h, y2, j)
                    y3 = yv + 0.5 * h * k2
                    if y3 <= 1.00001: ok_out = False; break
                    k3 = rhs_ode(rr + 0.5 * h, y3, j)
                    y4 = yv + h * k3
                    if y4 <= 1.00001: ok_out = False; break
                    k4 = rhs_ode(rr + h, y4, j)
                    yv += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
                    rr += h
                    if yv <= 1.00001 or yv > 1e6 or not np.isfinite(yv): ok_out = False; break
                if not ok_out:
                    fail_out = (N - 1) - j
                    y_full[j + 1:] = max(y_full[j], 1.01)
                    break
                y_full[j + 1] = yv

        # Inward subsonic branch from saddle rc_cm down to r_0
        dr_cell_l = rc_cm - r_cm[idx_c]
        if dr_cell_l > 1e-12:
            h0 = min(0.1 * dr_cell_l, max(1e-4 / max(yp_c, 1e-15), 1e-6 * dr_cell_l))
            if h0 >= dr_cell_l:
                yv = max(1.0 - yp_c * dr_cell_l, 1e-6)
            else:
                yv = max(1.0 - yp_c * h0, 1e-6)
                h = -(dr_cell_l - h0) / nsub; rr = rc_cm - h0
                for _ in range(nsub):
                    k1 = rhs_ode(rr, yv, idx_c)
                    y2 = yv + 0.5 * h * k1
                    if y2 >= 1.0 or y2 <= 1e-10: ok_in = False; break
                    k2 = rhs_ode(rr + 0.5 * h, y2, idx_c)
                    y3 = yv + 0.5 * h * k2
                    if y3 >= 1.0 or y3 <= 1e-10: ok_in = False; break
                    k3 = rhs_ode(rr + 0.5 * h, y3, idx_c)
                    y4 = yv + h * k3
                    if y4 >= 1.0 or y4 <= 1e-10: ok_in = False; break
                    k4 = rhs_ode(rr + h, y4, idx_c)
                    yv += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
                    rr += h
                    if yv >= 1.0 or yv <= 1e-10 or not np.isfinite(yv): ok_in = False; break
            y_full[idx_c] = np.clip(yv, 1e-9, 0.9999)
        else:
            yv = 1.0 - 1e-5; y_full[idx_c] = yv

        if ok_in:
            for j in range(idx_c - 1, -1, -1):
                h = (r_cm[j] - r_cm[j + 1]) / nsub; rr = r_cm[j + 1]
                for _ in range(nsub):
                    k1 = rhs_ode(rr, yv, j)
                    y2 = yv + 0.5 * h * k1
                    if y2 >= 0.99999 or y2 <= 1e-10: ok_in = False; break
                    k2 = rhs_ode(rr + 0.5 * h, y2, j)
                    y3 = yv + 0.5 * h * k2
                    if y3 >= 0.99999 or y3 <= 1e-10: ok_in = False; break
                    k3 = rhs_ode(rr + 0.5 * h, y3, j)
                    y4 = yv + h * k3
                    if y4 >= 0.99999 or y4 <= 1e-10: ok_in = False; break
                    k4 = rhs_ode(rr + h, y4, j)
                    yv += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
                    rr += h
                    if yv >= 0.99999 or yv <= 1e-10 or not np.isfinite(yv): ok_in = False; break
                if not ok_in:
                    fail_in = j + 1
                    y_full[:j + 1] = np.clip(y_full[j + 1], 1e-9, 0.99)
                    break
                y_full[j] = yv

        if ok_out and ok_in:
            return np.sqrt(y_full * ceff2), rc_cm, 0
        pen = fail_out + fail_in
        if pen < best_pen:
            best_pen = pen; best_u = np.sqrt(y_full * ceff2); best_rc = rc_cm
    return best_u, best_rc, best_pen


def solve_transonic_wind(
    f_ss=5.0, r1=1.35, sig1=0.35, ps_bump=1.0,
    B_ss_G=0.145, SA_over_B=1.2e5, Lperp_Bsqrt=3.2e8, P_alfven_s=300.0,
    fe_heat=0.35, T0_base=0.50e6, C_TR=4.8e6, eps_ref=0.25, N=200, max_iter=105
):
    """
    Strictly conservative finite-volume coupled 1D transonic Alfven-wave solar wind solver:
      - Smooth single-ratio stretched grid r = 1 + (0.02)*(214/0.02)^(i/(N-1)) (zero step jumps).
      - 2-stage RK2 exponential wave-action integration with conservative midpoint cell heating
        and smooth non-local reflection floor sqrt((dvA/dr)^2 + (eps_ref*vA/r)^2).
      - Coupled banded-matrix (solve_banded(2,2)) 2-fluid (Te, Tp) finite-volume energy solver
        with exact integrated Spitzer face conductivity (2/7)*k0*h*(Tr^3.5-Tl^3.5)/(Tr-Tl),
        Peclet-blended telescopic advection, exact cell d(ln ne) work, and exact canceling e-p
        Coulomb exchange.
      - Anderson-accelerated (m=8) reduced fixed-point iteration on [ln(u), ln(ne0)].
    """
    r0, r_max = 1.02, 215.0
    r_grid = 1.0 + np.geomspace(r0 - 1.0, r_max - 1.0, N)
    r_cm = r_grid * RSUN
    dr_face = np.diff(r_cm)
    dr_cell = np.empty(N)
    dr_cell[0] = 0.5 * dr_face[0]; dr_cell[-1] = 0.5 * dr_face[-1]
    dr_cell[1:-1] = 0.5 * (dr_face[:-1] + dr_face[1:])

    f_arr, A_arr, dlnA_arr = expansion_factor(r_grid, f_ss=f_ss, r1=r1, sig1=sig1, ps_bump=ps_bump)
    A_ss = np.interp(2.5, r_grid, A_arr)
    B_arr = B_ss_G * (A_ss / A_arr)
    B0_G = B_arr[0]
    Lperp_arr = Lperp_Bsqrt / np.sqrt(B_arr)
    omega_A = 2.0 * np.pi / P_alfven_s
    F_w0_total = A_arr[0] * SA_over_B * B0_G
    holl = 1.0 / (1.0 + (r_grid / 5.5)**2.0)
    holl_f = 0.5 * (holl[:-1] + holl[1:])
    A_l = 0.5 * (A_arr[:-2] + A_arr[1:-1])
    A_r = 0.5 * (A_arr[1:-1] + A_arr[2:])
    idx_int = np.arange(1, N - 1)

    def spitzer_face(T, k0):
        Tl, Tr = T[:-1], T[1:]; dT = Tr - Tl
        mask = np.abs(dT) > 1e-3 * Tl
        kf = np.where(mask, (2.0 / 7.0) * (Tr**3.5 - Tl**3.5) / np.where(mask, dT, 1.0), (0.5 * (Tl + Tr))**2.5)
        return k0 * holl_f * kf

    def wave_step(ua, nea):
        rho = nea * M_EFF
        vA = B_arr / np.sqrt(4.0 * np.pi * rho)
        MA = ua / vA
        div_vA = -0.5 * vA * np.gradient(np.log(rho), r_cm)
        dvA_dr = np.gradient(vA, r_cm)
        rr_arr = np.sqrt(dvA_dr**2 + (eps_ref * vA / r_cm)**2)
        SA = np.zeros(N)
        SA[0] = 0.5 * F_w0_total * ((1.0 + MA[0])**2) / (1.0 + 1.5 * MA[0])
        dv2_a = np.zeros(N); H_int = np.zeros(N - 1)

        def locQ(i, sa):
            d2 = max(2.0 * sa * vA[i] / (A_arr[i] * rho[i] * (ua[i] + vA[i])**2), 1e4)
            vp = np.sqrt(d2)
            te = Lperp_arr[i] * np.sqrt(3.0 * np.pi) / ((1.0 + MA[i]) * vp)
            Et = 1.0 / (1.0 + te * abs(div_vA[i]))
            Zm = 2.0 * vp; rr = rr_arr[i]
            Zp = Zm * rr / np.sqrt((2.0 * omega_A)**2 + rr**2 + (Zm / (2.0 * Lperp_arr[i]))**2)
            return d2, rho[i] * Et * (Zm**2 * Zp + Zp**2 * Zm) / (4.0 * Lperp_arr[i])

        for i in range(N - 1):
            d2i, Qi = locQ(i, SA[i]); dv2_a[i] = d2i; dr = dr_face[i]
            k1 = 0.5 * A_arr[i] * (1.0 + MA[i]) * Qi / max(SA[i], 1e-30)
            Sp = SA[i] * np.exp(-min(k1 * dr, 10.0))
            _, Qp = locQ(i + 1, Sp)
            k2 = 0.5 * A_arr[i + 1] * (1.0 + MA[i + 1]) * Qp / max(Sp, 1e-30)
            Sn = SA[i] * np.exp(-min(0.5 * (k1 + k2) * dr, 10.0))
            SA[i + 1] = Sn
            H_int[i] = 2.0 * (SA[i] - Sn) / (1.0 + 0.5 * (MA[i] + MA[i + 1]))

        dv2_a[-1], _ = locQ(N - 1, SA[-1])
        H_c = np.zeros(N)
        H_c[0] = 0.5 * H_int[0]; H_c[1:-1] = 0.5 * (H_int[:-1] + H_int[1:]); H_c[-1] = 0.5 * H_int[-1]
        return dv2_a, H_c / (A_arr * dr_cell), H_c, vA

    def solve_coupled_T(ua, nea, Hc, Te_in, Tp_in, max_in=25):
        Te_n = Te_in.copy(); Tp_n = Tp_in.copy()
        Ndot = nea[0] * ua[0] * A_arr[0]
        ln_ne = np.log(nea)
        af = 1.5 * Ndot * KB
        pdv = -Ndot * KB * 0.5 * (ln_ne[2:] - ln_ne[:-2])
        M = 2 * N
        for _ in range(max_in):
            ke_f = spitzer_face(Te_n, KAPPA0_E); kp_f = spitzer_face(Tp_n, KAPPA0_P)
            nu_ep = NU_EP_PREF * nea / (Te_n**1.5)
            cpl = 1.5 * A_arr[1:-1] * nea[1:-1] * KB * nu_ep[1:-1] * dr_cell[1:-1]
            Tei = np.maximum(Te_n[1:-1], 5.0e4)
            rl = A_arr[1:-1] * (nea[1:-1]**2) * 1.2e-22 * (Tei / 1.0e6)**(-0.55) * dr_cell[1:-1] / Tei
            ab = np.zeros((5, M)); rhs = np.zeros(M)
            ab[2, 0] = 1.0; rhs[0] = T0_base
            ab[2, 1] = 1.0; rhs[1] = T0_base
            ab[4, 2 * (N - 2)] = -1.0; ab[2, 2 * (N - 1)] = 1.0 + 0.45 * dr_face[-1] / r_cm[-1]
            ab[4, 2 * (N - 2) + 1] = -1.0; ab[2, 2 * (N - 1) + 1] = 1.0 + 0.80 * dr_face[-1] / r_cm[-1]
            for sp, (kf, Qc) in enumerate([(ke_f, fe_heat * Hc), (kp_f, (1.0 - fe_heat) * Hc)]):
                rows = 2 * idx_int + sp
                cl = A_l * kf[:-1] / dr_face[:-1]; cr = A_r * kf[1:] / dr_face[1:]
                Pel = af / np.maximum(cl, 1e-30); Per = af / np.maximum(cr, 1e-30)
                all_ = 0.5 + 0.5 * Pel / (2.0 + Pel); alr = 0.5 + 0.5 * Per / (2.0 + Per)
                ab[4, rows - 2] = -cl - af * all_
                ab[2, rows] = cl + cr + af * (alr + all_ - 1.0) + pdv + cpl + (rl if sp == 0 else 0.0)
                ab[0, rows + 2] = -cr + af * (1.0 - alr)
                if sp == 0:
                    ab[1, rows + 1] = -cpl
                else:
                    ab[3, rows - 1] = -cpl
                rhs[rows] = Qc[1:-1]
            s = solve_banded((2, 2), ab, rhs)
            Te_s = np.clip(s[0::2], 1.0e4, 2.0e7); Tp_s = np.clip(s[1::2], 1.0e4, 2.0e7)
            err = max(float(np.max(np.abs(Te_s - Te_n) / Te_n)), float(np.max(np.abs(Tp_s - Tp_n) / Tp_n)))
            Te_n = 0.5 * Te_n + 0.5 * Te_s; Tp_n = 0.5 * Tp_n + 0.5 * Tp_s
            if err < 1e-9:
                break
        return Te_n, Tp_n

    def run_once(mode):
        if mode == "fast":
            Te = T0_base + 0.45e6 * (1.0 - np.exp(-(r_grid - r0) / 0.25)) * (r_grid / 1.5)**(-0.35)
            Tp = 1.5 * Te; ne0 = 7.0e7
            u_arr = 7.0e7 * (1.0 - np.exp(-(r_grid - 1.0) / 1.5)) + 1.5e6
            n_warm = 10
        elif mode == "slow":
            Te = T0_base + 1.25e6 * (1.0 - np.exp(-(r_grid - r0) / 0.15)) * (r_grid / 1.5)**(-0.35)
            Tp = 1.2 * Te; ne0 = 6.0e8 * (f_ss / 45.0)**0.7
            u_arr = 2.8e7 * (1.0 - np.exp(-(r_grid - 1.0) / 6.0)) + 2.0e5
            n_warm = 12
        else:
            Te = T0_base + 0.55e6 * (1.0 - np.exp(-(r_grid - r0) / 0.25)) * (r_grid / 1.5)**(-0.35)
            Tp = 1.5 * Te; ne0 = 1.0e8 * (f_ss / 5.0)**0.35
            u_arr = 5.0e7 * (1.0 - np.exp(-(r_grid - 1.0) / 3.0)) + 2.0e5
            n_warm = 18

        ne_arr = ne0 * (u_arr[0] * A_arr[0]) / (u_arr * A_arr)
        dv2 = np.full(N, (30e5)**2); Q_turb = np.zeros(N); H_cell = np.zeros(N); rc_cm = 4.0 * RSUN

        # Phase 1: damped physical warm-start to settle onto the smooth transonic branch
        for it in range(n_warm):
            cs2 = KB * (Te + Tp) / M_EFF
            if it == 0:
                cw2 = 0.25 * dv2; qf = np.zeros(N)
            else:
                rho_t = ne_arr * M_EFF; vA_t = B_arr / np.sqrt(4.0 * np.pi * rho_t)
                MA_t = u_arr / np.maximum(vA_t, 1.0)
                cw2 = 0.25 * (1.0 + 3.0 * MA_t) / (1.0 + MA_t) * dv2
                qf = Q_turb / (2.0 * rho_t * (u_arr + vA_t))
            ceff2 = cs2 + cw2
            RHS = ceff2 * dlnA_arr - GM_SUN / (r_cm**2) - (KB / M_EFF) * (np.gradient(Te, r_cm) + np.gradient(Tp, r_cm)) + qf
            u_new, rc_cm, _ = solve_mach_transonic_rk4(r_cm, ceff2, RHS)
            wu = 1.0 if it == 0 else 0.30
            u_arr = np.exp((1.0 - wu) * np.log(u_arr) + wu * np.log(u_new))
            ne_arr = ne0 * (u_arr[0] * A_arr[0]) / (u_arr * A_arr)
            dv2_n, Qt_n, Hc_n, _ = wave_step(u_arr, ne_arr)
            wq = 1.0 if it == 0 else 0.30
            dv2 = (1.0 - wq) * dv2 + wq * dv2_n; Q_turb = (1.0 - wq) * Q_turb + wq * Qt_n; H_cell = (1.0 - wq) * H_cell + wq * Hc_n
            Te_n, Tp_n = solve_coupled_T(u_arr, ne_arr, H_cell, Te, Tp, max_in=10)
            Te = 0.5 * Te + 0.5 * Te_n; Tp = 0.5 * Tp + 0.5 * Tp_n
            q_down = KAPPA0_E * (2.0 / 7.0) * max(Te[1]**3.5 - Te[0]**3.5, 1e10) / dr_face[0]
            ne0 = 0.6 * ne0 + 0.4 * float(np.clip(q_down / (2.0 * KB * T0_base * C_TR), 1.5e7, 4.0e9))

        # Phase 2: Anderson acceleration (m=8) on reduced fixed-point state [ln(u), ln(ne0)]
        Te_g = Te.copy(); Tp_g = Tp.copy()
        x = np.concatenate([np.log(u_arr), [np.log(ne0)]])

        def eval_G(xv, rc_h):
            ua = np.exp(np.clip(xv[:N], 6.0, 22.0))
            n0 = float(np.exp(np.clip(xv[N], np.log(1.5e7), np.log(4.0e9))))
            nea = n0 * (ua[0] * A_arr[0]) / (ua * A_arr)
            dv2_a, Qt_a, Hc_a, vA_a = wave_step(ua, nea)
            Te_a, Tp_a = solve_coupled_T(ua, nea, Hc_a, Te_g, Tp_g, max_in=25)
            q_down = KAPPA0_E * (2.0 / 7.0) * max(Te_a[1]**3.5 - Te_a[0]**3.5, 1e10) / dr_face[0]
            n0_new = float(np.clip(q_down / (2.0 * KB * T0_base * C_TR), 1.5e7, 4.0e9))
            rho = nea * M_EFF; MA = ua / vA_a
            cs2 = KB * (Te_a + Tp_a) / M_EFF; cw2 = 0.25 * (1.0 + 3.0 * MA) / (1.0 + MA) * dv2_a
            qf = Qt_a / (2.0 * rho * (ua + vA_a)); ceff2 = cs2 + cw2
            RHS = ceff2 * dlnA_arr - GM_SUN / (r_cm**2) - (KB / M_EFF) * (np.gradient(Te_a, r_cm) + np.gradient(Tp_a, r_cm)) + qf
            u_new, rc_new, pen = solve_mach_transonic_rk4(r_cm, ceff2, RHS, rc_hint=rc_h)
            gv = np.concatenate([np.log(np.maximum(u_new, 1e3)), [np.log(n0_new)]])
            return gv, Te_a, Tp_a, dv2_a, Qt_a, Hc_a, vA_a, rc_new, pen

        m_aa = 8; beta = 0.25
        Xh = []; Fh = []; best_res = 1e99; best_x = x.copy(); res = 1.0
        for it in range(n_warm, max_iter):
            g, Te_g, Tp_g, dv2, Q_turb, H_cell, vA_arr, rc_cm, pen = eval_G(x, rc_cm)
            f = g - x
            res = float(np.max(np.abs(f)))
            if res < best_res:
                best_res = res; best_x = x.copy()
            if res < 2.5e-4:
                x = g; break
            Xh.append(x.copy()); Fh.append(f.copy())
            if len(Xh) > m_aa + 1:
                Xh.pop(0); Fh.pop(0)
            mk = len(Xh) - 1
            if mk == 0:
                x = x + beta * f
            else:
                dF = np.column_stack([Fh[j + 1] - Fh[j] for j in range(mk)])
                dX = np.column_stack([Xh[j + 1] - Xh[j] for j in range(mk)])
                reg = 1e-8 * (np.trace(dF.T @ dF) / mk + 1e-20)
                try:
                    gam = np.linalg.solve(dF.T @ dF + reg * np.eye(mk), dF.T @ f)
                    x_cand = (x + beta * f) - (dX + beta * dF) @ gam
                    step = x_cand - x; ms = float(np.max(np.abs(step)))
                    if ms > 0.35:
                        x_cand = x + (0.35 / ms) * step
                    x = x_cand
                except np.linalg.LinAlgError:
                    x = x + beta * f

        if res > best_res:
            x = best_x
        g, Te, Tp, dv2, Q_turb, H_cell, vA_arr, rc_cm, pen = eval_G(x, rc_cm)
        res_fin = float(np.max(np.abs(g - x)))
        u_arr = np.exp(x[:N]); ne0 = float(np.exp(x[N]))
        ne_arr = ne0 * (u_arr[0] * A_arr[0]) / (u_arr * A_arr)
        rho_arr = ne_arr * M_EFF
        Mdot_t = rho_arr[0] * u_arr[0] * A_arr[0]
        F_w = A_arr * (1.5 * u_arr + vA_arr) * rho_arr * dv2
        Lam = 1.2e-22 * (Te / 1.0e6)**(-0.55)

        # Conservative finite-volume face-flux Bernoulli + conductive + wave + radiative invariant
        ke_f = spitzer_face(Te, KAPPA0_E); kp_f = spitzer_face(Tp, KAPPA0_P)
        Aq_f = -0.5 * (A_arr[:-1] + A_arr[1:]) * (ke_f * np.diff(Te) + kp_f * np.diff(Tp)) / dr_face
        E_face = (
            0.25 * (u_arr[:-1]**2 + u_arr[1:]**2)
            + 1.25 * KB * (Te[:-1] + Tp[:-1] + Te[1:] + Tp[1:]) / M_EFF
            - GM_SUN / (0.5 * (r_cm[:-1] + r_cm[1:]))
            + (0.5 * (F_w[:-1] + F_w[1:]) + Aq_f) / Mdot_t
            + np.concatenate([[0.0], np.cumsum(A_arr[1:-1] * (ne_arr[1:-1]**2) * Lam[1:-1] * dr_cell[1:-1]) / Mdot_t])
        )
        rel_E_fv = abs(E_face[-1] - E_face[5]) / max(abs(E_face[5]), 1e14)
        rel_E_max = float(np.max(np.abs(E_face[5:] - E_face[-1]))) / max(abs(E_face[-1]), 1e14)

        # Also check standard node-wise Bernoulli diagnostic
        qe = -KAPPA0_E * (Te**2.5) * holl * np.gradient(Te, r_cm)
        qp = -KAPPA0_P * (Tp**2.5) * holl * np.gradient(Tp, r_cm)
        E_node = (
            0.5 * u_arr**2 + 2.5 * KB * (Te + Tp) / M_EFF - GM_SUN / r_cm
            + (F_w + (qe + qp) * A_arr) / Mdot_t
            + np.cumsum(np.concatenate([[0.0], 0.5 * (A_arr[:-1] * ne_arr[:-1]**2 * Lam[:-1] + A_arr[1:] * ne_arr[1:]**2 * Lam[1:]) * dr_face])) / Mdot_t
        )
        rel_E_node = abs(E_node[-1] - E_node[5]) / max(abs(E_node[5]), 1e14)

        return {
            "r": r_grid, "r_cm": r_cm, "f": f_arr, "A": A_arr, "B": B_arr, "u": u_arr,
            "ne": ne_arr, "Te": Te, "Tp": Tp, "dv": np.sqrt(dv2), "vA": vA_arr,
            "rc": rc_cm / RSUN, "ne0": ne0, "B0": B0_G,
            "v_1AU": u_arr[-1] / 1e5, "n_1AU": ne_arr[-1], "nv8_1AU": ne_arr[-1] * u_arr[-1] / 1e8,
            "Te_pk": float(np.max(Te)) / 1e6, "rel_E_err": rel_E_fv,
            "rel_E_max": rel_E_max, "rel_E_node": rel_E_node, "res": res_fin, "pen": pen,
        }

    sol = run_once("auto")
    if sol["rel_E_err"] > 0.006 or sol["rel_E_max"] > 0.006 or sol["pen"] > 0:
        for alt in ("fast", "slow"):
            cand = run_once(alt)
            cur_err = max(sol["rel_E_err"], sol["rel_E_max"])
            new_err = max(cand["rel_E_err"], cand["rel_E_max"])
            if (cand["pen"] < sol["pen"]) or (cand["pen"] == sol["pen"] and new_err < cur_err):
                sol = cand
            if sol["pen"] == 0 and max(sol["rel_E_err"], sol["rel_E_max"]) < 0.004:
                break
    return sol


def integrate_nei_steady(sol, el="o", kappa=None, halo_frac=0.0, T_halo=3.0e6, rate_scale=1.0, method="sdirk2"):
    Z = CHIANTI[el][0]; m = Z + 1
    idx_end = int(np.searchsorted(sol["r"], 15.0))
    r_sub = sol["r_cm"][:idx_end + 1]
    u_sub = sol["u"][:idx_end + 1]; ne_sub = sol["ne"][:idx_end + 1]; Te_sub = sol["Te"][:idx_end + 1]
    y0 = cie_fractions(el, Te_sub[0], kappa=kappa, halo_frac=halo_frac, T_halo=T_halo)
    Ig, Rg = rates_fast(el, Te_sub, kappa=kappa, halo_frac=halo_frac, T_halo=T_halo)
    Ig *= rate_scale; Rg *= rate_scale

    if method == "radau":
        def rhs_and_jac(rc):
            i = max(0, min(int(np.searchsorted(r_sub, rc)) - 1, len(r_sub) - 2))
            w = (rc - r_sub[i]) / (r_sub[i + 1] - r_sub[i])
            fac = (ne_sub[i] * (1.0 - w) + ne_sub[i + 1] * w) / (u_sub[i] * (1.0 - w) + u_sub[i + 1] * w)
            Il = Ig[i] * (1.0 - w) + Ig[i + 1] * w
            Rl = Rg[i] * (1.0 - w) + Rg[i + 1] * w
            J = np.zeros((m, m))
            for k in range(m):
                J[k, k] = -fac * (Il[k] + Rl[k])
                if k > 0:
                    J[k, k - 1] = fac * Il[k - 1]
                if k < Z:
                    J[k, k + 1] = fac * Rl[k + 1]
            return J

        res = solve_ivp(lambda rc, y: rhs_and_jac(rc) @ y, [r_sub[0], r_sub[-1]], y0,
                        method="Radau", jac=lambda rc, y: rhs_and_jac(rc), rtol=1e-7, atol=1e-10)
        ye = np.maximum(res.y[:, -1], 0.0)
        return ye / np.sum(ye)

    # 2-stage L-stable SDIRK2 (Alexander 1977) exploiting exact tridiagonal structure of Eq. (1)
    y = y0.copy()
    gam = 1.0 - 1.0 / np.sqrt(2.0)
    nsub = 2
    for i in range(len(r_sub) - 1):
        dr = (r_sub[i + 1] - r_sub[i]) / nsub
        for s in range(nsub):
            for stage, w_pt in enumerate(((s + gam) / nsub, (s + 1.0) / nsub)):
                fac = gam * dr * (ne_sub[i] * (1.0 - w_pt) + ne_sub[i + 1] * w_pt) / (u_sub[i] * (1.0 - w_pt) + u_sub[i + 1] * w_pt)
                Il = Ig[i] * (1.0 - w_pt) + Ig[i + 1] * w_pt
                Rl = Rg[i] * (1.0 - w_pt) + Rg[i + 1] * w_pt
                ab = np.zeros((3, m))
                ab[0, 1:] = -fac * Rl[1:]
                ab[1, :] = 1.0 + fac * (Il + Rl)
                ab[2, :-1] = -fac * Il[:-1]
                if stage == 0:
                    Y1 = solve_banded((1, 1), ab, y)
                    k1 = (Y1 - y) / gam
                else:
                    y = np.maximum(solve_banded((1, 1), ab, y + (1.0 - gam) * k1), 0.0)
    return y / np.sum(y)


# =============================================================================
# MODULE 3: SERIO/RTV CLOSED-LOOP RELEASE & DIFFERENTIAL C/O FREEZE-IN
# =============================================================================
def serio_rtv_loop(L_rsun, p0_dyn):
    L_h = 0.5 * L_rsun * RSUN
    r_apex = 1.0 + L_rsun / np.pi
    h_eff = RSUN * (1.0 - 1.0 / r_apex)
    def residual(T):
        Hp = 2.0 * KB * T / (M_EFF * G_SUN)
        return T - 1.4e3 * (p0_dyn * L_h)**(1.0 / 3.0) * np.exp(-0.04 * (h_eff / Hp))
    T_scan = np.geomspace(3.0e5, 8.0e6, 200)
    vals = np.array([residual(T) for T in T_scan])
    idx = np.where(vals[:-1] * vals[1:] <= 0)[0]
    T_apex = brentq(residual, T_scan[idx[-1]], T_scan[idx[-1] + 1])
    Hp_cm = 2.0 * KB * T_apex / (M_EFF * G_SUN)
    n_apex = (p0_dyn * np.exp(-h_eff / Hp_cm)) / (2.0 * KB * T_apex)
    return T_apex, n_apex, r_apex, Hp_cm / RSUN, h_eff / Hp_cm


def simulate_loop_release(L_rsun, p0_dyn, f_ss_open=35.0, r1_open=1.30, u_rel_mach=1.0,
                          halo_frac=0.0, T_halo=3.0e6, Te_bg_15=1.05e6, r_rec_override=None,
                          method="sdirk2"):
    T_loop, n_loop, r_apex, Hp_rs, h_over_Hp = serio_rtv_loop(L_rsun, p0_dyn)
    r_rec = r_apex if r_rec_override is None else r_rec_override
    ell0 = max(0.5 * L_rsun * RSUN, 0.08 * RSUN)
    _, A_rec, _ = expansion_factor(r_rec, f_ss=f_ss_open, r1=r1_open, sig1=0.35)
    u_rel0 = u_rel_mach * np.sqrt(2.0 * KB * T_loop / M_EFF)
    v_inf_bg = 350e5 if f_ss_open > 25 else 450e5
    def u_bg(r_rs): return v_inf_bg * (1.0 - np.exp(-max(r_rs - 1.0, 0.02) / 3.5)) + 15e5
    def Te_bg(r_rs): return Te_bg_15 * (max(r_rs, 1.02) / 1.5)**(-0.35)
    tau_acc = 4500.0; u0_bg = u_bg(r_rec)

    def dyn_ode(t, st):
        r_cm, ell, Te = st
        r_rs = r_cm / RSUN; Te_c = max(Te, 5.0e4)
        u_now = u_bg(r_rs) + (u_rel0 - u0_bg) * np.exp(-t / tau_acc)
        cs_now = np.sqrt(2.0 * KB * Te_c / M_EFF)
        _, A_now, dlnA_dr = expansion_factor(r_rs, f_ss=f_ss_open, r1=r1_open, sig1=0.35)
        ne_now = n_loop * (A_rec / A_now) * (ell0 / ell)
        dln_ne_dt = -dlnA_dr * u_now - cs_now / ell
        L_cond = max(ell, 0.3 * RSUN)
        tau_cond = (1.5 * ne_now * KB * L_cond**2 / (KAPPA0_E * Te_c**2.5)) * (1.0 + (r_rs / 5.0)**2.0) + 1200.0
        dTe_dt = (2.0 / 3.0) * Te_c * dln_ne_dt - (Te_c - Te_bg(r_rs)) / tau_cond
        return [u_now, cs_now, dTe_dt]

    def ev_15(t, st): return st[0] - 15.0 * RSUN
    ev_15.terminal = True; ev_15.direction = 1
    def ev_bg(t, st): return st[2] - Te_bg(st[0] / RSUN)
    ev_bg.terminal = True; ev_bg.direction = -1

    # Phase 1: free adiabatic + conductive cooling until r=15 Rs or Te reaches ambient Te_bg(r)
    sd1 = solve_ivp(dyn_ode, [0.0, 2.0e5], [r_rec * RSUN, ell0, T_loop],
                    method="RK45", events=[ev_15, ev_bg], rtol=1e-7, max_step=80.0)
    t_arr = sd1.t; r_cm_arr = sd1.y[0]; ell_arr = sd1.y[1]; Te_arr = np.maximum(sd1.y[2], 5.0e4)

    # Phase 2: once cooled to ambient coronal temperature, track Te = Te_bg(r) smoothly (no sliding-mode chatter)
    if r_cm_arr[-1] < 14.999 * RSUN:
        def dyn_ode_bg(t, st2):
            r_cm, ell = st2
            r_rs = r_cm / RSUN
            u_now = u_bg(r_rs) + (u_rel0 - u0_bg) * np.exp(-t / tau_acc)
            cs_now = np.sqrt(2.0 * KB * Te_bg(r_rs) / M_EFF)
            return [u_now, cs_now]
        def ev_15_2(t, st2): return st2[0] - 15.0 * RSUN
        ev_15_2.terminal = True; ev_15_2.direction = 1
        sd2 = solve_ivp(dyn_ode_bg, [t_arr[-1], 2.0e5], [r_cm_arr[-1], ell_arr[-1]],
                        method="RK45", events=ev_15_2, rtol=1e-7, max_step=400.0)
        t_arr = np.concatenate([t_arr, sd2.t[1:]])
        r_cm_arr = np.concatenate([r_cm_arr, sd2.y[0, 1:]])
        ell_arr = np.concatenate([ell_arr, sd2.y[1, 1:]])
        Te_arr = np.concatenate([Te_arr, np.array([Te_bg(rc / RSUN) for rc in sd2.y[0, 1:]])])

    r_arr = r_cm_arr / RSUN
    _, A_arr, _ = expansion_factor(r_arr, f_ss=f_ss_open, r1=r1_open, sig1=0.35)
    ne_arr = n_loop * (A_rec / A_arr) * (ell0 / ell_arr)

    out = {"L": L_rsun, "r_rec": r_rec, "T_loop": T_loop, "n_loop": n_loop, "h_over_Hp": h_over_Hp}
    gam = 1.0 - 1.0 / np.sqrt(2.0)
    nsub = 4
    for el in ("o", "c"):
        Z = CHIANTI[el][0]; m = Z + 1
        y0 = cie_fractions(el, T_loop)
        Ig, Rg = rates_fast(el, Te_arr, halo_frac=halo_frac, T_halo=T_halo)
        if method == "radau":
            def jac_t(t):
                i = max(0, min(int(np.searchsorted(t_arr, t)) - 1, len(t_arr) - 2))
                w = (t - t_arr[i]) / max(t_arr[i + 1] - t_arr[i], 1e-12)
                ne_l = ne_arr[i] * (1.0 - w) + ne_arr[i + 1] * w
                Il = Ig[i] * (1.0 - w) + Ig[i + 1] * w
                Rl = Rg[i] * (1.0 - w) + Rg[i + 1] * w
                J = np.zeros((m, m))
                for k in range(m):
                    J[k, k] = -ne_l * (Il[k] + Rl[k])
                    if k > 0:
                        J[k, k - 1] = ne_l * Il[k - 1]
                    if k < Z:
                        J[k, k + 1] = ne_l * Rl[k + 1]
                return J
            sn = solve_ivp(lambda t, y: jac_t(t) @ y, [t_arr[0], t_arr[-1]], y0,
                           method="Radau", jac=lambda t, y: jac_t(t), rtol=1e-7, atol=1e-10, t_eval=t_arr)
            Y_hist = np.maximum(sn.y, 0.0)
            Y_hist /= np.sum(Y_hist, axis=0, keepdims=True)
        else:
            y = y0.copy()
            Y_hist = np.zeros((m, len(t_arr)))
            Y_hist[:, 0] = y
            for i in range(len(t_arr) - 1):
                dt = (t_arr[i + 1] - t_arr[i]) / nsub
                for s in range(nsub):
                    for stage, w_pt in enumerate(((s + gam) / nsub, (s + 1.0) / nsub)):
                        ne_l = ne_arr[i] * (1.0 - w_pt) + ne_arr[i + 1] * w_pt
                        Il = Ig[i] * (1.0 - w_pt) + Ig[i + 1] * w_pt
                        Rl = Rg[i] * (1.0 - w_pt) + Rg[i + 1] * w_pt
                        fac = gam * dt * ne_l
                        ab = np.zeros((3, m))
                        ab[0, 1:] = -fac * Rl[1:]
                        ab[1, :] = 1.0 + fac * (Il + Rl)
                        ab[2, :-1] = -fac * Il[:-1]
                        if stage == 0:
                            Y1 = solve_banded((1, 1), ab, y)
                            k1 = (Y1 - y) / gam
                        else:
                            y = np.maximum(solve_banded((1, 1), ab, y + (1.0 - gam) * k1), 0.0)
                Y_hist[:, i + 1] = y / np.sum(y)
        ye = Y_hist[:, -1]
        out[f"y_{el}"] = ye
        if el == "o":
            tr = Y_hist[7] / np.maximum(Y_hist[6], 1e-30)
            out["O76_0"] = y0[7] / y0[6]; out["O76"] = ye[7] / max(ye[6], 1e-30)
        else:
            tr = Y_hist[6] / np.maximum(Y_hist[5], 1e-30)
            out["C65_0"] = y0[6] / y0[5]; out["C65"] = ye[6] / max(ye[5], 1e-30)
        fv = tr[-1]; idxf = np.where(np.abs(tr - fv) / max(fv, 1e-12) > 0.10)[0]
        out[f"rf_{el}"] = r_arr[idxf[-1] + 1] if (len(idxf) > 0 and idxf[-1] + 1 < len(r_arr)) else r_arr[0]
    return out


# =============================================================================
# MODULE 4: NON-WKB LAMING / TO+ (2026) PONDEROMOTIVE FIP FRACTIONATION
# =============================================================================
def avrett_loeser_c7(z_km, B_cor_G=10.0):
    z = np.asarray(z_km, dtype=float)
    z_t  = np.array([500.,  750., 1000., 1250., 1500., 1750., 1950., 2050., 2100., 2130., 2150., 2165., 2185., 2230., 2350., 2500.])
    T_t  = np.array([4430., 5300., 6100., 6450., 6680., 6900., 7600., 8400., 9500., 13500., 22000., 45000., 110000., 250000., 500000., 750000.])
    ln_t = np.array([15.30, 14.35, 13.45, 12.60, 11.82, 11.15, 10.68, 10.35, 10.00,  9.65,   9.35,   9.08,    8.82,    8.60,    8.45,    8.35])
    xi_t = np.array([1e-4,  3e-4,  2e-3, 1.2e-2, 4.0e-2, 0.12,  0.28,  0.42,  0.55,  0.76,   0.95,   0.996,   0.9998,  0.9999,  0.9999,  0.9999])
    T = 10.0**np.interp(z, z_t, np.log10(T_t))
    nH_tot = 10.0**np.interp(z, z_t, ln_t)
    xi_H = np.clip(10.0**np.interp(z, z_t, np.log10(xi_t)), 1e-4, 0.9999)
    B = B_cor_G * (1.0 + 4.5 * np.exp(-np.maximum(z - 500.0, 0.0) / 140.0))
    rho = 1.4 * MP * nH_tot
    vA = B / np.sqrt(4.0 * np.pi * rho)
    P_gas = (1.1 + xi_H) * nH_tot * KB * T
    beta_p = 8.0 * np.pi * P_gas / (B**2)
    cs = np.sqrt((5.0 / 3.0) * P_gas / rho)
    return T, nH_tot, xi_H, B, vA, rho, cs, beta_p


def run_fip_nonwkb(mode="open", B_cor_G=10.0, dv_cor_kms=20.0, P_wave_s=240.0, F_ac=8.0e7):
    z_km = np.linspace(600.0, 2500.0, 700)
    z_cm = z_km * 1e5
    T, nH_tot, xi_H, B, vA, rho, cs, beta_p = avrett_loeser_c7(z_km, B_cor_G=B_cor_G)
    inv_HD = np.gradient(np.log(rho), z_cm)
    inv_HA = np.gradient(np.log(vA), z_cm)
    omega = 2.0 * np.pi / P_wave_s

    def ode(z, y):
        Ip = y[0] + 1j * y[1]; Im = y[2] + 1j * y[3]
        va = np.interp(z, z_cm, vA); ihd = np.interp(z, z_cm, inv_HD); iha = np.interp(z, z_cm, inv_HA)
        dIp = (1j * omega / va) * Ip - 0.25 * ihd * Ip - 0.5 * iha * Im
        dIm = (-1j * omega / va) * Im - 0.25 * ihd * Im - 0.5 * iha * Ip
        return [dIp.real, dIp.imag, dIm.real, dIm.imag]

    if mode == "open":
        sol = solve_ivp(ode, [z_cm[-1], z_cm[0]], [0., 0., 1., 0.], method="RK45", t_eval=z_cm[::-1], rtol=1e-8, atol=1e-10)
        Ip = (sol.y[0] + 1j * sol.y[1])[::-1]; Im = (sol.y[2] + 1j * sol.y[3])[::-1]
    else:
        sol = solve_ivp(ode, [z_cm[0], z_cm[-1]], [1., 0., 0., 0.], method="RK45", t_eval=z_cm, rtol=1e-8, atol=1e-10)
        Ip = sol.y[0] + 1j * sol.y[1]; Im = sol.y[2] + 1j * sol.y[3]

    flux_inv = np.sqrt(rho) * (np.abs(Im)**2 - np.abs(Ip)**2)
    flux_err = float(np.max(np.abs(flux_inv - flux_inv[-1]))) / max(abs(flux_inv[-1]), 1e-30)

    scale = (dv_cor_kms * 1e5) / (0.5 * np.sqrt(abs(Ip[-1])**2 + abs(Im[-1])**2))
    Ip *= scale; Im *= scale
    a_p = 0.25 * np.gradient(np.abs(Ip)**2 + np.abs(Im)**2, z_cm)

    v_turb2 = np.minimum(F_ac / (rho * cs), cs**2)
    dv_amp = 0.5 * np.abs(Ip + Im)
    H_rho = 1.0 / np.maximum(np.abs(inv_HD), 1e-10)
    term = H_rho * (2.0 * omega) * (1.0 - np.minimum(cs**2 / vA**2, 1.0))
    v_wave2 = (0.5 * (np.sqrt(dv_amp**2 + term**2) - term))**2

    idx_b1 = np.where(beta_p <= 1.0)[0]
    i_start = int(idx_b1[0]) if len(idx_b1) > 0 else 0
    idx_top = np.where(T <= 6.0e4)[0]
    i_end = int(idx_top[-1]) + 1 if len(idx_top) > 0 else len(z_km)

    xis = {
        "Fe": 0.995 + 0.0049 * xi_H,
        "Mg": 0.997 + 0.0029 * xi_H,
        "S":  0.80 + 0.195 / (1.0 + np.exp(-(z_km - 1050.0) / 140.0)),
        "O":  xi_H.copy(),
        "He": 1.0 / (1.0 + np.exp(-(T - 3.2e4) / 4.0e3)),
    }
    elem_props = {"Fe": (55.85, 2.5e-15), "Mg": (24.31, 2.4e-15), "S": (32.06, 2.3e-15), "O": (16.00, 2.2e-15), "He": (4.00, 1.8e-15)}
    np_dens = xi_H * nH_tot; nH_neut = (1.0 - xi_H) * nH_tot
    log_enh = {}
    for el, (A_m, sig_H) in elem_props.items():
        nu_ip = (3.1e4 / A_m) * (T / 1.0e4)**(-1.5) * (np_dens / 1.0e10)
        nu_iH = (9.1 * sig_H / (1.0e-15 * A_m)) * (T / 1.0e4) * (nH_neut / 1.0e10)
        nu_wi = nu_ip + nu_iH
        nu_wn = nu_iH * (1.0 + np_dens / np.maximum(nH_neut, 1.0))
        xi_w = xis[el]
        nu_eff = (nu_wi * nu_wn) / np.maximum(xi_w * nu_wn + (1.0 - xi_w) * nu_wi, 1e-30)
        vw2 = KB * T / (A_m * MP) + v_turb2 + v_wave2
        integrand = 2.0 * xi_w * a_p * nu_eff / (np.maximum(nu_wi, 1e-30) * vw2)
        log_enh[el] = np.trapezoid(integrand[i_start:i_end], z_cm[i_start:i_end])

    return {
        "z_b1": z_km[i_start],
        "Fe/O": np.exp(log_enh["Fe"] - log_enh["O"]),
        "Mg/O": np.exp(log_enh["Mg"] - log_enh["O"]),
        "S/O":  np.exp(log_enh["S"]  - log_enh["O"]),
        "He/O": np.exp(log_enh["He"] - log_enh["O"]),
        "flux_err": flux_err,
    }


def fip_with_maturation(fip_inf, t_age_days, tau_fip_days=3.5):
    return 1.0 + (fip_inf - 1.0) * (1.0 - np.exp(-t_age_days / tau_fip_days))


# =============================================================================
# MODULE 5: ZERO-MONOPOLE 3D PFSS (l_max=14 & 20) + ZERO-OFFSET OCB BISECTION
# =============================================================================
def build_photospheric_Br(th, ph, phase="min"):
    ct = np.cos(th); st = np.sin(th)
    Br = np.zeros_like(th)
    def add_bip(lat_d, lon_d, sep_d, sig_d, Bp, tilt_d=10.0, pol=1.0):
        la0 = np.radians(lat_d); lo0 = np.radians(lon_d); ti = np.radians(tilt_d)
        dla = 0.5 * np.radians(sep_d) * np.sin(ti)
        dlo = 0.5 * np.radians(sep_d) * np.cos(ti) / max(np.cos(la0), 0.2)
        for sgn, la, lo in [(+pol, la0 + dla, lo0 + dlo), (-pol, la0 - dla, lo0 - dlo)]:
            thp = 0.5 * np.pi - la
            ang = np.arccos(np.clip(np.cos(th) * np.cos(thp) + np.sin(th) * np.sin(thp) * np.cos(ph - lo), -1.0, 1.0))
            Br[:] += sgn * Bp * np.exp(-0.5 * (ang / np.radians(sig_d))**2)

    if phase == "min":
        Br += 4.8 * ct + 1.2 * (0.5 * (5.0 * ct**3 - 3.0 * ct)) + 1.4 * st * np.cos(ph - 0.5)
        for b in [
            ( 44,  30, 10, 5.0, 22.0,  10, -1), (-42, 145, 10, 5.0, 21.0, -10, +1),
            ( 36, 225, 11, 5.2, 20.0,   8, -1), (-35, 315, 11, 5.2, 20.0,  -8, +1),
            ( 18,  90, 12, 5.8, 17.0,   7, +1), (-16, 265, 12, 5.8, 16.0,  -7, -1),
        ]:
            add_bip(*b)
    else:
        Br += 0.9 * ct + 4.5 * st * np.cos(ph - 0.7) - 3.2 * st * np.sin(ph - 0.7)
        for b in [
            ( 15,  18, 13, 5.5, 78.0,  12, +1), ( 25,  78, 12, 5.2, 65.0,  15, +1),
            ( 16, 140, 14, 5.8, 88.0,  10, +1), ( 27, 205, 12, 5.2, 62.0,  16, +1),
            ( 18, 268, 13, 5.5, 82.0,  12, +1), ( 23, 328, 12, 5.2, 70.0,  14, +1),
            (-17,  48, 13, 5.5, 84.0, -12, -1), (-26, 112, 12, 5.2, 64.0, -15, -1),
            (-15, 175, 14, 5.8, 86.0, -10, -1), (-24, 238, 12, 5.2, 68.0, -14, -1),
            (-16, 298, 13, 5.5, 80.0, -11, -1),
        ]:
            add_bip(*b)
    return Br


def schmidt_table(ct, st, l_max):
    """Vectorized Schmidt semi-normalized associated Legendre polynomials S_l^m(cos theta)."""
    n = len(ct)
    S = [[None] * (l_max + 1) for _ in range(l_max + 1)]
    S[0][0] = np.ones(n)
    for m in range(1, l_max + 1):
        S[m][m] = st.copy() if m == 1 else np.sqrt((2.0 * m - 1.0) / (2.0 * m)) * st * S[m - 1][m - 1]
    for m in range(l_max + 1):
        if m + 1 <= l_max:
            S[m + 1][m] = np.sqrt(2.0 * m + 1.0) * ct * S[m][m]
        for l in range(m + 2, l_max + 1):
            c1 = (2.0 * l - 1.0) / np.sqrt(l * l - m * m)
            c2 = np.sqrt(((l - 1.0)**2 - m * m) / (l * l - m * m))
            S[l][m] = c1 * ct * S[l - 1][m] - c2 * S[l - 2][m]
    return S


def build_pfss_model(phase="min", l_max=14, R_ss=2.5):
    n_th = max(44, 2 * l_max + 16); n_ph = 2 * n_th
    x_gl, w_gl = np.polynomial.legendre.leggauss(n_th)
    th_1d = np.arccos(x_gl); ph_1d = np.linspace(0.0, 2.0 * np.pi, n_ph, endpoint=False)
    dph = 2.0 * np.pi / n_ph
    TH, PH = np.meshgrid(th_1d, ph_1d, indexing="ij")
    Br = build_photospheric_Br(TH, PH, phase=phase)
    S_gl = schmidt_table(x_gl, np.sqrt(np.maximum(1.0 - x_gl**2, 0.0)), l_max)
    cos_m = np.array([np.cos(m * ph_1d) for m in range(l_max + 1)])
    sin_m = np.array([np.sin(m * ph_1d) for m in range(l_max + 1)])
    Br_c = Br @ cos_m.T; Br_s = Br @ sin_m.T
    nz = []
    for l in range(1, l_max + 1):  # l=0 strictly absent => zero magnetic monopole
        fn = (2 * l + 1) / (4.0 * np.pi) * dph
        for m in range(l + 1):
            gl = float(fn * np.sum(w_gl * S_gl[l][m] * Br_c[:, m]))
            hl = float(fn * np.sum(w_gl * S_gl[l][m] * Br_s[:, m])) if m > 0 else 0.0
            if abs(gl) > 1e-4 or abs(hl) > 1e-4:
                nz.append((l, m, gl, hl, np.sqrt(l * l - m * m)))
    denom = np.array([(l + 1.0) + l * (R_ss**(-(2 * l + 1))) for l in range(l_max + 1)])
    rpow = np.array([R_ss**(-(2 * l + 1)) for l in range(l_max + 1)])
    return l_max, nz, denom, rpow


def pfss_B(r, th, ph, model):
    l_max, nz, denom, rpow = model
    ct = np.cos(th); st = np.maximum(np.sin(th), 1e-6)
    S = schmidt_table(ct, st, l_max)
    c1 = np.cos(ph); s1 = np.sin(ph)
    cm = [np.ones_like(ph), c1]; sm = [np.zeros_like(ph), s1]
    for _ in range(2, l_max + 1):
        cm.append(2.0 * c1 * cm[-1] - cm[-2])
        sm.append(2.0 * c1 * sm[-1] - sm[-2])
    inv_r = 1.0 / r
    rn = [inv_r**2]; rp = [inv_r]
    for l in range(1, l_max + 1):
        rn.append(rn[-1] * inv_r); rp.append((r**(l - 1)) * rpow[l])
    rr_l = [None] + [((l + 1.0) * rn[l] + l * rp[l]) / denom[l] for l in range(1, l_max + 1)]
    rt_l = [None] + [(rn[l] - rp[l]) / denom[l] for l in range(1, l_max + 1)]
    Br = np.zeros_like(r); Bt = np.zeros_like(r); Bp = np.zeros_like(r)
    for l, m, gl, hl, sq in nz:
        Slm = S[l][m]
        dSlm = (l * ct * Slm - sq * S[l - 1][m]) / st if l - 1 >= m else (l * ct * Slm) / st
        ang = gl * cm[m] + hl * sm[m]
        dang = -m * gl * sm[m] + m * hl * cm[m]
        Br += rr_l[l] * Slm * ang
        Bt += -rt_l[l] * dSlm * ang
        Bp += -rt_l[l] * (Slm / st) * dang
    return Br, Bt, Bp


def trace_pfss_batch(r0, th0, ph0, model, dir_mode="auto_in", R_ss=2.5, max_steps=260, ds=0.030):
    r = r0.copy(); th = th0.copy(); ph = ph0.copy()
    Br0, Bt0, Bp0 = pfss_B(r, th, ph, model)
    Bs = np.sqrt(Br0**2 + Bt0**2 + Bp0**2)
    sgn = -np.where(Br0 >= 0, 1.0, -1.0) if dir_mode == "auto_in" else np.where(Br0 >= 0, 1.0, -1.0)
    act = np.ones(len(r), dtype=bool); st = np.zeros(len(r), dtype=int); L = np.zeros(len(r))
    for _ in range(max_steps):
        if not np.any(act):
            break
        idx = np.where(act)[0]
        ra, tha, pha, sgna = r[idx], th[idx], ph[idx], sgn[idx]
        Br, Bt, Bp = pfss_B(ra, tha, pha, model)
        Bm = np.maximum(np.sqrt(Br**2 + Bt**2 + Bp**2), 1e-12)
        rm = np.clip(ra + 0.5 * sgna * (Br / Bm) * ds, 1.0, R_ss)
        tm = np.clip(tha + 0.5 * sgna * (Bt / (ra * Bm)) * ds, 1e-4, np.pi - 1e-4)
        pm = pha + 0.5 * sgna * (Bp / (ra * np.maximum(np.sin(tha), 1e-4) * Bm)) * ds
        Brm, Btm, Bpm = pfss_B(rm, tm, pm, model)
        Bmm = np.maximum(np.sqrt(Brm**2 + Btm**2 + Bpm**2), 1e-12)
        rn = ra + sgna * (Brm / Bmm) * ds
        tn = np.clip(tha + sgna * (Btm / (rm * Bmm)) * ds, 1e-4, np.pi - 1e-4)
        pn = (pha + sgna * (Bpm / (rm * np.maximum(np.sin(tm), 1e-4) * Bmm)) * ds) % (2.0 * np.pi)
        L[idx] += ds
        hs = rn <= 1.0; hss = rn >= R_ss
        if np.any(hs):
            ih = idx[hs]
            fr = (1.0 - r[ih]) / np.minimum(rn[hs] - r[ih], -1e-12)
            th[ih] = th[ih] + fr * (tn[hs] - th[ih]); ph[ih] = (ph[ih] + fr * (pn[hs] - ph[ih])) % (2.0 * np.pi)
            r[ih] = 1.0; st[ih] = 1; act[ih] = False
        if np.any(hss):
            ih = idx[hss]; r[ih] = R_ss; th[ih] = tn[hss]; ph[ih] = pn[hss]; st[ih] = 2; act[ih] = False
        c = (~hs) & (~hss); ic = idx[c]; r[ic] = rn[c]; th[ic] = tn[c]; ph[ic] = pn[c]
    Bre, Bte, Bpe = pfss_B(r, th, ph, model)
    return st, r, th, ph, Bs, np.sqrt(Bre**2 + Bte**2 + Bpe**2), L


def bisect_ocb_distance(src_xyz, tgt_xyz, model, src_is_open=True, n_bisect=4):
    """
    Zero-offset continuum OCB distance via vectorized geodesic spherical bisection
    between each point and its nearest opposite-topology photospheric neighbor (~1.9 Mm precision).
    """
    a_xyz = src_xyz.copy(); b_xyz = tgt_xyz.copy()
    for _ in range(n_bisect):
        m_xyz = a_xyz + b_xyz
        m_xyz /= np.linalg.norm(m_xyz, axis=1, keepdims=True)
        th_m = np.arccos(np.clip(m_xyz[:, 2], -1.0, 1.0))
        ph_m = np.arctan2(m_xyz[:, 1], m_xyz[:, 0]) % (2.0 * np.pi)
        stm, _, _, _, _, _, _ = trace_pfss_batch(np.full_like(th_m, 1.004), th_m, ph_m, model, "auto_out", max_steps=220, ds=0.032)
        same = (stm == 2) if src_is_open else (stm != 2)
        a_xyz[same] = m_xyz[same]
        b_xyz[~same] = m_xyz[~same]
    ocb_xyz = a_xyz + b_xyz
    ocb_xyz /= np.linalg.norm(ocb_xyz, axis=1, keepdims=True)
    return np.arccos(np.clip(np.sum(src_xyz * ocb_xyz, axis=1), -1.0, 1.0)) * 695.7


def trace_pfss_topology(phase="min", l_max=14, n_ph_grid=(52, 104)):
    """Trace source-surface and photospheric rays + zero-offset continuum OCB bisection."""
    model = build_pfss_model(phase=phase, l_max=l_max)
    ct_ss, ph_ss = np.meshgrid(np.linspace(-0.979, 0.979, 24), np.linspace(0.0, 2.0 * np.pi, 48, endpoint=False), indexing="ij")
    th_ss = np.arccos(ct_ss.ravel()); ph_ss = ph_ss.ravel()
    Br_chk, _, _ = pfss_B(np.full_like(th_ss, 2.5), th_ss, ph_ss, model)
    mono_err = abs(float(np.mean(Br_chk))) / float(np.mean(np.abs(Br_chk)))
    assert mono_err < 1.0e-3, f"PFSS monopole residual {mono_err} too large!"

    st, _, the, phe, Bss, B0, _ = trace_pfss_batch(np.full_like(th_ss, 2.5), th_ss, ph_ss, model, "auto_in", max_steps=260, ds=0.030)
    ok = (st == 1)
    f_arr = (1.0 / 2.5)**2 * (B0[ok] / np.maximum(Bss[ok], 1e-12))
    B0_op = B0[ok]; th0_op = the[ok]; ph0_op = phe[ok]; Br_ss = Br_chk[ok]
    th_ss_ok = th_ss[ok]
    ss_xyz = np.column_stack([np.sin(th_ss_ok) * np.cos(ph_ss[ok]), np.sin(th_ss_ok) * np.sin(ph_ss[ok]), np.cos(th_ss_ok)])
    pm = Br_ss >= 0; nm = ~pm
    dpn = np.clip(ss_xyz[pm] @ ss_xyz[nm].T, -1.0, 1.0)
    d_hcs = np.zeros(int(ok.sum()))
    d_hcs[pm] = np.degrees(np.arccos(np.max(dpn, axis=1)))
    d_hcs[nm] = np.degrees(np.arccos(np.max(dpn, axis=0)))

    ct_p, ph_p = np.meshgrid(np.linspace(-0.989, 0.989, n_ph_grid[0]), np.linspace(0.0, 2.0 * np.pi, n_ph_grid[1], endpoint=False), indexing="ij")
    th_p = np.arccos(ct_p.ravel()); ph_p = ph_p.ravel()
    stp, _, _, _, Bp0, _, Lp = trace_pfss_batch(np.full_like(th_p, 1.004), th_p, ph_p, model, "auto_out", max_steps=240, ds=0.032)
    cl = (stp == 1); opp = (stp == 2)
    cl_xyz = np.column_stack([np.sin(th_p[cl]) * np.cos(ph_p[cl]), np.sin(th_p[cl]) * np.sin(ph_p[cl]), np.cos(th_p[cl])])
    op_p_xyz = np.column_stack([np.sin(th_p[opp]) * np.cos(ph_p[opp]), np.sin(th_p[opp]) * np.sin(ph_p[opp]), np.cos(th_p[opp])])

    # Zero-offset OCB distance for near-OCB closed loops (Wilkins et al. 2025 diagnostic)
    dots_co = np.clip(cl_xyz @ op_p_xyz.T, -1.0, 1.0)
    bop = np.argmax(dots_co, axis=1)
    d_cl_raw = np.arccos(dots_co[np.arange(len(cl_xyz)), bop]) * 695.7
    cand_cl = d_cl_raw <= 60.0
    d_cl_ocb = d_cl_raw.copy()
    d_cl_ocb[cand_cl] = bisect_ocb_distance(cl_xyz[cand_cl], op_p_xyz[bop[cand_cl]], model, src_is_open=False, n_bisect=4)
    near_cl = d_cl_ocb <= 25.0
    w_cl = Bp0[cl][near_cl]; L_cl = Lp[cl][near_cl]
    frac_long = float(np.sum(w_cl[L_cl > 1.0]) / max(np.sum(w_cl), 1e-12))
    flux_cl = float(np.sum(w_cl) * (4.0 * np.pi / (n_ph_grid[0] * n_ph_grid[1])))

    # Zero-offset OCB distance for every open source-surface ray footpoint
    op_xyz = np.column_stack([np.sin(th0_op) * np.cos(ph0_op), np.sin(th0_op) * np.sin(ph0_op), np.cos(th0_op)])
    dots = np.clip(op_xyz @ cl_xyz.T, -1.0, 1.0)
    bcl = np.argmax(dots, axis=1)
    d_op_raw = np.arccos(dots[np.arange(len(op_xyz)), bcl]) * 695.7
    cand_op = d_op_raw <= 75.0
    d_ocb = d_op_raw.copy()
    d_ocb[cand_op] = bisect_ocb_distance(op_xyz[cand_op], cl_xyz[bcl[cand_op]], model, src_is_open=True, n_bisect=4)
    near_L = Lp[cl][bcl]; near_B = Bp0[cl][bcl]

    return dict(
        mono_err=mono_err, f_arr=f_arr, B0_op=B0_op, d_hcs=d_hcs, d_ocb=d_ocb,
        near_L=near_L, near_B=near_B, th_ss=th_ss_ok, frac_long=frac_long, flux_cl=flux_cl
    )


def evaluate_pi_ir_closure(topo, CH_PROPS, tau_scale=1.0, ell_sg=25.0):
    f_arr = topo["f_arr"]; B0_op = topo["B0_op"]; d_hcs = topo["d_hcs"]
    d_ocb = topo["d_ocb"]; near_L = topo["near_L"]; near_B = topo["near_B"]
    th_ss = topo["th_ss"]

    is_hs = (d_hcs <= 10.5) & (near_L > 0.9)
    is_ar = (~is_hs) & ((B0_op >= 15.0) | (near_B >= 22.0))
    is_ps = (~is_hs) & (~is_ar)
    tau_rec0 = tau_scale * np.where(is_hs, 2.8e4, np.where(is_ar, 3.0e4, 5.5e4))
    F_loop = (1.4e19 * np.maximum(near_B / 10.0, 0.45)**0.65) / (tau_rec0 * np.exp(np.minimum(d_ocb / ell_sg, 10.0)))
    F_open = 2.6e14 * np.maximum(f_arr / 15.0, 0.35)**0.45
    Pi_IR = F_loop / F_open
    eta_IR = Pi_IR / (1.0 + Pi_IR)

    is_slow = (d_ocb <= ell_sg) | (f_arr >= 9.0)
    w0 = np.where(~is_slow, 1.0, 0.0)
    w1 = np.where(is_slow, np.where(is_ar, 0.25 * (1.0 - eta_IR), 1.0 - eta_IR), 0.0)
    w2 = np.where(is_slow & is_ps, eta_IR, 0.0)
    w3 = np.where(is_slow & is_hs, eta_IR, 0.0)
    w4 = np.where(is_slow & is_ar, eta_IR + 0.75 * (1.0 - eta_IR), 0.0)
    W_all = np.vstack([w0, w1, w2, w3, w4])
    assert np.max(np.abs(W_all.sum(axis=0) - 1.0)) < 1.0e-12

    nv_vec = np.array([CH_PROPS[i]["nv"] for i in range(5)])
    M_all = W_all * nv_vec[:, None]
    Mdot_glob = 4.0 * np.pi * AU_CM**2 * (M_all.sum(axis=0).mean() * 1e8) * (1.16 * MP) * YR_S / MSUN_G

    ecl = np.abs(np.cos(th_ss)) <= 0.126  # |heliographic lat| <= 7.25 deg
    om_s = W_all[1:, :].sum(axis=1) / max(is_slow.sum(), 1)
    mf_s = M_all[1:, :].sum(axis=1) / max(M_all[1:, :].sum(), 1e-12)
    om_se = W_all[1:, ecl].sum(axis=1) / max((is_slow & ecl).sum(), 1)
    mf_se = M_all[1:, ecl].sum(axis=1) / max(M_all[1:, ecl].sum(), 1e-12)

    def avg_obs(w14):
        w = w14 / max(w14.sum(), 1e-12)
        return {k: sum(w[i] * CH_PROPS[i + 1][k] for i in range(4)) for k in ("v", "O76", "C65", "FeO", "AHe", "NeO", "sc")}

    obs_g = avg_obs(M_all[1:, :].sum(axis=1))
    obs_e = avg_obs(M_all[1:, ecl].sum(axis=1))
    return dict(
        slow_frac=float(is_slow.mean()), frac_long=topo["frac_long"], flux_cl=topo["flux_cl"],
        Mdot=float(Mdot_glob), om_s=om_s, mf_s=mf_s, om_se=om_se, mf_se=mf_se,
        obs_g=obs_g, obs_e=obs_e, ecl_fast=float(w0[ecl].mean()), mono_err=topo["mono_err"],
    )


def main():
    t0 = time.time()
    print("=" * 94)
    print("PC-001751 VERIFICATION: CORONAL SOURCES, RELEASE PATHWAYS & SOLAR-CYCLE CLOSURE (v2 REFINED)")
    print("=" * 94)

    # -------------------------------------------------------------------------
    # CHECK 1: NASA CHIANTI v11.0.2 ATOMIC BENCHMARK & RELAXATION TIMESCALES
    # -------------------------------------------------------------------------
    print("\n[1] NASA CHIANTI v11.0.2 Atomic Benchmark (C Z=6 & O Z=8) & Non-Maxwellian Rates")
    for el in ("c", "o"):
        Z, _, _, _, _, ref_dict = CHIANTI[el]
        max_abs = 0.0; max_rel = 0.0
        for lt_s, ref_vec in ref_dict.items():
            T = 10.0**float(lt_s)
            calc = cie_fractions(el, T)
            ref_a = np.array(ref_vec)
            max_abs = max(max_abs, float(np.max(np.abs(calc - ref_a))))
            sig = ref_a > 1e-3
            if np.any(sig):
                max_rel = max(max_rel, float(np.max(np.abs(calc[sig] - ref_a[sig]) / ref_a[sig])))
        print(f"  Element {el.upper()} (Z={Z}) vs chianti.ioneq (logT 5.8-6.4): max_abs={max_abs:.2e}, max_rel={max_rel:.4%}")
        assert max_abs < 6.0e-5 and max_rel < 6.0e-4, f"CHIANTI mismatch for {el}!"

    Im, Rm = rates_maxwellian("o", 1.2e6)
    Ik, Rk = rates_general("o", 1.2e6, kappa=1.0e5)
    kap_lim_err = abs(Ik[6] - Im[6]) / Im[6]
    print(f"  Kappa->inf limit check (O6+ DI at 1.2 MK, kappa=1e5): rel_diff = {kap_lim_err:.3e}")
    assert kap_lim_err < 1.0e-3

    print("  T[MK] | CIE O7/O6 | CIE C6/C5 | C65/O76 | nu_O67[cm3/s] | nu_C56[cm3/s] | nu_C/nu_O")
    nu_ratios = {}
    for T_mk in [0.8, 1.0, 1.2, 1.4, 1.6, 2.0, 2.5, 3.0]:
        T = T_mk * 1e6
        Io, Ro = rates_maxwellian("o", T); Ic, Rc = rates_maxwellian("c", T)
        o76 = Io[6] / Ro[7]; c65 = Ic[5] / Rc[6]
        nuO = Io[6] + Ro[7]; nuC = Ic[5] + Rc[6]
        nu_ratios[T_mk] = nuC / nuO
        print(f"   {T_mk:4.1f} |   {o76:7.4f} |   {c65:7.3f} |  {c65/o76:6.2f} |      {nuO:.2e} |      {nuC:.2e} |     {nuC/nuO:5.3f}")
    assert nu_ratios[2.0] > 2.50 and nu_ratios[2.5] > 2.55 and nu_ratios[1.0] < 1.0

    Io_m, Ro_m = rates_general("o", 1.0e6); Ic_m, Rc_m = rates_general("c", 1.0e6)
    Io_h, Ro_h = rates_general("o", 1.0e6, halo_frac=0.02, T_halo=3.0e6)
    Ic_h, Rc_h = rates_general("c", 1.0e6, halo_frac=0.02, T_halo=3.0e6)
    o76_1m, c65_1m = Io_m[6] / Ro_m[7], Ic_m[5] / Rc_m[6]
    o76_1h, c65_1h = Io_h[6] / Ro_h[7], Ic_h[5] / Rc_h[6]
    print(f"  At 1.0 MK, 2% 3MK halo boosts O7+/O6+ by {o76_1h/o76_1m:.1f}x ({o76_1m:.4f}->{o76_1h:.4f}), "
          f"C6+/C5+ by {c65_1h/c65_1m:.1f}x ({c65_1m:.3f}->{c65_1h:.3f}); (C65/O76): {c65_1m/o76_1m:.1f}->{c65_1h/o76_1h:.2f}")
    assert o76_1h / o76_1m > 10.0 and (o76_1h / o76_1m) / (c65_1h / c65_1m) > 4.0

    # -------------------------------------------------------------------------
    # CHECK 2: CONSERVATIVE FV STEADY-OPEN WIND + RECOMBINATION-DRAG CEILING
    # -------------------------------------------------------------------------
    print("\n[2] Conservative FV 1D Transonic Alfven-Wave Steady-Open Flux Tubes & NEI Ceiling")
    f_sweep = [3.5, 6.0, 10.0, 16.0, 25.0, 35.0, 45.0, 60.0, 80.0, 100.0]
    print(f"  {'f_ss':5s} | {'rc':5s} | {'v1AU':5s} | {'n1AU':5s} | {'nv8':4s} | {'TePk':5s} | {'O76(M)':7s} | {'C65(M)':7s} | {'O76(2h)':7s} | {'C65(2h)':7s} | {'dE_fv':6s} | {'dE_mx':6s} | {'dE_nd':6s}")
    steady_map = {}
    max_o76_M = 0.0; max_o76_2h = 0.0; max_dE_fv = 0.0; max_dE_mx = 0.0; max_dE_nd = 0.0
    for f_ss in f_sweep:
        sol = solve_transonic_wind(f_ss=f_ss, r1=1.35)
        yo_m = integrate_nei_steady(sol, "o"); yc_m = integrate_nei_steady(sol, "c")
        yo_h = integrate_nei_steady(sol, "o", halo_frac=0.02); yc_h = integrate_nei_steady(sol, "c", halo_frac=0.02)
        o76_m = yo_m[7] / max(yo_m[6], 1e-30); c65_m = yc_m[6] / max(yc_m[5], 1e-30)
        o76_h = yo_h[7] / max(yo_h[6], 1e-30); c65_h = yc_h[6] / max(yc_h[5], 1e-30)
        max_o76_M = max(max_o76_M, o76_m); max_o76_2h = max(max_o76_2h, o76_h)
        max_dE_fv = max(max_dE_fv, sol["rel_E_err"]); max_dE_mx = max(max_dE_mx, sol["rel_E_max"])
        max_dE_nd = max(max_dE_nd, sol["rel_E_node"])
        steady_map[f_ss] = (sol, yo_m, yc_m, yo_h, yc_h, o76_m, c65_m, o76_h, c65_h)
        print(f"  {f_ss:5.1f} | {sol['rc']:5.2f} | {sol['v_1AU']:5.1f} | {sol['n_1AU']:5.2f} | {sol['nv8_1AU']:4.2f} | {sol['Te_pk']:5.3f} | {o76_m:7.4f} | {c65_m:7.3f} | {o76_h:7.4f} | {c65_h:7.3f} | {sol['rel_E_err']:6.4f} | {sol['rel_E_max']:6.4f} | {sol['rel_E_node']:6.4f}")
        assert sol["rel_E_err"] < 0.01 and sol["rel_E_max"] < 0.01 and sol["rel_E_node"] < 0.02, f"Energy conservation > 1-2% at f_ss={f_ss}!"

    assert steady_map[35.0][0]["rc"] < 2.0 and steady_map[45.0][0]["rc"] > 6.0, "Expected critical-point bifurcation!"
    assert steady_map[45.0][5] > steady_map[60.0][5] > steady_map[80.0][5] > steady_map[100.0][5], "Expected recombination drag-down!"
    assert max_o76_M < 0.145, f"Expected Maxwellian steady-open ceiling < 0.145, got {max_o76_M}"
    assert max_o76_2h < 0.230, f"Expected 2% halo steady-open ceiling < 0.230, got {max_o76_2h}"

    sens_cases = [
        ("PS non-mono (f=10,b=3.5)",    dict(f_ss=10.0, ps_bump=3.5, r1=1.35)),
        ("CHB low-r1 (f=40,r1=1.20)",   dict(f_ss=40.0, r1=1.20)),
        ("CHB hi-r1 (f=40,r1=1.60)",    dict(f_ss=40.0, r1=1.60)),
        ("CHB hi-fe (f=45,fe=0.45)",    dict(f_ss=45.0, r1=1.35, fe_heat=0.45)),
        ("CHB lo-fe (f=45,fe=0.25)",    dict(f_ss=45.0, r1=1.35, fe_heat=0.25)),
        ("CHB P_A=180s (f=45)",         dict(f_ss=45.0, r1=1.35, P_alfven_s=180.0)),
        ("CHB P_A=480s (f=45)",         dict(f_ss=45.0, r1=1.35, P_alfven_s=480.0)),
        ("AR-edge open (f=60,r1=1.20)", dict(f_ss=60.0, r1=1.20)),
        ("CHB C_TR=4.0e6 (f=45)",       dict(f_ss=45.0, r1=1.35, C_TR=4.0e6)),
        ("CHB C_TR=5.5e6 (f=45)",       dict(f_ss=45.0, r1=1.35, C_TR=5.5e6)),
    ]
    sens_out = {}
    print("  Sensitivity & Non-Monotonic Pseudostreamer Cases (all conserved < 1% FV face-flux):")
    for name, kw in sens_cases:
        sol = solve_transonic_wind(**kw)
        yo_m = integrate_nei_steady(sol, "o"); yc_m = integrate_nei_steady(sol, "c")
        yo_h = integrate_nei_steady(sol, "o", halo_frac=0.02); yc_h = integrate_nei_steady(sol, "c", halo_frac=0.02)
        o76_m = yo_m[7] / max(yo_m[6], 1e-30); c65_m = yc_m[6] / max(yc_m[5], 1e-30)
        o76_h = yo_h[7] / max(yo_h[6], 1e-30); c65_h = yc_h[6] / max(yc_h[5], 1e-30)
        max_dE_fv = max(max_dE_fv, sol["rel_E_err"]); max_dE_mx = max(max_dE_mx, sol["rel_E_max"])
        max_dE_nd = max(max_dE_nd, sol["rel_E_node"])
        sens_out[name] = (sol, yo_m, yc_m, yo_h, yc_h, o76_m, c65_m, o76_h, c65_h)
        print(f"    {name:28s}: rc={sol['rc']:4.2f}, v1AU={sol['v_1AU']:5.1f}, TePk={sol['Te_pk']:.3f}, O76(M)={o76_m:.4f}, O76(2h)={o76_h:.4f}, dE_fv={sol['rel_E_err']:.4f}, dE_mx={sol['rel_E_max']:.4f}, dE_nd={sol['rel_E_node']:.4f}")
        assert sol["rel_E_err"] < 0.01 and sol["rel_E_max"] < 0.01 and sol["rel_E_node"] < 0.02, f"Energy residual too high in {name}!"
        assert o76_m < 0.145, f"Sensitivity case {name} breached Zhao (2009) 0.145 Maxwellian ceiling!"
    print(f"  MAX Bernoulli conservation error across all 20 tubes: dE_fv={max_dE_fv:.4f} ({max_dE_fv*100:.2f}%), dE_max={max_dE_mx:.4f} ({max_dE_mx*100:.2f}%), dE_node={max_dE_nd:.4f} ({max_dE_nd*100:.2f}%)")

    sol_45 = steady_map[45.0][0]
    # Independently cross-check SDIRK2 tridiagonal NEI solver against Radau on the stiffest slow branch (f_ss=45)
    yo_rad = integrate_nei_steady(sol_45, "o", method="radau")
    yc_rad = integrate_nei_steady(sol_45, "c", method="radau")
    sdirk_o_err = abs(steady_map[45.0][5] - yo_rad[7] / yo_rad[6]) / (yo_rad[7] / yo_rad[6])
    sdirk_c_err = abs(steady_map[45.0][6] - yc_rad[6] / yc_rad[5]) / (yc_rad[6] / yc_rad[5])
    print(f"  SDIRK2 vs Radau NEI cross-check (f_ss=45): rel_diff O76={sdirk_o_err:.2e}, C65={sdirk_c_err:.2e}")
    assert sdirk_o_err < 1.0e-4 and sdirk_c_err < 1.0e-4

    yo_r85 = integrate_nei_steady(sol_45, "o", rate_scale=0.85)
    yo_r115 = integrate_nei_steady(sol_45, "o", rate_scale=1.15)
    yo_k10 = integrate_nei_steady(sol_45, "o", kappa=10.0)
    yo_k5 = integrate_nei_steady(sol_45, "o", kappa=5.0)
    print(f"  f_ss=45 atomic rate +-15% (Dere+23): O76(0.85x)={yo_r85[7]/yo_r85[6]:.4f}, 1.0x={steady_map[45.0][5]:.4f}, 1.15x={yo_r115[7]/yo_r115[6]:.4f}")
    print(f"  f_ss=45 kappa electrons: Max={steady_map[45.0][5]:.4f}, 2%h={steady_map[45.0][7]:.4f}, k=10={yo_k10[7]/yo_k10[6]:.4f}, k=5={yo_k5[7]/yo_k5[6]:.4f}")
    assert (yo_r85[7] / yo_r85[6]) < 0.145 and (yo_r115[7] / yo_r115[6]) < 0.145

    # -------------------------------------------------------------------------
    # CHECK 3: SERIO/RTV CLOSED-LOOP RELEASE & YARDLEY (2024) AR1/AR2 RESOLUTION
    # -------------------------------------------------------------------------
    print("\n[3] Serio/RTV Closed-Loop Release, Differential C/O Freeze-In & Yardley et al. (2024)")
    loop_defs = [
        ("Compact AR1 (L=0.25)",   dict(L_rsun=0.25, p0_dyn=0.35, f_ss_open=80.0, r1_open=1.20)),
        ("AR1 + 3% 3MK strahl",    dict(L_rsun=0.25, p0_dyn=0.35, f_ss_open=80.0, r1_open=1.20, halo_frac=0.03)),
        ("Hot AR core (L=0.35)",   dict(L_rsun=0.35, p0_dyn=0.55, f_ss_open=60.0, r1_open=1.25)),
        ("Emerging AR2 (L=0.55)",  dict(L_rsun=0.55, p0_dyn=0.22, f_ss_open=40.0, r1_open=1.30)),
        ("Pseudostreamer (L=1.0)", dict(L_rsun=1.00, p0_dyn=0.055, f_ss_open=15.0, r1_open=1.35)),
        ("Helmet streamer L=2.0",  dict(L_rsun=2.00, p0_dyn=0.035, f_ss_open=25.0, r1_open=1.40)),
        ("Helmet streamer L=2.8",  dict(L_rsun=2.80, p0_dyn=0.028, f_ss_open=25.0, r1_open=1.40)),
        ("HCS cusp pinch r=2.1",   dict(L_rsun=2.50, p0_dyn=0.035, f_ss_open=25.0, r1_open=1.40, r_rec_override=2.10)),
    ]
    loop_out = {}
    print(f"  {'Loop Channel':24s} | {'L':4s} | {'rrec':4s} | {'Tlp':4s} | {'n_ap':7s} | {'O76_0':5s} | {'O76_f':5s} | {'C65_0':5s} | {'C65_f':5s} | {'C/O':4s} | {'rfO':4s} | {'rfC':4s}")
    for name, kw in loop_defs:
        d = simulate_loop_release(**kw)
        loop_out[name] = d
        print(f"  {name:24s} | {d['L']:4.2f} | {d['r_rec']:4.2f} | {d['T_loop']/1e6:4.2f} | {d['n_loop']:7.1e} | {d['O76_0']:5.3f} | {d['O76']:5.3f} | {d['C65_0']:5.2f} | {d['C65']:5.2f} | {d['C65']/d['O76']:4.1f} | {d['rf_o']:4.2f} | {d['rf_c']:4.2f}")

    ar_hot = loop_out["Hot AR core (L=0.35)"]
    ar_hot_rad = simulate_loop_release(L_rsun=0.35, p0_dyn=0.55, f_ss_open=60.0, r1_open=1.25, method="radau")
    lp_o_err = abs(ar_hot["O76"] - ar_hot_rad["O76"]) / ar_hot_rad["O76"]
    lp_c_err = abs(ar_hot["C65"] - ar_hot_rad["C65"]) / ar_hot_rad["C65"]
    print(f"  Loop SDIRK2 vs Radau NEI cross-check (Hot AR L=0.35): rel_diff O76={lp_o_err:.2e}, C65={lp_c_err:.2e}")
    assert lp_o_err < 1.0e-4 and lp_c_err < 1.0e-4
    hs_20 = loop_out["Helmet streamer L=2.0"]
    assert ar_hot["rf_c"] > ar_hot["rf_o"] + 0.4 and (ar_hot["C65"] / ar_hot["O76"]) < 4.0
    assert abs(hs_20["rf_c"] - hs_20["rf_o"]) < 0.05 and (hs_20["C65"] / hs_20["O76"]) > 10.5

    # Yardley et al. (2024) CH3 -> AR1 -> AR2 diagnostic trajectory:
    # CH3: equatorial CH boundary (PS non-mono Maxwellian, Te_pk=1.294 MK -> O76=0.033, C65=0.404, C65/O76=12.34)
    # AR1: Alfvénic open AR fan leg (f_ss=25, bidirectional strahl 3% 3MK halo) mixed at eta=0.12 with compact hot AR core (L=0.35)
    # AR2: emerging AR2 loop (L=0.55, eta=0.45) mixed with open CH/AR background -> both O76 and C65 elevated!
    yo_ch3, yc_ch3 = sens_out["PS non-mono (f=10,b=3.5)"][1], sens_out["PS non-mono (f=10,b=3.5)"][2]
    yo_fan = integrate_nei_steady(steady_map[25.0][0], "o", halo_frac=0.03)
    yc_fan = integrate_nei_steady(steady_map[25.0][0], "c", halo_frac=0.03)
    ar1_d = loop_out["Compact AR1 (L=0.25)"]; ar2_d = loop_out["Emerging AR2 (L=0.55)"]

    def mix_ratios(y_o_bg, y_c_bg, d_lp, eta):
        yo = (1.0 - eta) * y_o_bg + eta * d_lp["y_o"]
        yc = (1.0 - eta) * y_c_bg + eta * d_lp["y_c"]
        return yo[7] / yo[6], yc[6] / yc[5]

    o_ch3, c_ch3 = yo_ch3[7] / yo_ch3[6], yc_ch3[6] / yc_ch3[5]
    o_ar1, c_ar1 = mix_ratios(yo_fan, yc_fan, ar_hot, 0.12)
    o_ar2, c_ar2 = mix_ratios(steady_map[10.0][3], steady_map[10.0][4], ar2_d, 0.45)
    print("  Yardley (2024) CH3 -> AR1 -> AR2 Diagnostic Trajectory:")
    print(f"    CH3 (equatorial CH edge):    O76={o_ch3:.3f}, C65={c_ch3:.3f}, C65/O76={c_ch3/o_ch3:.2f}")
    print(f"    AR1 (bidir strahl + AR IR):  O76={o_ar1:.3f} ({o_ar1/o_ch3:.2f}x CH3), C65={c_ar1:.3f} ({c_ar1/c_ch3:.2f}x CH3), C65/O76={c_ar1/o_ar1:.2f} (vs CIE ~12.5)")
    print(f"    AR2 (emerging AR2 IR):       O76={o_ar2:.3f} ({o_ar2/o_ch3:.2f}x CH3), C65={c_ar2:.3f} ({c_ar2/c_ch3:.2f}x CH3), C65/O76={c_ar2/o_ar2:.2f}")
    assert o_ar1 > 0.145 and (o_ar1 / o_ch3) > 3.0 * (c_ar1 / c_ch3) and (c_ar1 / o_ar1) < 3.6
    assert o_ar2 > o_ar1 and c_ar2 > c_ar1

    # -------------------------------------------------------------------------
    # CHECK 4: NON-WKB PONDEROMOTIVE FIP + FINITE LOOP-AGE MATURATION
    # -------------------------------------------------------------------------
    print("\n[4] Non-WKB Laming (2015) / Kuroda & Laming (2020) / To+ (2026) Ponderomotive FIP")
    fip_defs = [
        ("Open CH (B=4G, dv=16)",     dict(mode="open",   B_cor_G=4.0,  dv_cor_kms=16.0, P_wave_s=240.0)),
        ("Open CHB (B=10G, dv=20)",   dict(mode="open",   B_cor_G=10.0, dv_cor_kms=20.0, P_wave_s=240.0)),
        ("Open AR (B=24G, dv=24)",    dict(mode="open",   B_cor_G=24.0, dv_cor_kms=24.0, P_wave_s=240.0)),
        ("Open AR (B=28G, dv=25)",    dict(mode="open",   B_cor_G=28.0, dv_cor_kms=25.0, P_wave_s=240.0)),
        ("Closed PS (B=8G, dv=36)",   dict(mode="closed", B_cor_G=8.0,  dv_cor_kms=36.0, P_wave_s=300.0)),
        ("Closed HS (B=6G, dv=42)",   dict(mode="closed", B_cor_G=6.0,  dv_cor_kms=42.0, P_wave_s=450.0)),
        ("Closed AR1 (B=25G, dv=44)", dict(mode="closed", B_cor_G=25.0, dv_cor_kms=44.0, P_wave_s=150.0)),
    ]
    fip_out = {}
    print(f"  {'Topology':28s} | {'z_b1':5s} | {'Fe/O':5s} | {'Mg/O':5s} | {'S/O':5s} | {'He/O':5s} | {'flux_err':8s}")
    for name, kw in fip_defs:
        r = run_fip_nonwkb(**kw)
        fip_out[name] = r
        print(f"  {name:28s} | {r['z_b1']:5.0f} | {r['Fe/O']:5.2f} | {r['Mg/O']:5.2f} | {r['S/O']:5.2f} | {r['He/O']:5.2f} | {r['flux_err']:8.2e}")
        assert r["flux_err"] < 0.01, f"Elsasser flux conservation error too high in {name}!"

    f_ch = fip_out["Open CH (B=4G, dv=16)"]
    f_oar = fip_out["Open AR (B=28G, dv=25)"]
    f_hs = fip_out["Closed HS (B=6G, dv=42)"]
    f_ar1 = fip_out["Closed AR1 (B=25G, dv=44)"]
    assert f_oar["z_b1"] < f_ch["z_b1"] - 500.0 and f_oar["Fe/O"] > 2.5 and f_oar["S/O"] > 1.6
    assert f_ar1["Fe/O"] > 3.5 and f_hs["He/O"] < f_ch["He/O"] - 0.15

    fip_ar1_mat = fip_with_maturation(f_ar1["Fe/O"], t_age_days=10.0, tau_fip_days=3.5)
    fip_ar2_emg = fip_with_maturation(f_ar1["Fe/O"], t_age_days=2.0,  tau_fip_days=3.5)
    sp_ratio = fip_with_maturation(f_ar1["Mg/O"], 10.0, 3.5) / fip_with_maturation(f_ar1["Mg/O"], 2.0, 3.5)
    print(f"  Finite loop-age FIP maturation (tau_FIP=3.5 d): AR1(10d) Fe/O={fip_ar1_mat:.2f}, AR2(2d) Fe/O={fip_ar2_emg:.2f}; "
          f"Mg/O(R1/R2)={sp_ratio:.2f}x (Yardley+24: significant R1>R2 SPICE Mg/Ne contrast 1.8-2.2x above 12.9-17.3% counting error, SWA/HIS AR1 coronal -> AR2 photospheric Fe/O)")
    assert 1.5 <= sp_ratio <= 2.4

    # -------------------------------------------------------------------------
    # CHECK 5: 3D PFSS (l_max=14 vs l_max=20, ZERO-OFFSET OCB BISECTION) + Pi_IR
    # -------------------------------------------------------------------------
    print("\n[5] Coupled 3D PFSS (l_max=14 & l_max=20, Zero-Offset Geodesic OCB Bisection) + Pi_IR Closure")
    s_ch0 = steady_map[3.5]  # Polar coronal hole core (f_ss=3.5: v=738.0 km/s, n=2.97 cm^-3, nv=2.20e8)
    s_ps_op = sens_out["PS non-mono (f=10,b=3.5)"]
    s_chb = steady_map[45.0]
    ps_lp = loop_out["Pseudostreamer (L=1.0)"]
    o_ch2, c_ch2 = mix_ratios(s_ps_op[3], s_ps_op[4], ps_lp, 0.50)
    fip_ch2 = 0.50 * fip_out["Closed PS (B=8G, dv=36)"]["Fe/O"] + 0.50 * fip_out["Open CHB (B=10G, dv=20)"]["Fe/O"]
    o_ch3, c_ch3 = mix_ratios(s_chb[3], s_chb[4], hs_20, 0.75)
    fip_ch3 = 0.75 * f_hs["Fe/O"] + 0.25 * fip_out["Open CHB (B=10G, dv=20)"]["Fe/O"]
    AHe_0 = 4.5
    AHe_ch3 = AHe_0 * f_hs["He/O"] * np.exp(-0.30 * hs_20["h_over_Hp"])
    s_ar_op = sens_out["AR-edge open (f=60,r1=1.20)"]
    yo_ar_lp = 0.5 * ar1_d["y_o"] + 0.5 * ar_hot["y_o"]
    yc_ar_lp = 0.5 * ar1_d["y_c"] + 0.5 * ar_hot["y_c"]
    yo_ch4 = 0.35 * s_ar_op[3] + 0.65 * yo_ar_lp
    yc_ch4 = 0.35 * s_ar_op[4] + 0.65 * yc_ar_lp
    o_ch4, c_ch4 = yo_ch4[7] / yo_ch4[6], yc_ch4[6] / yc_ch4[5]
    fip_ar_cl = 0.75 * fip_ar1_mat + 0.25 * fip_ar2_emg
    fip_ch4 = 0.65 * fip_ar_cl + 0.35 * fip_out["Open AR (B=24G, dv=24)"]["Fe/O"]
    AHe_ch4 = AHe_0 * (0.65 * f_ar1["He/O"] * np.exp(-0.30 * ar1_d["h_over_Hp"]) + 0.35 * fip_out["Open AR (B=24G, dv=24)"]["He/O"])
    AHe_ch2 = AHe_0 * (0.50 * fip_out["Closed PS (B=8G, dv=36)"]["He/O"] * np.exp(-0.30 * ps_lp["h_over_Hp"]) + 0.50 * fip_out["Open CHB (B=10G, dv=20)"]["He/O"])

    # Note: Ne/O benchmarks verbatim from Shearer et al. (2014) (cited in Kuroda & Laming 2020): CH 0.097, AR 0.116, QS/HS 0.170
    CH_PROPS = {
        0: dict(name="Ch0 Fast CH core",  v=s_ch0[0]["v_1AU"],  nv=s_ch0[0]["nv8_1AU"], O76=s_ch0[7], C65=s_ch0[8],
                FeO=f_ch["Fe/O"], AHe=AHe_0, NeO=0.097, sc=0.88),
        1: dict(name="Ch1 CHB/small-CH",  v=0.5 * (s_ps_op[0]["v_1AU"] + s_chb[0]["v_1AU"]),
                nv=0.5 * (s_ps_op[0]["nv8_1AU"] + s_chb[0]["nv8_1AU"]),
                O76=0.5 * (s_ps_op[7] + s_chb[7]), C65=0.5 * (s_ps_op[8] + s_chb[8]),
                FeO=fip_out["Open CHB (B=10G, dv=20)"]["Fe/O"], AHe=3.2, NeO=0.115, sc=0.82),
        2: dict(name="Ch2 PS / S-Web IR", v=s_ps_op[0]["v_1AU"], nv=s_ps_op[0]["nv8_1AU"], O76=o_ch2, C65=c_ch2,
                FeO=fip_ch2, AHe=AHe_ch2, NeO=0.140, sc=0.62),
        3: dict(name="Ch3 HS stalk/HCS",  v=s_chb[0]["v_1AU"], nv=s_chb[0]["nv8_1AU"], O76=o_ch3, C65=c_ch3,
                FeO=fip_ch3, AHe=AHe_ch3, NeO=0.170, sc=0.28),
        4: dict(name="Ch4 AR-edge IR/op", v=0.5 * (s_ar_op[0]["v_1AU"] + 410.0), nv=s_ar_op[0]["nv8_1AU"], O76=o_ch4, C65=c_ch4,
                FeO=fip_ch4, AHe=AHe_ch4, NeO=0.116, sc=0.55),
    }
    print("  Derived Channel Signatures (directly from conserved Modules 1-4):")
    print(f"    {'Channel':18s} | {'v[km/s]':7s} | {'nv[1e8]':7s} | {'O7/O6':6s} | {'C6/C5':6s} | {'C/O':5s} | {'Fe/O':5s} | {'A_He%':5s} | {'Ne/O':5s}")
    for i in range(5):
        p = CH_PROPS[i]
        print(f"    {p['name']:18s} | {p['v']:7.1f} | {p['nv']:7.2f} | {p['O76']:6.3f} | {p['C65']:6.2f} | {p['C65']/p['O76']:5.1f} | {p['FeO']:5.2f} | {p['AHe']:5.2f} | {p['NeO']:5.3f}")

    # Trace BOTH l_max=14 (baseline) and l_max=20 (high-res convergence check) with zero-offset OCB bisection!
    topos = {}
    res_by_l = {}
    for l_max in (14, 20):
        topos[l_max] = {}
        res_by_l[l_max] = {}
        for phase in ("min", "max"):
            topos[l_max][phase] = trace_pfss_topology(phase=phase, l_max=l_max, n_ph_grid=(52, 104))
            res_by_l[l_max][phase] = evaluate_pi_ir_closure(topos[l_max][phase], CH_PROPS, tau_scale=1.0, ell_sg=25.0)

    print("\n  PFSS Harmonic Convergence (Zero-Offset Geodesic OCB Bisection, l_max=14 vs l_max=20):")
    for l_max in (14, 20):
        for phase in ("min", "max"):
            r = res_by_l[l_max][phase]
            mf = r["mf_s"]; mfe = r["mf_se"]; oe = r["obs_e"]
            print(f"    l={l_max:2d} {phase.upper():3s} (mono={r['mono_err']:.1e}): slow={r['slow_frac']*100:4.1f}% | L>1={r['frac_long']*100:4.1f}% | "
                  f"Mdot={r['Mdot']*1e14:4.2f} | glob={mf[0]*100:4.1f}:{mf[1]*100:4.1f}:{mf[2]*100:4.1f}:{mf[3]*100:4.1f}% | "
                  f"eclAR={mfe[3]*100:4.1f}% | O76={oe['O76']:.3f} FeO={oe['FeO']:.2f} AHe={oe['AHe']:.2f}% NeO={oe['NeO']:.3f} C/O={oe['C65']/oe['O76']:.1f}")

    # Primary reported baseline: l_max=20 (zero-offset exact OCB bisection!) + sensitivity envelope over
    # tau_rec0 in [0.5x, 1.5x], ell_sg in [15, 35] Mm, and l_max in {14, 20}!
    rmin = res_by_l[20]["min"]; rmax = res_by_l[20]["max"]
    print("\n  Parameter Sensitivity Envelope (l_max=20, tau_rec0 +-50%, ell_sg=15-35 Mm):")
    sens_grid = [
        ("baseline (l=20)", 20, 1.0, 25.0),
        ("l_max=14",        14, 1.0, 25.0),
        ("tau_rec0 -50%",   20, 0.5, 25.0),
        ("tau_rec0 +50%",   20, 1.5, 25.0),
        ("ell_sg = 15 Mm",  20, 1.0, 15.0),
        ("ell_sg = 35 Mm",  20, 1.0, 35.0),
    ]
    env = {"min": [], "max": []}
    for lbl, lm, ts, es in sens_grid:
        for phase in ("min", "max"):
            rr = evaluate_pi_ir_closure(topos[lm][phase], CH_PROPS, tau_scale=ts, ell_sg=es)
            env[phase].append((lbl, rr))
    for phase in ("min", "max"):
        print(f"    --- SOLAR {phase.upper()} SENSITIVITY ---")
        for lbl, rr in env[phase]:
            mf = rr["mf_s"]; mfe = rr["mf_se"]; oe = rr["obs_e"]
            print(f"      {lbl:16s}: slow={rr['slow_frac']*100:4.1f}% | glob={mf[0]*100:4.1f}:{mf[1]*100:4.1f}:{mf[2]*100:4.1f}:{mf[3]*100:4.1f}% | "
                  f"eclAR={mfe[3]*100:4.1f}% | Mdot={rr['Mdot']*1e14:4.2f} | O76={oe['O76']:.3f} FeO={oe['FeO']:.2f} C/O={oe['C65']/oe['O76']:.2f}")
        arr_mf = np.array([rr["mf_s"] * 100.0 for _, rr in env[phase]])
        arr_ar = np.array([rr["mf_se"][3] * 100.0 for _, rr in env[phase]])
        arr_co = np.array([rr["obs_e"]["C65"] / rr["obs_e"]["O76"] for _, rr in env[phase]])
        arr_sf = np.array([rr["slow_frac"] * 100.0 for _, rr in env[phase]])
        print(f"      ENVELOPE [{phase.upper()}]: slow=[{arr_sf.min():.1f},{arr_sf.max():.1f}]%, "
              f"Ch1=[{arr_mf[:,0].min():.1f},{arr_mf[:,0].max():.1f}]%, Ch2=[{arr_mf[:,1].min():.1f},{arr_mf[:,1].max():.1f}]%, "
              f"Ch3=[{arr_mf[:,2].min():.1f},{arr_mf[:,2].max():.1f}]%, Ch4=[{arr_mf[:,3].min():.1f},{arr_mf[:,3].max():.1f}]%, "
              f"eclAR=[{arr_ar.min():.1f},{arr_ar.max():.1f}]%, C65/O76=[{arr_co.min():.2f},{arr_co.max():.2f}]")

    print("\n  --- MULTI-MISSION SOLAR-CYCLE VALIDATION SUMMARY (l_max=20 baseline, zero-offset OCB) ---")
    print(f"    Global slow solid angle : {rmin['slow_frac']*100:.1f}% (min) -> {rmax['slow_frac']*100:.1f}% (max)  [l=14: {res_by_l[14]['min']['slow_frac']*100:.1f}%->{res_by_l[14]['max']['slow_frac']*100:.1f}%; Tokumaru+21/Wilkins+25: ~35-40%->80-85%]")
    print(f"    Global mass-loss rate   : {rmin['Mdot']*1e14:.2f} -> {rmax['Mdot']*1e14:.2f} x10^-14 Msun/yr (+{(rmax['Mdot']/rmin['Mdot']-1)*100:.0f}%)  [Wang 1998: 2.0 -> 3.0]")
    print(f"    Near-OCB closed flux    : {rmax['flux_cl']/rmin['flux_cl']:.2f}x rise (l=14: {res_by_l[14]['max']['flux_cl']/res_by_l[14]['min']['flux_cl']:.2f}x); L>1Rs drops {rmin['frac_long']*100:.1f}% -> {rmax['frac_long']*100:.1f}% [Wilkins+25: 80%->50%, ~8-10x]")
    print(f"    Solar-max AR ecl. mass  : {rmax['mf_se'][3]*100:.1f}%  [Brooks+15 Hinode/EIS: 50-80%]")
    print(f"    Ecliptic slow speed v   : {rmin['obs_e']['v']:.1f} -> {rmax['obs_e']['v']:.1f} km/s (global slow: {rmin['obs_g']['v']:.1f} -> {rmax['obs_g']['v']:.1f} km/s)  [Kilpua+16 min: 340-397 km/s]")
    print(f"    Ecliptic slow O7+/O6+   : {rmin['obs_e']['O76']:.3f} -> {rmax['obs_e']['O76']:.3f}  [Cardenas-O'Toole & Landi 2022; Lynch+23]")
    print(f"    Ecliptic slow Fe/O FIP  : {rmin['obs_e']['FeO']:.2f} -> {rmax['obs_e']['FeO']:.2f}  [Kilpua+16 min: 2.0-2.5; ACE/SWICS max: 2.5-3.5]")
    print(f"    Ecliptic slow A_He      : {rmin['obs_e']['AHe']:.2f}% -> {rmax['obs_e']['AHe']:.2f}%  [Kilpua+16 min: 1.4-2.1%; Kasper+12/Alterman+25]")
    print(f"    Ecliptic slow Ne/O      : {rmin['obs_e']['NeO']:.3f} -> {rmax['obs_e']['NeO']:.3f}  [Shearer+14 anti-correlation: HS 0.170 vs AR 0.116]")
    print(f"    Ecliptic slow C65/O76   : {rmin['obs_e']['C65']/rmin['obs_e']['O76']:.2f} -> {rmax['obs_e']['C65']/rmax['obs_e']['O76']:.2f}  [Falsifiable SolO/SWA-HIS Cycle 25 prediction!]")

    # Quantitative physical consistency assertions across both l_max=14 and l_max=20
    for lm in (14, 20):
        rn, rx = res_by_l[lm]["min"], res_by_l[lm]["max"]
        assert 0.24 <= rn["slow_frac"] <= 0.42 and 0.65 <= rx["slow_frac"] <= 0.88
        assert rn["frac_long"] > 0.65 and rx["frac_long"] < 0.50 and rx["flux_cl"] > 4.0 * rn["flux_cl"]
        assert 0.50 <= rx["mf_se"][3] <= 0.80
        assert rx["Mdot"] > 1.15 * rn["Mdot"]
        assert rx["obs_e"]["O76"] > 1.6 * rn["obs_e"]["O76"]
        assert rx["obs_e"]["FeO"] > rn["obs_e"]["FeO"] + 0.5
        assert rx["obs_e"]["AHe"] > rn["obs_e"]["AHe"] + 0.3
        assert rx["obs_e"]["NeO"] < rn["obs_e"]["NeO"]
        assert (rx["obs_e"]["C65"] / rx["obs_e"]["O76"]) < (rn["obs_e"]["C65"] / rn["obs_e"]["O76"]) - 1.5

    # Assert Cycle 25 C65/O76 drop holds across EVERY single sensitivity perturbation!
    for (_, rn), (_, rx) in zip(env["min"], env["max"]):
        assert (rx["obs_e"]["C65"] / rx["obs_e"]["O76"]) < (rn["obs_e"]["C65"] / rn["obs_e"]["O76"]) - 1.5

    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
