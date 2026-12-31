#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons PC-005896 (PC-5896):
  Sign of the forced equatorial Pacific temperature contrast under greenhouse warming.

Dependencies: Python 3 standard library, numpy, and scipy ONLY (zero network calls,
zero external file reads). All empirical tables are verbatim literals extracted from
two directly opened Zenodo replication archives:
  1. Stuivenvolt-Allen & Fedorov (2026), Sci. Adv. 12(40), eaec5746,
     DOI: 10.5281/zenodo.16942897
  2. Chung et al. (2025), Comms Earth Env 6:97,
     DOI: 10.5281/zenodo.14575519

Run cleanly with: python3 -W error verify.py
"""
import base64
import time
import zlib
import numpy as np
from scipy import stats
from scipy.integrate import solve_ivp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq, root
from scipy.special import lambertw

t_start = time.perf_counter()

# ==============================================================================
# EMBEDDED PUBLISHED DATA LITERALS (EXACT ARCHIVED VALUES)
# ==============================================================================

# Source: Zenodo 10.5281/zenodo.16942897 (Stuivenvolt-Allen & Fedorov 2026)
# Columns: (model, historical_nino3_tauu [N m^-2], EffCS [K], dG_SSP585_HIST [K], dG_PI_AB [K or None])
# Note: Positive dG = EEP minus WPWP warming (weakening of Delta T_WE = T_W - T_E).
CMIP6_25 = [('ACCESS-CM2', -0.0395647, 5.41, 0.8085294, 0.8079395),
 ('ACCESS-ESM1-5', -0.043481, 4.93, 1.2740704, 1.6939378),
 ('BCC-CSM2-MR', -0.0480623, 3.5, 0.6040112, 0.6037527),
 ('BCC-ESM1', -0.03482, 3.5, 0.3735647, 0.3734656),
 ('CESM2', -0.0513556, 6.42, 2.5368392, 2.5351815),
 ('CESM2-WACCM', -0.0530855, 5.49, 2.0655515, 2.0652494),
 ('CNRM-CM6-1', -0.0353398, 4.76, 0.570696, None),
 ('CNRM-ESM2-1', -0.0328906, 4.91, 0.5350269, 0.5430859),
 ('CanESM5', -0.0441392, 5.75, 1.3393786, 1.3408811),
 ('E3SM-1-0', -0.0469802, 5.77, 1.6160864, 1.6170242),
 ('EC-Earth3-Veg', -0.0480436, 4.45, 0.9969977, 0.99692),
 ('GFDL-CM4', -0.044888, 4.4, 0.9619267, 0.9639343),
 ('GFDL-ESM4', -0.0430704, 2.63, 0.9852817, 0.9865745),
 ('GISS-E2-1-G', -0.0438653, 2.87, 0.3647485, 0.3723586),
 ('GISS-E2-1-H', -0.0455456, 3.15, 0.8357452, 0.8450353),
 ('HadGEM3-GC31-LL', -0.0435585, 5.73, 1.106215, 1.1085342),
 ('INM-CM4-8', -0.0370796, 1.91, 0.2710984, 0.270132),
 ('INM-CM5-0', -0.0345079, 2.02, 0.4530328, 0.4530536),
 ('IPSL-CM6A-LR', -0.0482344, 4.76, 1.020236, None),
 ('MIROC-ES2L', -0.0406405, 2.53, 0.8247594, 0.8243498),
 ('MIROC6', -0.0493352, 2.59, 1.0786967, 1.0764902),
 ('MRI-ESM2-0', -0.0453764, 3.41, 0.6997201, None),
 ('NESM3', -0.0362514, 4.72, 0.3554438, 0.3558424),
 ('SAM0-UNICON', -0.057863, 4.19, 1.5240769, 1.520144),
 ('UKESM1-0-LL', -0.0436818, 5.49, 1.1567421, 1.1574098)]

# Source: Zenodo 10.5281/zenodo.16942897, uflx.mon.ltm.nc (5S-5N, 150W-100W, 12-month LTM)
NOAA_20CR_LTM12 = [0.0489581, 0.0399103, 0.0291282, 0.0251252, 0.0300194, 0.0385638, 0.047289, 0.0505341, 0.0440938, 0.0439129, 0.0480412, 0.0525417]

# Source: Zenodo 10.5281/zenodo.16942897, cesm2_lens.hist-ssp370.{wind,delta}.csv (100x3 float64)
# Columns: (tau_hist [N m^-2], sst_delta [K], grad_delta [K])
CESM2_LENS_B64 = (
    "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"
)

# Source: Zenodo 10.5281/zenodo.14575519 (Chung et al. 2025), input.fig4.c_and_d.txt (40 runs)
# Columns: (dT_global [K], dG_WE [K, negative = weakening], dSLP [Pa or None], label)
CHUNG_EQ_40 = [(7.407, -2.054, -204.151, 'CESM2 4xCO2'),
 (6.765, -0.574, -111.0, 'CNRM-CM6-1 4xCO2'),
 (8.082, -0.928, -169.4, 'CanESM5 4xCO2'),
 (4.251, -0.525, -64.47, 'GISS-E2-1-G 4xCO2'),
 (7.542, -1.207, -140.117, 'HadGEM3-GC31-LL 4xCO2'),
 (3.98, -1.102, -105.741, 'MIROC6 4xCO2'),
 (4.901, -0.903, -106.405, 'MRI-ESM2-0 4xCO2'),
 (-2.235, 0.354, 94.713, 'CESM2 0.5xCO2'),
 (-2.404, -0.01, 17.123, 'CNRM-CM6-1 0.5xCO2'),
 (-4.246, 0.09, 115.872, 'CanESM5 0.5xCO2'),
 (-2.071, 0.161, 19.919, 'GISS-E2-1G 0.5xCO2'),
 (-3.527, 0.239, 25.048, 'HadGEM3-GC31-LL 0.5xCO2'),
 (-1.378, 0.337, 50.507, 'MIROC6 0.5xCO2'),
 (-2.042, 0.176, 37.478, 'MRI-ESM2 0.5xCO2'),
 (7.216, -0.436, -123.363, 'IPSL-CM6A-LR 4xCO2'),
 (6.711, -1.693, -168.7, 'CESM2-FV2 4xCO2'),
 (6.185, -1.4, -134.27, 'CESM2-WACCM-FV2 4xCO2'),
 (3.557, -0.223, -37.415, 'INM-CM4-8 4xCO2'),
 (4.142, -0.788, -32.015, 'MIROC-ES2L 4xCO2'),
 (4.961, -0.602, -67.213, 'MPI-ESM1-2-LR 4xCO2'),
 (3.867, -0.079, -12.786, 'GFDL-ESM2M 4xCO2'),
 (5.107, -1.499, -165.624, 'CESM2 solp4p'),
 (9.592, -0.995, -177.035, 'CanESM5 solp4p'),
 (6.731, -0.123, -107.48, 'IPSL-CM6A-LR solp4p'),
 (4.66, -0.776, -82.208, 'MRI-ESM2-0 solp4p'),
 (-4.582, 0.113, 36.795, 'CESM2 solm4p'),
 (-10.795, 0.45, 199.065, 'CanESM5 solm4p'),
 (-7.684, -0.008, 106.442, 'IPSL-CM6A-LR solm4p'),
 (-3.881, 0.263, 62.627, 'MRI-ESM2-0 solm4p'),
 (5.029, -0.897, -64.196, 'CESM2 plio'),
 (2.101, -0.268, -11.908, 'GISS-E2-1G plio'),
 (4.882, -0.354, None, 'HadGEM3-GC31-LL plio'),
 (3.323, -0.016, -38.036, 'IPSL-CM6A-LR plio'),
 (4.834, -0.091, 156.812, 'EC-Earth3-LR'),
 (1.728, 0.006, 42.63, 'NorESM1-F'),
 (-6.587, 0.598, 34.256, 'CESM2-FV2 lgm'),
 (-7.025, 0.482, 7.996, 'CESM2-WACCM-FV2 lgm'),
 (-3.718, 0.825, 21.562, 'INM-CM4-8 lgm'),
 (-4.043, 0.121, -16.528, 'MIROC-ES2L lgm'),
 (-3.906, -0.29, -67.893, 'MPI-ESM1-2-LR lgm')]

# Source: Zenodo 10.5281/zenodo.14575519 (Chung et al. 2025), input.fig4.a_and_b.txt (801x3 float64)
# Columns: (dT_global [K], dG_Clark2024 [K], dG_Tierney2019 [K])
CHUNG_PROXY_B64 = (
    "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"
)

# Standard CMIP6 model-family genealogy (16 institution families; 15 shared-atmosphere families)
INST_FAMILY = {
    "ACCESS-CM2": "ACCESS", "ACCESS-ESM1-5": "ACCESS",
    "BCC-CSM2-MR": "BCC", "BCC-ESM1": "BCC",
    "CESM2": "NCAR-CESM2", "CESM2-WACCM": "NCAR-CESM2",
    "CNRM-CM6-1": "CNRM", "CNRM-ESM2-1": "CNRM",
    "CanESM5": "CCCma",
    "E3SM-1-0": "DOE-E3SM",
    "EC-Earth3-Veg": "EC-Earth",
    "GFDL-CM4": "GFDL", "GFDL-ESM4": "GFDL",
    "GISS-E2-1-G": "GISS", "GISS-E2-1-H": "GISS",
    "HadGEM3-GC31-LL": "UKMO", "UKESM1-0-LL": "UKMO",
    "INM-CM4-8": "INM", "INM-CM5-0": "INM",
    "IPSL-CM6A-LR": "IPSL",
    "MIROC-ES2L": "MIROC", "MIROC6": "MIROC",
    "MRI-ESM2-0": "MRI",
    "NESM3": "NESM",
    "SAM0-UNICON": "SAM0",
}
ATMOS_FAMILY = dict(INST_FAMILY)
for _m in ("ACCESS-CM2", "ACCESS-ESM1-5", "HadGEM3-GC31-LL", "UKESM1-0-LL"):
    ATMOS_FAMILY[_m] = "UKMO-UM/ACCESS"

# ==============================================================================
# COUPLED 4-BOX EQUATORIAL-SUBTROPICAL PACIFIC ODE MODEL
# Published constants: Heede, Fedorov & Burls (2020 Table 2; 2021 §3),
# Seager et al. (2019 Methods Eqs. 11-16), Stuivenvolt-Allen & Fedorov (2026 Fig. 5C).
# ==============================================================================
CP_O = 4186.0
RHO_O = 1000.0
EPS_EXP = 0.48
H1, H2, H3 = 50.0, 50.0, 200.0
A1, A2, A3 = 1.36e13, 1.36e13, 2.60e13
V1, V2, V3, V4 = A1 * H1, A2 * H2, A3 * H3, 5.2e15
SW1, SW2, SW3 = 240.0, 240.0, 140.0
SIGMA_SB = 5.67e-8
E_LW = 0.18
RHO_AIR = 1.225
CL = 1.5e-3
L_EVAP = 2.26e6
P_S = 101325.0
SEC_PER_YR = 365.25 * 86400.0

def es_pa(T_K):
    Tc = T_K - 273.15
    return 610.94 * np.exp(17.625 * Tc / (Tc + 243.04))

def des_dT(T_K):
    Tc = T_K - 273.15
    return es_pa(T_K) * (17.625 * 243.04) / (Tc + 243.04) ** 2

def Q_lat(T_K, Va, RH, C_L=CL):
    return L_EVAP * C_L * RHO_AIR * Va * (1.0 - RH) * (0.622 / P_S) * es_pa(T_K)

def dQlat_dT(T_K, Va, RH, C_L=CL):
    return L_EVAP * C_L * RHO_AIR * Va * (1.0 - RH) * (0.622 / P_S) * des_dT(T_K)

class FourBoxPacific:
    def __init__(self, A_W=4.0e6, A_H=1.0e6, kappa_HS=0.05, lambda2_sw=0.0,
                 Va=(5.0, 5.0, 8.0), RH=(0.80, 0.80, 0.80), C_L=CL,
                 V3_mult=1.0, V4_mult=1.0):
        self.A_W = A_W
        self.A_H = A_H
        self.kappa_HS = kappa_HS
        self.lambda2_sw = lambda2_sw
        self.Va = Va
        self.RH = RH
        self.C_L = C_L
        self.V1, self.V2 = V1, V2
        self.V3 = V3 * V3_mult
        self.V4 = V4 * V4_mult
        self.T_ctrl, self.q_ctrl = self.solve_equilibrium(dF=(0.0, 0.0, 0.0), use_ctrl_ref=False)
        self.T_ctrl, self.q_ctrl = self.solve_equilibrium(dF=(0.0, 0.0, 0.0), use_ctrl_ref=True)

    def transport(self, T, T_ref=None):
        T1, T2, T3, T4 = T
        Teq = 0.5 * (T1 + T2)
        q_lin = self.A_H * (Teq - T3) + self.A_W * (T1 - T2)
        if T_ref is None or self.kappa_HS == 0.0:
            return q_lin
        arg = float(np.clip(-self.kappa_HS * (Teq - 0.5 * (T_ref[0] + T_ref[1])), -40.0, 40.0))
        return q_lin * np.exp(arg)

    def net_fluxes(self, T, dF=(0.0, 0.0, 0.0), T_ref=None):
        T1, T2, T3, T4 = T
        dT2 = 0.0 if T_ref is None else (T2 - T_ref[1])
        Q1 = SW1 + dF[0] - Q_lat(T1, self.Va[0], self.RH[0], self.C_L) - E_LW * SIGMA_SB * T1 ** 4
        Q2 = SW2 + dF[1] + self.lambda2_sw * dT2 - Q_lat(T2, self.Va[1], self.RH[1], self.C_L) - E_LW * SIGMA_SB * T2 ** 4
        Q3 = SW3 + dF[2] - Q_lat(T3, self.Va[2], self.RH[2], self.C_L) - E_LW * SIGMA_SB * T3 ** 4
        return Q1, Q2, Q3

    def rhs(self, T, dF=(0.0, 0.0, 0.0), use_ctrl_ref=True):
        T1, T2, T3, T4 = T
        T_ref = self.T_ctrl if use_ctrl_ref else None
        q = self.transport(T, T_ref)
        Q1, Q2, Q3 = self.net_fluxes(T, dF, T_ref)
        d1 = (A1 * Q1) / (RHO_O * CP_O * self.V1) + (q / self.V1) * (1.0 - EPS_EXP) * (T2 - T1)
        d2 = (A2 * Q2) / (RHO_O * CP_O * self.V2) + (q / self.V2) * (T4 - T2)
        d3 = (A3 * Q3) / (RHO_O * CP_O * self.V3) + (q / self.V3) * (EPS_EXP * (T2 - T3) + (1.0 - EPS_EXP) * (T1 - T3))
        d4 = (q / self.V4) * (T3 - T4)
        return np.array([d1, d2, d3, d4])

    def solve_equilibrium(self, dF=(0.0, 0.0, 0.0), use_ctrl_ref=True, x0=None, n_steps=1):
        if x0 is None:
            x0 = np.array([302.0, 297.0, 286.0, 286.0]) if not use_ctrl_ref else self.T_ctrl.copy()
        cur = x0.copy()
        for k in range(1, n_steps + 1):
            frac = k / n_steps
            dFk = tuple(frac * v for v in dF)
            sol = root(lambda T: self.rhs(T, dF=dFk, use_ctrl_ref=use_ctrl_ref), cur, method="hybr", tol=1e-13)
            if not sol.success:
                sol = root(lambda T: self.rhs(T, dF=dFk, use_ctrl_ref=use_ctrl_ref), cur, method="lm", tol=1e-13)
            assert sol.success, f"Root solver failed: {sol.message}"
            cur = sol.x
        T_ref = self.T_ctrl if use_ctrl_ref else None
        return cur, self.transport(cur, T_ref)

    def solve_fast_equilibrium(self, dF1, dF2):
        T3_0, T4_0 = self.T_ctrl[2], self.T_ctrl[3]
        sol = root(lambda T12: self.rhs(np.array([T12[0], T12[1], T3_0, T4_0]),
                                        dF=(dF1, dF2, 0.0), use_ctrl_ref=True)[:2],
                   self.T_ctrl[:2], tol=1e-13)
        assert sol.success
        return sol.x

    def linear_params(self):
        T1, T2, T3, T4 = self.T_ctrl
        q = self.q_ctrl
        lam1_lh = dQlat_dT(T1, self.Va[0], self.RH[0], self.C_L)
        lam2_lh = dQlat_dT(T2, self.Va[1], self.RH[1], self.C_L)
        lam1_lw = 4.0 * E_LW * SIGMA_SB * T1 ** 3
        lam2_lw = 4.0 * E_LW * SIGMA_SB * T2 ** 3
        L1 = lam1_lh + lam1_lw
        L2_nosw = lam2_lh + lam2_lw
        L2 = L2_nosw - self.lambda2_sw
        Locn1 = RHO_O * CP_O * q * (1.0 - EPS_EXP) / A1
        Locn2 = RHO_O * CP_O * q / A2
        L1_t = L1 + Locn1
        L2_t = L2 + Locn2
        G_star = T1 - T2
        M_star = T2 - T4
        B_tilde = (L1 / L2_t) * Locn2 * M_star - Locn1 * G_star
        aW = self.A_W / q
        aH = self.A_H / q
        bH = self.kappa_HS - aH
        aW_tilde = aW - 0.5 * bH
        D_tilde = L1_t * L2_t * (1.0 - (B_tilde / L1_t) * aW_tilde - (Locn2 * M_star / L2_t) * bH)
        lsw_crit = Locn2 - (L1 - L2_nosw) - bH * (Locn2 * M_star - Locn1 * G_star)
        return dict(
            L1=L1, L2=L2, L2_nosw=L2_nosw, Locn1=Locn1, Locn2=Locn2,
            L1_t=L1_t, L2_t=L2_t, g1=Locn1 / L1,
            g2=(Locn2 / L2 if abs(L2) > 1e-12 else np.nan),
            G_star=G_star, M_star=M_star, B_tilde=B_tilde,
            aW=aW, aH=aH, bH=bH, D_tilde=D_tilde, lsw_crit=lsw_crit, q=q,
        )

    def theorem1_dG(self, dF1, dF2, dT3, dT4):
        p = self.linear_params()
        num = (
            dF1 * (p["L2_t"] - p["Locn2"] * p["M_star"] * p["bH"])
            - dF2 * (p["L1"] - p["Locn1"] * p["G_star"] * p["bH"])
            - dT4 * p["Locn2"] * (p["L1"] - p["Locn1"] * p["G_star"] * p["bH"])
            - dT3 * p["aH"] * p["L2_t"] * p["B_tilde"]
        )
        return num / p["D_tilde"]

    def full_linear_eq_dT(self, dF1, dF2, dF3):
        J = np.zeros((4, 4))
        h = 1e-6
        for j in range(4):
            e = np.zeros(4)
            e[j] = h
            J[:, j] = (self.rhs(self.T_ctrl + e) - self.rhs(self.T_ctrl - e)) / (2.0 * h)
        b = np.array([
            A1 * dF1 / (RHO_O * CP_O * self.V1),
            A2 * dF2 / (RHO_O * CP_O * self.V2),
            A3 * dF3 / (RHO_O * CP_O * self.V3),
            0.0,
        ])
        return -np.linalg.solve(J, b), np.linalg.eigvals(J)

# ==============================================================================
# SECTION 1: THEOREM 1 VERIFICATION
# ==============================================================================
print("=== SECTION 1: THEOREM 1 (SATURATION PEAK & MASTER LINEARIZED RESPONSE) ===")
r_ratio = (1.0 - EPS_EXP) * 0.85
Tr_minus_T3 = 18.0
G_sat = lambda g2: (g2 / ((1.0 + r_ratio * g2) * (1.0 + g2))) * Tr_minus_T3
g2_opt_num = brentq(lambda g2: (G_sat(g2 + 1e-7) - G_sat(g2 - 1e-7)) / 2e-7, 0.1, 10.0)
g2_opt_exact = 1.0 / np.sqrt(r_ratio)
G_max_exact = Tr_minus_T3 / (1.0 + np.sqrt(r_ratio)) ** 2
assert abs(g2_opt_num - g2_opt_exact) < 1e-7
assert abs(r_ratio * g2_opt_num ** 2 - 1.0) < 1e-7
assert abs(G_sat(g2_opt_num) - G_max_exact) < 1e-9
print(f"1a. Liu-Huang saturation: g2_opt={g2_opt_num:.10f} (exact {g2_opt_exact:.10f}), "
      f"gamma1*gamma2={r_ratio * g2_opt_num**2:.10f}, G_max={G_max_exact:.6f} K")

m_base = FourBoxPacific(A_W=4.0e6, A_H=1.0e6, kappa_HS=0.05, lambda2_sw=0.0)
p_base = m_base.linear_params()
print(f"1b. Baseline nonlinear state: T1*={m_base.T_ctrl[0]-273.15:.2f} C, "
      f"T2*={m_base.T_ctrl[1]-273.15:.2f} C, T3*=T4*={m_base.T_ctrl[2]-273.15:.2f} C, "
      f"G*={p_base['G_star']:.3f} K, M*={p_base['M_star']:.3f} K, q*={p_base['q']/1e6:.2f} Sv")
print(f"    L1={p_base['L1']:.3f}, L2={p_base['L2']:.3f}, Locn1={p_base['Locn1']:.3f}, "
      f"Locn2={p_base['Locn2']:.3f} W m^-2 K^-1 | gamma1={p_base['g1']:.4f}, "
      f"gamma2={p_base['g2']:.4f}, gamma1*gamma2={p_base['g1']*p_base['g2']:.4f} (<1)")

for label, kHS, lsw in [
    ("Baseline+HS (SW=0.0)", 0.05, 0.0),
    ("Reviewer L2<0 case (kHS=0, SW=7.0)", 0.00, 7.0),
    ("CESM2 Strong Trades (SW=9.22, L2<0)", 0.05, 9.22),
]:
    m = FourBoxPacific(A_W=4.0e6, A_H=1.0e6, kappa_HS=kHS, lambda2_sw=lsw)
    p = m.linear_params()
    eps_F = 1e-5
    T12_p = m.solve_fast_equilibrium(eps_F, eps_F)
    T12_m = m.solve_fast_equilibrium(-eps_F, -eps_F)
    g_fast_fd = ((T12_p[0] - T12_p[1]) - (T12_m[0] - T12_m[1])) / (2.0 * eps_F)
    g_fast_th = m.theorem1_dG(1.0, 1.0, 0.0, 0.0)
    dT_lin, evals = m.full_linear_eq_dT(1.0, 1.0, 1.0)
    g_eq_jac = dT_lin[0] - dT_lin[1]
    g_eq_th = m.theorem1_dG(1.0, 1.0, dT_lin[2], dT_lin[3])
    err_f = abs(g_fast_th - g_fast_fd) / abs(g_fast_fd)
    err_e = abs(g_eq_th - g_eq_jac) / abs(g_eq_jac)
    assert np.all(np.real(evals) < 0) and p["D_tilde"] > 0 and p["L2_t"] > 0
    assert err_f < 1e-7 and err_e < 1e-7
    print(f"    [{label}] L2={p['L2']:+.3f}, L2_t={p['L2_t']:.3f}, D_tilde={p['D_tilde']:.3f} | "
          f"g_fast={g_fast_th:+.6f} (err={err_f:.2e}), g_inf={g_eq_th:+.6f} (err={err_e:.2e})")

# Bjerknes sign-invariance corollary:
# (i) Exact invariance at fixed background state (T*, q*, lambda2_sw) & prescribed (dT3, dT4);
# (ii) Interactive 4-box Box-3 coupling check showing dT3_crit stays strictly invariant while dT3 shifts slightly.
g_fast_0 = m_base.theorem1_dG(1.0, 1.0, 0.0, 0.0)
dT_0, _ = m_base.full_linear_eq_dT(1.0, 1.0, 1.0)
g_eq_0 = m_base.theorem1_dG(1.0, 1.0, dT_0[2], dT_0[3])
rhos_prescribed = []
for aw_sv in (0.0, 2.0, 4.0, 6.0):
    aW_t = (aw_sv * 1e6 / p_base["q"]) - 0.5 * p_base["bH"]
    D_t = p_base["L1_t"] * p_base["L2_t"] * (
        1.0 - (p_base["B_tilde"] / p_base["L1_t"]) * aW_t
        - (p_base["Locn2"] * p_base["M_star"] / p_base["L2_t"]) * p_base["bH"]
    )
    assert D_t > 0
    gf = g_fast_0 * (p_base["D_tilde"] / D_t)
    ge = g_eq_0 * (p_base["D_tilde"] / D_t)
    rhos_prescribed.append(gf / abs(ge))
assert max(rhos_prescribed) - min(rhos_prescribed) < 1e-12

# Interactive Box-3 check at fixed background state (T*, q*):
T1_0, T2_0, T3_0, T4_0 = m_base.T_ctrl
q_0 = m_base.q_ctrl
L3_0 = dQlat_dT(T3_0, m_base.Va[2], m_base.RH[2], m_base.C_L) + 4.0 * E_LW * SIGMA_SB * T3_0 ** 3
Locn3_0 = RHO_O * CP_O * q_0 / A3
H3_0 = EPS_EXP * (T2_0 - T3_0) + (1.0 - EPS_EXP) * (T1_0 - T3_0)
rhos_4box, dT3_4box = [], []
for aw_sv in (0.0, 2.0, 4.0, 6.0):
    aW = aw_sv * 1e6 / q_0
    aH = p_base["aH"]
    bH = p_base["bH"]
    c1, c2, c3 = aW - 0.5 * bH, -aW - 0.5 * bH, -aH
    G_s, M_s = p_base["G_star"], p_base["M_star"]
    M4 = np.array([
        [p_base["L1_t"] + p_base["Locn1"] * G_s * c1, -p_base["Locn1"] + p_base["Locn1"] * G_s * c2, p_base["Locn1"] * G_s * c3, 0.0],
        [p_base["Locn2"] * M_s * c1, p_base["L2_t"] + p_base["Locn2"] * M_s * c2, p_base["Locn2"] * M_s * c3, -p_base["Locn2"]],
        [-Locn3_0 * (1.0 - EPS_EXP) - Locn3_0 * H3_0 * c1, -Locn3_0 * EPS_EXP - Locn3_0 * H3_0 * c2, L3_0 + Locn3_0 - Locn3_0 * H3_0 * c3, 0.0],
        [0.0, 0.0, -1.0, 1.0],
    ])
    dT_4 = np.linalg.solve(M4, [1.0, 1.0, 1.0, 0.0])
    dT_f = np.linalg.solve(M4[:2, :2], [1.0, 1.0])
    rhos_4box.append((dT_f[0] - dT_f[1]) / abs(dT_4[0] - dT_4[1]))
    dT3_4box.append(float(dT_4[2]))
print(f"1c. Bjerknes sign-invariance (A_W=0..6 Sv/K, fixed background):")
print(f"    Prescribed (dT3, dT4): rho={rhos_prescribed[0]:.6f} invariant (spread {max(rhos_prescribed)-min(rhos_prescribed):.1e}); dT3_crit independent of A_W")
print(f"    Interactive 4-box eq : dT3 shifts {dT3_4box[0]:.4f}->{dT3_4box[-1]:.4f} K/(W m^-2), rho_4box shifts {rhos_4box[0]:.3f}->{rhos_4box[-1]:.3f} (signs unchanged)")

# ==============================================================================
# SECTION 2: THEOREM 2 VERIFICATION (NON-SINGULAR FAST & EQUILIBRIUM SIGN LAWS)
# ==============================================================================
print("\n=== SECTION 2: THEOREM 2 (FAST VS. EQUILIBRIUM SIGN BOUNDARIES & L2<=0 AUDIT) ===")
regimes = [
    ("Heede 2020/21 baseline (kHS=0, SW=0)",          dict(A_W=4e6, A_H=1e6, kappa_HS=0.00, lambda2_sw=0.00)),
    ("Reviewer L2<0 case (kHS=0, SW=7.0)",            dict(A_W=4e6, A_H=1e6, kappa_HS=0.00, lambda2_sw=7.00)),
    ("Baseline + Held-Soden (kHS=0.05, SW=0)",        dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=0.00)),
    ("CESM2 Weak Trades SW (+1.27, SA&F 2026)",       dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=1.27)),
    ("Intermediate SW (+4.00)",                       dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=4.00)),
    ("CESM2 Moderate Trades SW (+8.38, SA&F 2026)",   dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=8.38)),
    ("CESM2 Strong Trades SW (+9.22, SA&F/Fu)",       dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=9.22)),
    ("Seager 2019 Obs RH/W (SW=0, Route 1)",          dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=0.00, Va=(4.5, 6.5, 8.0), RH=(0.82, 0.75, 0.80))),
    ("Seager 2019 Obs RH/W + SW (+3.50, Route 3)",    dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=3.50, Va=(4.5, 6.5, 8.0), RH=(0.82, 0.75, 0.80))),
    ("Seager 2019 CMIP5-bias (RH2=0.84, W2=4.2)",     dict(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=1.27, Va=(5.0, 4.2, 8.0), RH=(0.79, 0.84, 0.80))),
]

for name, kw in regimes:
    m = FourBoxPacific(**kw)
    p = m.linear_params()
    g_f = m.theorem1_dG(1.0, 1.0, 0.0, 0.0)
    dT_lin, evals = m.full_linear_eq_dT(1.0, 1.0, 1.0)
    assert np.all(np.real(evals) < 0) and p["D_tilde"] > 0 and p["L2_t"] > 0
    g_e = dT_lin[0] - dT_lin[1]
    assert (g_f > 0) == (m.lambda2_sw < p["lsw_crit"])
    num_t3 = (p["L2_t"] - p["Locn2"] * p["M_star"] * p["bH"]) - (p["L1"] - p["Locn1"] * p["G_star"] * p["bH"])
    den_t3 = p["Locn2"] * (p["L1"] - p["Locn1"] * p["G_star"] * p["bH"]) + p["aH"] * p["L2_t"] * p["B_tilde"]
    assert den_t3 > 0
    dT3_crit = num_t3 / den_t3
    assert (g_e < 0) == (dT_lin[2] > dT3_crit)
    T_2x, _ = m.solve_equilibrium(dF=(3.93, 3.93, 3.93), n_steps=16)
    T_4x, _ = m.solve_equilibrium(dF=(7.86, 7.86, 7.86), n_steps=24)
    T_05x, _ = m.solve_equilibrium(dF=(-3.93, -3.93, -3.93), n_steps=16)
    dG_2x = (T_2x[0] - T_2x[1]) - p["G_star"]
    dG_4x = (T_4x[0] - T_4x[1]) - p["G_star"]
    dTm_4x = np.mean(T_4x[:3] - m.T_ctrl[:3])
    dG_05x = (T_05x[0] - T_05x[1]) - p["G_star"]
    dTm_05x = np.mean(T_05x[:3] - m.T_ctrl[:3])
    w_c_ratio = (dG_4x / dTm_4x) / (dG_05x / dTm_05x)
    print(f"  [{name:45s}] L2={p['L2']:+6.2f} | lsw_c={p['lsw_crit']:5.2f} | "
          f"g_f={g_f:+.4f} ({'+' if g_f>0 else '-'}) | g_inf={g_e:+.4f} ({'+' if g_e>0 else '-'}) | "
          f"dT3_c={dT3_crit:+.4f} vs dT3={dT_lin[2]:+.4f} | 2x={dG_2x:+.3f}K, 4x={dG_4x:+.3f}K, W/C={w_c_ratio:.2f}x")

# Explicit verification of Reviewer Request 1 counterexample (kappa_HS=0, lambda2_sw=7.0, L2=-0.2021 < 0)
m_rev = FourBoxPacific(A_W=4e6, A_H=1e6, kappa_HS=0.0, lambda2_sw=7.0)
pr = m_rev.linear_params()
dT_rev, ev_rev = m_rev.full_linear_eq_dT(1.0, 1.0, 1.0)
C3_rev = pr["Locn2"] * (pr["L1"] - pr["Locn1"] * pr["G_star"] * pr["bH"]) + pr["aH"] * pr["L2_t"] * pr["B_tilde"]
dT3_crit_rev = ((pr["L2_t"] - pr["Locn2"] * pr["M_star"] * pr["bH"]) - (pr["L1"] - pr["Locn1"] * pr["G_star"] * pr["bH"])) / C3_rev
g_rev_t3_0 = m_rev.theorem1_dG(1.0, 1.0, 0.0, 0.0)
g_rev_t3_L1 = m_rev.theorem1_dG(1.0, 1.0, 1.0 / pr["L1"], 1.0 / pr["L1"])
g_rev_4box = dT_rev[0] - dT_rev[1]
assert np.all(np.real(ev_rev) < 0) and pr["D_tilde"] > 0 and pr["L2_t"] > 0 and pr["B_tilde"] > 0
assert pr["L2"] < 0 and (0.0 >= 1.0 / pr["L2"])  # old singular benchmark vacuously holds at dT3=0
assert g_rev_t3_0 > 0 and 0.0 < dT3_crit_rev < 1.0 / pr["L1"]  # Route 2 under non-singular dF/L1 benchmark
assert g_rev_t3_L1 < 0 and g_rev_4box < 0
print(f"  Reviewer Request 1 counterexample (kHS=0, SW=7.0): L2={pr['L2']:+.4f} (<0), L2_t={pr['L2_t']:.3f}, "
      f"D_tilde={pr['D_tilde']:.2f} (stable), B_tilde={pr['B_tilde']:+.2f} (>0)")
print(f"    Old singular dF/L2={1.0/pr['L2']:+.4f} (<0): dT3=0 satisfies dT3>=dF/L2 yet g_inf(dT3=0)={g_rev_t3_0:+.6f} > 0!")
print(f"    Non-singular benchmark dF/L1={1.0/pr['L1']:+.4f} (> dT3_crit={dT3_crit_rev:+.5f} > 0): "
      f"g_inf(dF/L1)={g_rev_t3_L1:+.6f} < 0, g_inf(4-box eq, dT3={dT_rev[2]:+.4f})={g_rev_4box:+.6f} < 0")

# Vectorized adversarial verification of Non-Singular Theorem 2b across 200,000 random states
# covering L2 > 0, L2 = 0, L2 < 0, L2 = L1, B_tilde = 0, aW = 0, aH = 0, kHS = 0, and L2_eff <= 0!
rng_t2 = np.random.default_rng(202601)
N_scan = 200000
L1_s = rng_t2.uniform(0.05, 20.0, N_scan)
modes = rng_t2.integers(0, 4, N_scan)
L2_s = np.where(modes == 0, L1_s, np.where(modes == 1, 0.0, np.where(modes == 2, rng_t2.uniform(-15.0, 0.0, N_scan), rng_t2.uniform(0.0, L1_s))))
Locn1_s = rng_t2.uniform(0.05, 20.0, N_scan)
Locn2_s = rng_t2.uniform(np.maximum(0.05, -L2_s + 0.05), 30.0, N_scan)
G_s = rng_t2.uniform(0.0, 15.0, N_scan)
L2t_s = L2_s + Locn2_s
M_min = Locn1_s * G_s * L2t_s / (L1_s * Locn2_s)
M_s = M_min + np.where(rng_t2.random(N_scan) < 0.1, 0.0, rng_t2.uniform(0.0, 15.0, N_scan))
aW_s = np.where(rng_t2.random(N_scan) < 0.2, 0.0, rng_t2.uniform(0.0, 1.0, N_scan))
aH_s = np.where(rng_t2.random(N_scan) < 0.2, 0.0, rng_t2.uniform(0.0, 1.0, N_scan))
kHS_s = np.where(rng_t2.random(N_scan) < 0.2, 0.0, rng_t2.uniform(0.0, 2.0, N_scan))
bH_s = kHS_s - aH_s
L1t_s = L1_s + Locn1_s
Bt_s = (L1_s / L2t_s) * Locn2_s * M_s - Locn1_s * G_s
L2eff_s = L2t_s - Locn2_s * M_s * bH_s
Dt_s = L1t_s * L2eff_s - L2t_s * Bt_s * (aW_s - 0.5 * bH_s)
valid = Dt_s > 1e-9
L1eff_v = L1_s[valid] - Locn1_s[valid] * G_s[valid] * bH_s[valid]
C3_v = Locn2_s[valid] * L1eff_v + aH_s[valid] * L2t_s[valid] * Bt_s[valid]
dT3_v = 1.0 / L1_s[valid]
lhs_v = L2eff_s[valid] - L1eff_v - dT3_v * C3_v
rhs_v = (L1eff_v / L1_s[valid]) * (L2_s[valid] - L1_s[valid]) - (L2t_s[valid] / L1_s[valid]) * Bt_s[valid] * kHS_s[valid]
assert np.max(np.abs(lhs_v - rhs_v)) < 1e-10
assert np.all(L1eff_v > 0.0) and np.all(C3_v > 0.0)
assert np.all(lhs_v / Dt_s[valid] <= 1e-12)
strict_mask = L2_s[valid] < L1_s[valid] - 1e-9
assert np.all(lhs_v[strict_mask] / Dt_s[valid][strict_mask] < 0.0)
n_L2le0 = int(np.sum(L2_s[valid] <= 0.0))
n_L2effle0 = int(np.sum(L2eff_s[valid] <= 0.0))
print(f"  Adversarial Non-Singular Theorem 2b audit: {int(valid.sum())} valid coupled states "
      f"({n_L2le0} with L2<=0, {n_L2effle0} with L2_eff<=0) -> max id err={np.max(np.abs(lhs_v-rhs_v)):.2e}, 0 violations")

# Verify Theorem 2b under-saturated guarantee (both dF/L1 and dF/L2) AND Route 3 (over-saturated flushing B_tilde < 0)
m_under_sw = FourBoxPacific(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=1.27)
pu = m_under_sw.linear_params()
assert pu["B_tilde"] > 0 and pu["L1"] > pu["L2"] > 0
g_inf_under_L1 = m_under_sw.theorem1_dG(1.0, 1.0, 1.0 / pu["L1"], 1.0 / pu["L1"])
g_inf_under_L2 = m_under_sw.theorem1_dG(1.0, 1.0, 1.0 / pu["L2"], 1.0 / pu["L2"])
assert g_inf_under_L1 < 0 and g_inf_under_L2 < 0

m_seager_sw = FourBoxPacific(A_W=4e6, A_H=1e6, kappa_HS=0.05, lambda2_sw=3.50,
                             Va=(4.5, 6.5, 8.0), RH=(0.82, 0.75, 0.80))
ps = m_seager_sw.linear_params()
assert ps["B_tilde"] < 0 and ps["g1"] * ps["g2"] > 1.0
g_inf_s_L1 = m_seager_sw.theorem1_dG(1.0, 1.0, 1.0 / ps["L1"], 1.0 / ps["L1"])
g_inf_s_a10 = m_seager_sw.theorem1_dG(1.0, 1.0, 1.0 / ps["L2"], 1.0 / ps["L2"])
g_inf_s_a12 = m_seager_sw.theorem1_dG(1.0, 1.0, 1.2 / ps["L2"], 1.2 / ps["L2"])
assert g_inf_s_L1 > 0 and g_inf_s_a10 > 0 and g_inf_s_a12 < 0
print(f"  Under-saturated guarantee (SW=1.27, B_tilde={pu['B_tilde']:+.2f}>0): "
      f"g_inf(dF/L1)={g_inf_under_L1:+.4f} < 0, g_inf(dF/L2)={g_inf_under_L2:+.4f} < 0")
print(f"  Route 3 over-saturated check (Seager+SW=3.50, g1*g2={ps['g1']*ps['g2']:.2f}>1, B_tilde={ps['B_tilde']:+.2f}<0):")
print(f"    at dF/L1: g_inf={g_inf_s_L1:+.4f} > 0; at dF/L2: g_inf={g_inf_s_a10:+.4f} > 0; at 1.2*dF/L2: g_inf={g_inf_s_a12:+.4f} < 0")

# ==============================================================================
# SECTION 3: THEOREM 3 (TWO-TIMESCALE CROSSOVER & TWO-THRESHOLD EXPONENTIAL LAW)
# ==============================================================================
print("\n=== SECTION 3: THEOREM 3 (CROSSOVER LAW, TWO-THRESHOLD EXP LAW & BYRNE AUDIT) ===")
for rho in (0.3, 0.5, 1.0, 1.5, 2.0, 3.0):
    xa = np.log(1.0 + rho)
    xr = (1.0 + rho) + float(np.real(lambertw(-(1.0 + rho) * np.exp(-(1.0 + rho)), k=0)))
    xr_num = brentq(lambda x: (1.0 + rho) * (1.0 - np.exp(-x)) - x, 1e-9, 1.0 + rho + 5.0)
    assert abs(xr - xr_num) < 1e-12 and xr / xa > 2.0
    print(f"  rho={rho:3.1f}: xa={xa:.5f}, xr={xr:.5f}, ratio={xr/xa:.5f} (>2), "
          f"mu_crit*tau={1.0/rho:.4f}, mu_accel*tau={1.0+1.0/rho:.4f}")

m_dyn = FourBoxPacific(A_W=4.0e6, A_H=1.0e6, kappa_HS=0.05, lambda2_sw=1.27, V3_mult=6.0, V4_mult=6.0)
p_dyn = m_dyn.linear_params()
dT_dyn, ev_dyn = m_dyn.full_linear_eq_dT(1.0, 1.0, 1.0)
taus_yr = np.sort(-1.0 / (np.real(ev_dyn) * SEC_PER_YR))
g_f_d = m_dyn.theorem1_dG(1.0, 1.0, 0.0, 0.0)
g_e_d = dT_dyn[0] - dT_dyn[1]
rho_d = g_f_d / abs(g_e_d)

def find_crossover(sol, G0):
    G = (sol.y[0] - sol.y[1]) - G0
    ip = int(np.argmax(G))
    ic = ip + int(np.where(G[ip:] < 0.0)[0][0])
    tc = float(np.interp(0.0, [G[ic], G[ic - 1]], [sol.t[ic], sol.t[ic - 1]]))
    return tc, float(G[ip]), float(sol.t[ip]), float(G[-1])

sol_lin = solve_ivp(lambda t, y: m_dyn.rhs(y, dF=(0.01, 0.01, 0.01)) * SEC_PER_YR,
                    [0.0, 300.0], m_dyn.T_ctrl, rtol=1e-10, atol=1e-12, max_step=0.5)
t_ab_lin, _, _, _ = find_crossover(sol_lin, p_dyn["G_star"])
tau_eff_fit = t_ab_lin / np.log(1.0 + rho_d)
t_rmp_pred = tau_eff_fit * ((1.0 + rho_d) + float(np.real(lambertw(-(1.0 + rho_d) * np.exp(-(1.0 + rho_d)), k=0))))

sol_ab = solve_ivp(lambda t, y: m_dyn.rhs(y, dF=(3.93, 3.93, 3.93)) * SEC_PER_YR,
                   [0.0, 300.0], m_dyn.T_ctrl, rtol=1e-10, atol=1e-12, max_step=0.5)
t_ab_nl, pk_ab, tpk_ab, end_ab = find_crossover(sol_ab, p_dyn["G_star"])

sol_rmp = solve_ivp(lambda t, y: m_dyn.rhs(y, dF=(3.93 * t / 70.0, 3.93 * t / 70.0, 3.93 * t / 70.0)) * SEC_PER_YR,
                    [0.0, 300.0], m_dyn.T_ctrl, rtol=1e-10, atol=1e-12, max_step=0.5)
t_rmp_nl, pk_rmp, tpk_rmp, _ = find_crossover(sol_rmp, p_dyn["G_star"])
assert t_rmp_nl / t_ab_nl > 2.0
print(f"  Full 4-box ODE (SW=1.27, rho={rho_d:.3f}): eigenmode taus={[round(float(x),2) for x in taus_yr]} yr")
print(f"    Abrupt 2xCO2 flip={t_ab_nl:.2f} yr (peak {pk_ab:+.3f} K at yr {tpk_ab:.1f}, yr-300 {end_ab:+.3f} K)")
print(f"    1%/yr ramp flip={t_rmp_nl:.2f} yr (Lambert-W pred {t_rmp_pred:.2f} yr; ratio={t_rmp_nl/t_ab_nl:.3f} > 2)")

# Causal exponential forcing F(t) = F0*(exp(mu*t) - 1): exact closed-form dG, dG', dG'', t_infl
def exp_analytic(t, rho, tau, mu, F0=0.25, g_inf=-0.15):
    x = mu * tau
    ga = abs(g_inf)
    val = F0 * ga * (((rho * x - 1.0) / (1.0 + x)) * np.exp(mu * t)
                     - (((1.0 + rho) * x) / (1.0 + x)) * np.exp(-t / tau) + 1.0)
    d1 = F0 * ga * (mu / (1.0 + x)) * ((rho * x - 1.0) * np.exp(mu * t) + (1.0 + rho) * np.exp(-t / tau))
    d2 = F0 * ga * (mu / (tau * (1.0 + x))) * (x * (rho * x - 1.0) * np.exp(mu * t) - (1.0 + rho) * np.exp(-t / tau))
    return val, d1, d2

t_ex = np.linspace(0.0, 125.0, 1251)
exp_cases = [
    ("Sub-critical (rho=1.5,tau=50,mu=0.008)",          1.5, 50.0, 0.0080),
    ("Critical boundary (rho=1.5,tau=50,mu=mu_crit)",   1.5, 50.0, 1.0 / 75.0),
    ("Delayed-accel (rho=1.5,tau=50,mu=0.022)",         1.5, 50.0, 0.0220),
    ("Reviewer Req 2 (rho=2.0,tau=75,mu=0.010)",        2.0, 75.0, 0.0100),
    ("All-time accel (rho=2.0,tau=75,mu=0.0206)",       2.0, 75.0, 0.0206),
]
for lbl_e, rho_e, tau_e, mu_e in exp_cases:
    g_inf_e = -0.15
    g_f_e = rho_e * abs(g_inf_e)
    mu_c = 1.0 / (rho_e * tau_e)
    mu_a = (1.0 + rho_e) / (rho_e * tau_e)
    dG_an, d1_an, d2_an = exp_analytic(t_ex, rho_e, tau_e, mu_e, F0=0.25, g_inf=g_inf_e)
    sol_e = solve_ivp(lambda t, S: (0.25 * (np.exp(mu_e * t) - 1.0) - S) / tau_e,
                      [0.0, 125.0], [0.0], t_eval=t_ex, rtol=1e-11, atol=1e-13)
    dG_ode = g_f_e * 0.25 * (np.exp(mu_e * t_ex) - 1.0) - (g_f_e - g_inf_e) * sol_e.y[0]
    err_e = float(np.max(np.abs(dG_an - dG_ode)))
    assert err_e < 1e-11
    # Check exact initial curvature formula d2G(0) = F0 * g_fast * mu * (mu - mu_accel)
    d2_0_formula = 0.25 * g_f_e * mu_e * (mu_e - mu_a)
    assert abs(d2_an[0] - d2_0_formula) < 1e-15
    if mu_e < mu_c - 1e-12:
        assert np.all(d2_an < 0.0)
        t_pk = (tau_e / (1.0 + mu_e * tau_e)) * np.log((1.0 + rho_e) / (1.0 - rho_e * mu_e * tau_e))
        _, d1_pk, _ = exp_analytic(t_pk, rho_e, tau_e, mu_e, F0=0.25, g_inf=g_inf_e)
        assert abs(d1_pk) < 1e-12
        info_str = f"t_peak={t_pk:.2f} yr, d2<0 always"
    elif abs(mu_e - mu_c) < 1e-12:
        asymp = 0.25 * abs(g_inf_e) * (1.0 - np.exp(-t_ex / tau_e))
        assert np.max(np.abs(dG_an - asymp)) < 1e-13 and np.all(d2_an < 0.0)
        info_str = "exact F0|g_inf|(1-e^-t/tau), d2<0 always"
    elif mu_e < mu_a - 1e-12:
        x_e = mu_e * tau_e
        t_infl = (tau_e / (1.0 + x_e)) * np.log((1.0 + rho_e) / (x_e * (rho_e * x_e - 1.0)))
        _, _, d2_infl = exp_analytic(t_infl, rho_e, tau_e, mu_e, F0=0.25, g_inf=g_inf_e)
        assert abs(d2_infl) < 1e-14 and d2_an[0] < 0.0 and np.all(d1_an > 0.0)
        assert np.all(d2_an[t_ex < t_infl - 1e-6] < 0.0) and np.all(d2_an[t_ex > t_infl + 1e-6] > 0.0)
        info_str = f"d2(0)={d2_an[0]:+.2e} (<0), t_infl={t_infl:.2f} yr"
    else:
        assert d2_an[0] >= -1e-15 and np.all(d2_an[1:] > 0.0) and np.all(d1_an > 0.0)
        info_str = f"d2(0)={d2_an[0]:+.2e} (>=0), t_infl=0.00 yr"
    print(f"  [{lbl_e:45s}] mu*tau={mu_e*tau_e:.3f} vs ({1/rho_e:.3f}, {1+1/rho_e:.3f}) | "
          f"err={err_e:.1e} | dG(125)={dG_an[-1]:+.4f} K | {info_str}")

# Historical IPCC AR6 ERF & SSP2-4.5 / SSP5-8.5 trajectories + Byrne et al. (2025) second-order trends
yrs_hist = np.array([1850, 1900, 1950, 1970, 1980, 1990, 2000, 2010, 2019, 2024], dtype=float)
erf_hist = np.array([0.00, 0.25, 0.57, 0.85, 1.25, 1.52, 1.85, 2.25, 2.72, 2.95], dtype=float)
mu_hist = float(np.polyfit(yrs_hist[1:] - 1900.0, np.log(erf_hist[1:]), 1)[0])

F_245 = PchipInterpolator(np.concatenate([yrs_hist, [2040, 2060, 2080, 2100, 2150, 2200]]),
                          np.concatenate([erf_hist, [3.65, 4.25, 4.50, 4.60, 4.60, 4.60]]))
F_585 = PchipInterpolator(np.concatenate([yrs_hist, [2040, 2060, 2080, 2100, 2150, 2200]]),
                          np.concatenate([erf_hist, [4.30, 5.95, 7.60, 8.80, 9.50, 9.50]]))

t_50_85 = np.linspace(1950.0, 1985.0, 351)
t_85_24 = np.linspace(1985.0, 2024.0, 391)
mu_50_85 = float(np.polyfit(t_50_85 - 1950.0, np.log(F_245(t_50_85)), 1)[0])
mu_85_24 = float(np.polyfit(t_85_24 - 1985.0, np.log(F_245(t_85_24)), 1)[0])
print(f"  IPCC AR6 historical ERF: 1900-2024 mu_hist={mu_hist:.4f} yr^-1 (doubling={np.log(2)/mu_hist:.1f} yr); "
      f"sub-periods 1950-1985 mu={mu_50_85:.4f}, 1985-2024 mu={mu_85_24:.4f} yr^-1")

t_grid = np.linspace(1850.0, 2200.0, 3501)
dt_g = t_grid[1] - t_grid[0]
def slow_manifold(F_vals, g_f, g_e, tau):
    S = np.zeros_like(F_vals)
    al = np.exp(-dt_g / tau)
    for k in range(1, len(F_vals)):
        S[k] = S[k - 1] * al + 0.5 * (F_vals[k] + F_vals[k - 1]) * (1.0 - al)
    return g_f * F_vals - (g_f - g_e) * S

def cross_after_2020(t_arr, G_arr):
    idx = np.where((t_arr >= 2020.0) & (G_arr < 0.0))[0]
    i0 = int(idx[0])
    if i0 == 0 or G_arr[i0 - 1] <= 0.0:
        return float(t_arr[i0])
    return float(np.interp(0.0, [G_arr[i0], G_arr[i0 - 1]], [t_arr[i0], t_arr[i0 - 1]]))

def byrne_second_order(t_arr, G_arr, L_yr, start=1870, end=2024):
    yrs = np.arange(start, end + 1, dtype=float)
    G_yr = np.interp(yrs, t_arr, G_arr)
    slopes = np.array([np.polyfit(yrs[s:s + L_yr], G_yr[s:s + L_yr], 1)[0] * 10.0
                       for s in range(len(yrs) - L_yr + 1)])
    starts = yrs[:len(yrs) - L_yr + 1]
    return float(np.polyfit(starts, slopes, 1)[0] * 100.0)  # (K/dec) per century

for label, rv, tv in [
    ("CMIP-like weak thermostat",     0.4, 30.0),
    ("Moderate ocean thermostat",     1.0, 50.0),
    ("Strong thermostat / SO delay",  1.5, 60.0),
    ("Very strong SO-delayed (ICON)", 2.0, 75.0),
]:
    g245 = slow_manifold(F_245(t_grid), rv * 0.15, -0.15, tv)
    g585 = slow_manifold(F_585(t_grid), rv * 0.15, -0.15, tv)
    m1 = (t_grid >= 1950) & (t_grid <= 1985)
    m2 = (t_grid >= 1985) & (t_grid <= 2024)
    sl1 = float(np.polyfit(t_grid[m1], g245[m1], 1)[0] * 10.0)
    sl2 = float(np.polyfit(t_grid[m2], g245[m2], 1)[0] * 10.0)
    s2_30 = byrne_second_order(t_grid, g245, 30)
    s2_80 = byrne_second_order(t_grid, g245, 80)
    s2_130 = byrne_second_order(t_grid, g245, 130)
    yc245 = cross_after_2020(t_grid, g245)
    yc585 = cross_after_2020(t_grid, g585)
    mu_c = 1.0 / (rv * tv)
    mu_a = (1.0 + rv) / (rv * tv)
    if rv >= 1.0:
        assert yc245 < yc585
    if abs(rv - 1.5) < 1e-9:
        # Reviewer Request 2 check: mu_crit=0.0111 < mu_hist < mu_accel=0.0278 ->
        # positive dG(2024) and positive Byrne 1870-2024 2nd-order trend, BUT negative 1950-2024 sub-period accel!
        assert g245[1740] > 0 and (sl2 - sl1) < 0 and s2_30 > 0 and s2_80 > 0 and s2_130 > 0
    if abs(rv - 2.0) < 1e-9:
        # mu_accel=0.0200 < mu_hist -> positive on BOTH Byrne 1870-2024 AND 1950-2024 sub-period accel!
        assert g245[1740] > 0 and (sl2 - sl1) > 0 and s2_30 > 0 and s2_80 > 0 and s2_130 > 0
    print(f"  [{label:30s}] mu_c={mu_c:.4f}, mu_a={mu_a:.4f}: dG(2024)={g245[1740]:+.3f} K, "
          f"sl(50-85)={sl1:+.4f}, sl(85-24)={sl2:+.4f} (accel={sl2-sl1:+.4f} K/dec) | "
          f"Byrne2nd(30/80/130)={s2_30:+.4f}/{s2_80:+.4f}/{s2_130:+.4f} | flip 245={yc245:.1f}, 585={yc585:.1f}")

m_hist = FourBoxPacific(A_W=4.0e6, A_H=1.0e6, kappa_HS=0.05, lambda2_sw=1.27, V3_mult=10.0, V4_mult=10.0)
p_mh = m_hist.linear_params()
dT_mh, ev_mh = m_hist.full_linear_eq_dT(1.0, 1.0, 1.0)
taus_mh = np.sort(-1.0 / (np.real(ev_mh) * SEC_PER_YR))
rho_mh = m_hist.theorem1_dG(1.0, 1.0, 0.0, 0.0) / abs(dT_mh[0] - dT_mh[1])
sol_mh_lin = solve_ivp(lambda t, y: m_hist.rhs(y, dF=(0.01, 0.01, 0.01)) * SEC_PER_YR,
                       [0.0, 400.0], m_hist.T_ctrl, rtol=1e-10, atol=1e-12, max_step=0.5)
t_ab_mh, _, _, _ = find_crossover(sol_mh_lin, p_mh["G_star"])
tau_eff_mh = t_ab_mh / np.log(1.0 + rho_mh)
yc_nl = {}
for scen, F_fn in (("SSP2-4.5", F_245), ("SSP5-8.5", F_585)):
    sol_h = solve_ivp(lambda t, y: m_hist.rhs(y, dF=(float(F_fn(t)),) * 3) * SEC_PER_YR,
                      [1850.0, 2200.0], m_hist.T_ctrl, t_eval=np.arange(1850.0, 2201.0, 1.0),
                      rtol=1e-9, atol=1e-11)
    Gh = (sol_h.y[0] - sol_h.y[1]) - p_mh["G_star"]
    sl1 = float(np.polyfit(sol_h.t[100:136], Gh[100:136], 1)[0] * 10.0)
    sl2 = float(np.polyfit(sol_h.t[135:175], Gh[135:175], 1)[0] * 10.0)
    b30 = byrne_second_order(sol_h.t, Gh, 30)
    b80 = byrne_second_order(sol_h.t, Gh, 80)
    b130 = byrne_second_order(sol_h.t, Gh, 130)
    yc_nl[scen] = cross_after_2020(sol_h.t, Gh)
    assert Gh[174] > 0 and (sl2 - sl1) > 0 and b30 > 0 and b80 > 0 and b130 > 0 and Gh[350] < 0
    print(f"  Nonlinear 4-box {scen} (tau_eff={tau_eff_mh:.2f} yr, mu_c={1/(rho_mh*tau_eff_mh):.4f}, mu_a={(1+rho_mh)/(rho_mh*tau_eff_mh):.4f}): "
          f"dG(2024)={Gh[174]:+.3f} K, sl(50-85)={sl1:+.4f}, sl(85-24)={sl2:+.4f} (accel={sl2-sl1:+.4f}), "
          f"Byrne2nd={b30:+.4f}/{b80:+.4f}/{b130:+.4f}, flip={yc_nl[scen]:.1f}, dG(2100)={Gh[250]:+.3f}, dG(2200)={Gh[350]:+.3f} K")
assert yc_nl["SSP2-4.5"] < yc_nl["SSP5-8.5"]

# ==============================================================================
# SECTION 4: THEOREM 4 (EXACT MINIMUM AVERAGING INTERVAL L_min)
# ==============================================================================
print("\n=== SECTION 4: THEOREM 4 (MINIMUM AVERAGING INTERVAL L_min) ===")
def var_ar1_mean(L, sigma, phi):
    if abs(phi) < 1e-12:
        return (sigma ** 2) / L
    F_fac = (1.0 + phi) / (1.0 - phi) - (2.0 * phi * (1.0 - phi ** L)) / (L * (1.0 - phi) ** 2)
    return (sigma ** 2 / L) * F_fac

rng = np.random.default_rng(2026)
for phi_t, L_t in ((0.25, 10), (0.85, 30)):
    n_mc, burn = 30000, 60
    x = np.zeros((n_mc, L_t + burn))
    esd = np.sqrt(1.0 - phi_t ** 2)
    for k in range(1, L_t + burn):
        x[:, k] = phi_t * x[:, k - 1] + rng.normal(0.0, esd, size=n_mc)
    v_mc = float(np.var(x[:, burn:].mean(axis=1), ddof=1))
    v_ex = var_ar1_mean(L_t, 1.0, phi_t)
    assert abs(v_mc - v_ex) / v_ex < 0.025
    print(f"  AR(1) exact variance check (phi={phi_t}, L={L_t}): exact={v_ex:.6f}, MC={v_mc:.6f}")

lens_raw = np.frombuffer(zlib.decompress(base64.b64decode(CESM2_LENS_B64)), dtype=np.float64).reshape(100, 3)
sd_lens_50_100 = float(np.std(lens_raw[:, 2], ddof=1))
sig_eff_lens = sd_lens_50_100 / np.sqrt(1.0 / 50.0 + 1.0 / 100.0)
sE_A, pE_A, sI_A, pI_A = 0.50, 0.00, 0.12, 0.85
sd_50_100_A = np.sqrt(var_ar1_mean(50, sE_A, pE_A) + var_ar1_mean(100, sE_A, pE_A)
                      + var_ar1_mean(50, sI_A, pI_A) + var_ar1_mean(100, sI_A, pI_A))
sE_B, pE_B, sI_B, pI_B = 0.50, 0.25, 0.22, 0.85
sd_50_100_B = np.sqrt(var_ar1_mean(50, sE_B, pE_B) + var_ar1_mean(100, sE_B, pE_B)
                      + var_ar1_mean(50, sI_B, pI_B) + var_ar1_mean(100, sI_B, pI_B))
sd_eff_A = np.sqrt(sE_A ** 2 * (1 + pE_A) / (1 - pE_A) + sI_A ** 2 * (1 + pI_A) / (1 - pI_A))
sd_eff_B = np.sqrt(sE_B ** 2 * (1 + pE_B) / (1 - pE_B) + sI_B ** 2 * (1 + pI_B) / (1 - pI_B))
print(f"  CESM2-LENS empirical SD(50yr-100yr)={sd_lens_50_100:.4f} K -> asymptotic sigma_eff={sig_eff_lens:.3f} K yr^0.5")
print(f"  Regime A (Moderate-IPO: sE=0.50, pE=0.00; sI=0.12, pI=0.85): ann SD={np.hypot(sE_A,sI_A):.3f} K, "
      f"SD_50_100={sd_50_100_A:.4f} K, sigma_eff={sd_eff_A:.3f} K yr^0.5")
print(f"  Regime B (High-IPO 41/59%: sE=0.50, pE=0.25; sI=0.22, pI=0.85): ann SD={np.hypot(sE_B,sI_B):.3f} K, "
      f"SD_50_100={sd_50_100_B:.4f} K, sigma_eff={sd_eff_B:.3f} K yr^0.5")

def min_L(dG_abs, sE, pE, sI, pI, z=1.96, two_windows=True):
    m_fac = 2.0 if two_windows else 1.0
    for L in range(1, 5001):
        se = np.sqrt(m_fac * (var_ar1_mean(L, sE, pE) + var_ar1_mean(L, sI, pI)))
        if dG_abs >= z * se:
            return L
    return -1

z_sig = 1.959964   # 95% two-sided significance (50% power)
z_pow = 3.241516   # 95% two-sided significance with 90% detection power (z_0.025 + z_0.10)
for sname, dg in [
    ("Weak / Historical (|dG|=0.20 K)",          0.20),
    ("2xCO2 eq / SSP2-4.5 (|dG|=0.40 K)",        0.40),
    ("SSP5-8.5 constrained (|dG|=0.64 K)",       0.64),
    ("4xCO2 equilibrium (|dG|=0.894 K)",         0.894),
]:
    LA_enso = min_L(dg, sE_A, pE_A, 0.0, 0.0, z_sig, True)
    LB_enso = min_L(dg, sE_B, pE_B, 0.0, 0.0, z_sig, True)
    LB_enso_pow = min_L(dg, sE_B, pE_B, 0.0, 0.0, z_pow, True)
    LA_sig, LA_pow = min_L(dg, sE_A, pE_A, sI_A, pI_A, z_sig, True), min_L(dg, sE_A, pE_A, sI_A, pI_A, z_pow, True)
    LB_sig, LB_pow = min_L(dg, sE_B, pE_B, sI_B, pI_B, z_sig, True), min_L(dg, sE_B, pE_B, sI_B, pI_B, z_pow, True)
    assert LB_sig > LB_enso and LB_pow > LB_sig and LA_pow > LA_sig
    print(f"  {sname:37s}: Mod-IPO={LA_sig:3d}/{LA_pow:3d} yr (ENSO-A={LA_enso:2d}) | "
          f"High-IPO={LB_sig:3d}/{LB_pow:3d} yr (ENSO-B={LB_enso:2d}/{LB_enso_pow:3d}, ratio={LB_sig/LB_enso:.2f}x/{LB_pow/LB_enso_pow:.2f}x)")

# ==============================================================================
# SECTION 5: AUDIT & BAYESIAN REANALYSIS OF STUIVENVOLT-ALLEN & FEDOROV (2026)
# ==============================================================================
print("\n=== SECTION 5: AUDIT OF STUIVENVOLT-ALLEN & FEDOROV (2026, ZENODO 16942897) ===")
models = [r[0] for r in CMIP6_25]
W = np.array([r[1] for r in CMIP6_25])
E = np.array([r[2] for r in CMIP6_25])
G = np.array([r[3] for r in CMIP6_25])

def ols_fit(w, e, g):
    X = np.column_stack([np.ones_like(w), w, e])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ g)
    res = g - X @ b
    df = len(g) - 3
    s2 = float(np.sum(res ** 2) / df)
    R2 = float(1.0 - np.sum(res ** 2) / np.sum((g - g.mean()) ** 2))
    return b, XtX_inv, s2, R2, df, res, X

beta, XtX_inv, s2, R2, df, resid, X = ols_fit(W, E, G)
rmse = np.sqrt(s2)
x0 = np.array([1.0, -0.043, 3.0])
y_exact = float(x0 @ beta)
se_mean = float(np.sqrt(s2 * (x0 @ XtX_inv @ x0)))
se_pred = float(np.sqrt(s2 * (1.0 + x0 @ XtX_inv @ x0)))
t95 = float(stats.t.ppf(0.975, df=df))
p_str_043 = float(stats.t.cdf(-y_exact / se_pred, df=df))

y_fig6_tao = -2.1893 + (-53.2202 * (0.043752 * -1.0)) + (0.1969 * 3.0)
y_exact_tao = float(np.array([1.0, -0.043752, 3.0]) @ beta)
assert abs(y_fig6_tao - 0.7299) < 1e-3 and abs(y_exact - 0.7003) < 1e-3
assert se_pred / 0.05 > 6.0

x_era25 = np.array([1.0, -0.036, 2.5])
x_era30 = np.array([1.0, -0.036, 3.0])
y_e25, se_e25 = float(x_era25 @ beta), float(np.sqrt(s2 * (1.0 + x_era25 @ XtX_inv @ x_era25)))
y_e30, se_e30 = float(x_era30 @ beta), float(np.sqrt(s2 * (1.0 + x_era30 @ XtX_inv @ x_era30)))
p_str_e25, p_str_e30 = float(stats.t.cdf(-y_e25 / se_e25, df=df)), float(stats.t.cdf(-y_e30 / se_e30, df=df))
assert (y_e25 - t95 * se_e25) < 0 and (y_e30 - t95 * se_e30) < 0

print(f"5a. Exact 25-model OLS: beta=[{beta[0]:.6f}, {beta[1]:.6f}, {beta[2]:.6f}], R2={R2:.6f}, RMSE={rmse:.4f} C (df={df})")
print(f"    At (-0.043, 3.0): y_exact={y_exact:.4f} C (plot.figure.6.py L176 at TAO 0.043752 gives {y_fig6_tao:.4f} C; exact at TAO={y_exact_tao:.4f} C)")
print(f"    SE_mean={se_mean:.4f} C (95% CI [{y_exact-t95*se_mean:+.3f}, {y_exact+t95*se_mean:+.3f}]), "
      f"SE_pred={se_pred:.4f} C ({se_pred/0.05:.2f}x +/-0.05; 95% PI [{y_exact-t95*se_pred:+.3f}, {y_exact+t95*se_pred:+.3f}], P(str)={p_str_043:.2%})")
print(f"    At ERA5 (-0.036, 2.5..3.0): 95% PI=[{y_e25-t95*se_e25:+.3f}, {y_e25+t95*se_e25:+.3f}] to [{y_e30-t95*se_e30:+.3f}, {y_e30+t95*se_e30:+.3f}], "
      f"P(str)={p_str_e30:.1%}..{p_str_e25:.1%}")

H_diag = np.diag(X @ XtX_inv @ X.T)
cooks_D = (resid ** 2 / (3.0 * s2)) * (H_diag / (1.0 - H_diag) ** 2)
i_maxD = int(np.argmax(cooks_D))
assert models[i_maxD] == "CESM2" and cooks_D[i_maxD] > 0.55
print(f"5b. Max Cook's D: {models[i_maxD]} D={cooks_D[i_maxD]:.4f} (resid={resid[i_maxD]:+.4f} C, leverage={H_diag[i_maxD]:.4f})")

def family_ols(fmap):
    fams = sorted(set(fmap.values()))
    wf = np.array([np.mean([W[i] for i, m in enumerate(models) if fmap[m] == f]) for f in fams])
    ef = np.array([np.mean([E[i] for i, m in enumerate(models) if fmap[m] == f]) for f in fams])
    gf = np.array([np.mean([G[i] for i, m in enumerate(models) if fmap[m] == f]) for f in fams])
    return fams, wf, ef, gf, ols_fit(wf, ef, gf)

fams16, W16, E16, G16, fit16 = family_ols(INST_FAMILY)
fams15, W15, E15, G15, fit15 = family_ols(ATMOS_FAMILY)
mask_nc = np.array([m not in ("CESM2", "CESM2-WACCM") for m in models])
fit23 = ols_fit(W[mask_nc], E[mask_nc], G[mask_nc])

for lbl, fit in [("16-family OLS", fit16), ("15-family OLS", fit15), ("23-model (no CESM2)", fit23)]:
    bf, invf, s2f, R2f, dff, _, _ = fit
    yf = float(x0 @ bf)
    sepf = float(np.sqrt(s2f * (1.0 + x0 @ invf @ x0)))
    tf = float(stats.t.ppf(0.975, df=dff))
    print(f"    {lbl:20s}: R2={R2f:.4f}, RMSE={np.sqrt(s2f):.4f} | y(-0.043,3.0)={yf:.4f}, "
          f"95% PI=[{yf-tf*sepf:+.3f}, {yf+tf*sepf:+.3f}], P(str)={stats.t.cdf(-yf/sepf, df=dff):.2%}")

lofo_err = []
for fam in fams16:
    tr = np.array([INST_FAMILY[m] != fam for m in models])
    te = ~tr
    btr, *_ = ols_fit(W[tr], E[tr], G[tr])
    Xte = np.column_stack([np.ones(te.sum()), W[te], E[te]])
    lofo_err.extend(G[te] - Xte @ btr)
lofo_err = np.array(lofo_err)
lofo_rmse = float(np.sqrt(np.mean(lofo_err ** 2)))
lofo_r2 = float(1.0 - np.sum(lofo_err ** 2) / np.sum((G - G.mean()) ** 2))
print(f"    LOFO CV (16 families): RMSE={lofo_rmse:.4f} C, R2_LOFO={lofo_r2:.4f}")

def bayesian_mc(fit, n_mc=200000, seed=42):
    bf, invf, s2f, _, dff, _, _ = fit
    r_mc = np.random.default_rng(seed)
    L_chol = np.linalg.cholesky(invf)
    chi2_s = r_mc.chisquare(dff, size=n_mc)
    sig2_s = (dff * s2f) / chi2_s
    sig_s = np.sqrt(sig2_s)
    z_b = r_mc.standard_normal((n_mc, 3))
    beta_s = bf[None, :] + (z_b @ L_chol.T) * sig_s[:, None]
    out = {}
    for prior_name in ("Box-Uniform", "Obs-Gaussian/AR6-LogN"):
        if prior_name == "Box-Uniform":
            w_s = -r_mc.uniform(0.036, 0.047, size=n_mc)
            e_s = r_mc.uniform(2.5, 4.0, size=n_mc)
        else:
            w_s = -np.clip(r_mc.normal(0.0415, 0.0035, size=n_mc), 0.025, 0.060)
            e_s = np.clip(np.exp(r_mc.normal(np.log(3.0), 0.20, size=n_mc)), 1.5, 6.0)
        y_s = beta_s[:, 0] + beta_s[:, 1] * w_s + beta_s[:, 2] * e_s + r_mc.normal(0.0, sig_s)
        out[prior_name] = (
            float(np.median(y_s)),
            float(np.percentile(y_s, 2.5)),
            float(np.percentile(y_s, 97.5)),
            float(np.mean(y_s > 0.0)),
        )
    return out

for lbl, fit in [("25-model OLS", (beta, XtX_inv, s2, R2, df, resid, X)),
                 ("16-family OLS", fit16), ("23-model (no CESM2)", fit23)]:
    res_mc = bayesian_mc(fit)
    for pn, (med, lo95, hi95, pw) in res_mc.items():
        assert 0.90 < pw < 0.999
        print(f"    Bayes MC [{lbl:19s} | {pn:21s}]: median={med:+.3f} C, "
              f"95% PI=[{lo95:+.3f}, {hi95:+.3f}], P(weaken)={pw:.2%}")

ltm = np.array(NOAA_20CR_LTM12)
rng_b = np.random.default_rng(12345)
boot_means = ltm[rng_b.integers(0, 12, size=(50000, 12))].mean(axis=1)
ci_ltm = (float(np.percentile(boot_means, 2.5)), float(np.percentile(boot_means, 97.5)))
assert (ci_ltm[1] - ci_ltm[0]) / (0.03714 - 0.03671) > 18.0
print(f"5d. NOAA 20CRv3 12-month LTM artifact: mean={ltm.mean():.5f}, seasonal SD={ltm.std(ddof=1):.5f}, "
      f"boot 95% CI=[{ci_ltm[0]:.5f}, {ci_ltm[1]:.5f}] (width {(ci_ltm[1]-ci_ltm[0])/(0.03714-0.03671):.1f}x ERA5)")

w_l, g_l = lens_raw[:, 0], lens_raw[:, 2]
reg_l = stats.linregress(w_l, g_l)
sd_w_l, sd_g_l = float(np.std(w_l, ddof=1)), float(np.std(g_l, ddof=1))
rho_req = float(reg_l.rvalue * np.sqrt(3.0))
sig_ghist = sd_g_l / np.sqrt(3.0)
mu_a_imp = rho_req * sd_w_l / sig_ghist
assert abs(reg_l.rvalue - 0.4109) < 1e-3 and 0.65 < rho_req < 0.80
print(f"5e. CESM2 LENS (N=100) Fig. S3A: r={reg_l.rvalue:+.4f} (p={reg_l.pvalue:.2e}), "
      f"slope={reg_l.slope:+.2f}+/-{reg_l.stderr:.2f} K/(N m^-2)")
print(f"    Null RTM (G_fut indep of tau_hist, Var_fut/Var_hist=2): req rho(tau,G)={rho_req:.3f}, "
      f"implied |mu_a|={mu_a_imp:.5f} N m^-2 K^-1 (cf. Fig 5D ~0.0108)")

pi_diffs = [(r[0], r[4] - r[3]) for r in CMIP6_25 if r[4] is not None]
non_acc = [abs(d) for m, d in pi_diffs if m != "ACCESS-ESM1-5"]
acc_diff = [d for m, d in pi_diffs if m == "ACCESS-ESM1-5"][0]
assert max(non_acc) < 0.01 and abs(acc_diff - 0.419867) < 1e-3
print(f"5f. Archived PI-AB vs SSP-HIST ({len(pi_diffs)} shared regression models): "
      f"{len(non_acc)}/{len(pi_diffs)} within {max(non_acc):.4f} C; ACCESS-ESM1-5 diff={acc_diff:+.4f} C")

# ==============================================================================
# SECTION 6: REANALYSIS & AUDIT OF CHUNG ET AL. (2025, ZENODO 14575519)
# ==============================================================================
print("\n=== SECTION 6: REANALYSIS OF CHUNG ET AL. (2025, ZENODO 14575519) ===")
dT40 = np.array([r[0] for r in CHUNG_EQ_40])
dG40 = np.array([r[1] for r in CHUNG_EQ_40])
warm_m = dT40 > 0
cold_m = dT40 < 0
assert int(np.sum(dG40[warm_m] < 0)) == 23 and int(warm_m.sum()) == 24
assert int(np.sum(dG40[cold_m] > 0)) == 13 and int(cold_m.sum()) == 16
sl_warm0 = float(np.sum(dT40[warm_m] * dG40[warm_m]) / np.sum(dT40[warm_m] ** 2))
sl_cold0 = float(np.sum(dT40[cold_m] * dG40[cold_m]) / np.sum(dT40[cold_m] ** 2))
X1 = np.column_stack([np.ones(40), dT40])
X2 = np.column_stack([np.ones(40), dT40, dT40 ** 2])
b1, *_ = np.linalg.lstsq(X1, dG40, rcond=None)
b2, *_ = np.linalg.lstsq(X2, dG40, rcond=None)
rss1 = float(np.sum((dG40 - X1 @ b1) ** 2))
rss2 = float(np.sum((dG40 - X2 @ b2) ** 2))
F_quad = ((rss1 - rss2) / 1.0) / (rss2 / 37.0)
p_quad = float(stats.f.sf(F_quad, 1, 37))
se_b2 = np.sqrt(np.diag((rss2 / 37.0) * np.linalg.inv(X2.T @ X2)))
print(f"6a. 40 equilibrium/paleo runs: 23/24 warm weaken, 13/16 cold strengthen")
print(f"    Through-origin slopes: warm={sl_warm0:+.4f}, cold={sl_cold0:+.4f} K/K (ratio={sl_warm0/sl_cold0:.2f}x)")
print(f"    Quadratic fit: b_quad={b2[2]:+.5f}+/-{se_b2[2]:.5f} K^-1, F(1,37)={F_quad:.3f}, p={p_quad:.4f}")

rmap = {r[3]: (r[0], r[1]) for r in CHUNG_EQ_40}
pairs = [
    ("CESM2 4xCO2", "CESM2 0.5xCO2"),
    ("CNRM-CM6-1 4xCO2", "CNRM-CM6-1 0.5xCO2"),
    ("CanESM5 4xCO2", "CanESM5 0.5xCO2"),
    ("GISS-E2-1-G 4xCO2", "GISS-E2-1G 0.5xCO2"),
    ("HadGEM3-GC31-LL 4xCO2", "HadGEM3-GC31-LL 0.5xCO2"),
    ("MIROC6 4xCO2", "MIROC6 0.5xCO2"),
    ("MRI-ESM2-0 4xCO2", "MRI-ESM2 0.5xCO2"),
    ("CESM2 solp4p", "CESM2 solm4p"),
    ("CanESM5 solp4p", "CanESM5 solm4p"),
    ("IPSL-CM6A-LR solp4p", "IPSL-CM6A-LR solm4p"),
    ("MRI-ESM2-0 solp4p", "MRI-ESM2-0 solm4p"),
]
sw = np.array([rmap[a][1] / rmap[a][0] for a, _ in pairs])
sc = np.array([rmap[b][1] / rmap[b][0] for _, b in pairs])
t_pr = stats.ttest_rel(sw, sc)
w_pr = stats.wilcoxon(sw - sc)
assert int(np.sum(sw < sc)) == 11 and t_pr.pvalue < 0.002 and w_pr.pvalue < 0.002
print(f"6b. Paired same-model warm vs cold (N=11): warm steeper in 11/11 pairs! "
      f"mean warm={sw.mean():+.4f} vs cold={sc.mean():+.4f} K/K ({sw.mean()/sc.mean():.2f}x), "
      f"t_10={t_pr.statistic:.3f} (p={t_pr.pvalue:.4f}), Wilcoxon p={w_pr.pvalue:.4f}")

proxy = np.frombuffer(zlib.decompress(base64.b64decode(CHUNG_PROXY_B64)), dtype=np.float64).reshape(801, 3)
p_dT, p_clark, p_tier = proxy[:, 0], proxy[:, 1], proxy[:, 2]

def neff_bartlett(x, y):
    x0, y0 = x - x.mean(), y - y.mean()
    N = len(x)
    r1x = float(np.corrcoef(x0[:-1], x0[1:])[0, 1])
    r1y = float(np.corrcoef(y0[:-1], y0[1:])[0, 1])
    n_ar1 = N * (1.0 - r1x * r1y) / (1.0 + r1x * r1y)
    s = 1.0
    for k in range(1, 100):
        rkx = float(np.corrcoef(x0[:-k], x0[k:])[0, 1])
        rky = float(np.corrcoef(y0[:-k], y0[k:])[0, 1])
        if rkx * rky <= 0.0:
            break
        s += 2.0 * (1.0 - k / N) * rkx * rky
    return r1x, r1y, n_ar1, N / s

rng_p = np.random.default_rng(2025)
for pname, py in (("Clark et al. (2024)", p_clark), ("Tierney et al. (2019)", p_tier)):
    reg = stats.linregress(p_dT, py)
    r1x, r1y, n1, nb = neff_bartlett(p_dT, py)
    t_eff = float(reg.rvalue * np.sqrt((nb - 2.0) / (1.0 - reg.rvalue ** 2)))
    p_eff = float(2.0 * stats.t.sf(abs(t_eff), df=nb - 2.0))
    bl, n_blk = 40, len(p_dT) // 40
    starts = rng_p.integers(0, len(p_dT) - bl + 1, size=(5000, n_blk))
    idx = (starts[:, :, None] + np.arange(bl)[None, None, :]).reshape(5000, n_blk * bl)
    sx, sy = p_dT[idx], py[idx]
    mx, my = sx.mean(axis=1, keepdims=True), sy.mean(axis=1, keepdims=True)
    sl_bb = np.sum((sx - mx) * (sy - my), axis=1) / np.sum((sx - mx) ** 2, axis=1)
    ci_bb = (float(np.percentile(sl_bb, 2.5)), float(np.percentile(sl_bb, 97.5)))
    assert p_eff < 0.05 and ci_bb[1] < 0.0
    print(f"6c. Proxy {pname:21s}: slope={reg.slope:+.4f} K/K, r={reg.rvalue:.4f}, "
          f"N_eff(AR1)={n1:.1f}, N_eff(Bartlett)={nb:.1f}, t_eff={t_eff:.2f} (p={p_eff:.4f}), "
          f"BlockBoot95=[{ci_bb[0]:+.4f}, {ci_bb[1]:+.4f}]")

elapsed = time.perf_counter() - t_start
print(f"\nALL ASSERTIONS PASSED in {elapsed:.2f} s.")
