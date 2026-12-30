#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-009914:
Iron isotope fractionation during high-pressure melting of plume mantle sources.

Uses ONLY Python 3 standard library, numpy, and scipy (no network, no external files required).
Reproduces every benchmark, statistical reanalysis, thermoelastic calculation,
recalibration scenario, Monte Carlo identifiability bound, and required precision threshold
reported in SOLUTION.md, and asserts internal consistency.
"""

import math
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
from scipy import optimize, stats


# =============================================================================
# 1. Fundamental Physical Constants & Harmonic High-T Prefactors
# =============================================================================
HBAR = 1.054571817e-34    # J s (CODATA 2018)
KB = 1.380649e-23         # J K^-1 (CODATA 2018)
AMU = 1.66053906660e-27   # kg (CODATA 2018)
R_GAS = 8.314462618       # J mol^-1 K^-1

M54 = 53.93960899 * AMU
M56 = 55.93493633 * AMU
M57 = 56.93539284 * AMU

B1_56_HARMONIC = 1000.0 * (HBAR**2) / (8.0 * KB**2) * (1.0 / M54 - 1.0 / M56)
B1_57_HARMONIC = 1000.0 * (HBAR**2) / (8.0 * KB**2) * (1.0 / M54 - 1.0 / M57)


# =============================================================================
# 2. Published Experimental Datasets (Verbatim from Opened Sources)
# =============================================================================
# Tao et al. (2026) Supplementary Table 1 (300 K DAC-NRIXS)
ALM_P  = np.array([2.13, 8.46, 15.23, 21.67, 28.27])
ALM_SP = np.array([0.13, 0.44,  0.23,  0.44,  0.08])
ALM_F  = np.array([109.2, 123.1, 163.7, 175.0, 191.6])
ALM_SF = np.array([11.4,  12.5,  15.1,  18.6,  21.8])

# Nie et al. (2021) Table 3 ambient almandine (0.0001 GPa, 110 +/- 14 N/m)
ALM6_P  = np.concatenate([[0.0001], ALM_P])
ALM6_SP = np.concatenate([[1e-4],   ALM_SP])
ALM6_F  = np.concatenate([[110.0],  ALM_F])
ALM6_SF = np.concatenate([[14.0],   ALM_SF])

# Tao et al. (2026) Supplementary Table 1 andradite (3-pt fit excludes 1.08 GPa)
AND3_P  = np.array([9.37, 15.53, 25.37])
AND3_SP = np.array([0.29,  0.48,  0.37])
AND3_F  = np.array([231.1, 240.3, 255.9])
AND3_SF = np.array([24.9,  15.4,  17.9])

AND4_P  = np.array([1.08, 9.37, 15.53, 25.37])
AND4_SP = np.array([0.03, 0.29,  0.48,  0.37])
AND4_F  = np.array([182.8, 231.1, 240.3, 255.9])
AND4_SF = np.array([15.6,  24.9,  15.4,  17.9])

# Liu et al. (2017) Supplementary Table 2 basaltic glass (0-26 GPa subset & 35.1 GPa jump)
BAS3_P  = np.array([0.0001, 9.5, 25.8])
BAS3_SP = np.array([1e-4,   0.3,  0.6])
BAS3_F  = np.array([187.9, 193.3, 218.3])
BAS3_SF = np.array([9.1,   20.0,  26.4])
BAS_35_F, BAS_35_SF = 300.1, 29.6

# Embedded representative benchmark cells from Tao et al. (2026) Supplementary Tables 2, 3, 4
# (Allows full standalone verification even when the optional .xlsx file is absent)
TAO_BENCH_T2_S1 = [
    # (f, expected_delta_cl_minus_delta0_permil) — Dauphas 2014 Step 1 (T=1573.15 K, B1=2853)
    (0.01, 2.7431429201065463e-2),
    (0.10, 2.2970026904439767e-2),
    (0.20, 1.8597883289917801e-2),
    (0.50, 8.8369962639872294e-3),
]
TAO_BENCH_T2_S2 = [
    # (f, expected_delta_cl_minus_delta0_permil) — Tao revised ambient Step 2 (T=1573.15 K, B1=2853)
    (0.01, 7.2460887726597936e-2),
    (0.10, 6.6032031572562003e-2),
    (0.20, 5.9300946871907186e-2),
]
TAO_BENCH_T3_GP = [
    # (P, T, f, R0, expected_delta57_cl_permil) — Garnet Peridotite Table 3 (delta0=0.05, B1=4284)
    (3.8,  1882.0, 0.10, 0.036, 0.1079),
    (12.6, 1988.0, 0.10, 0.036, 0.07472),
    (21.0, 2172.0, 0.10, 0.036, 0.04901),
    (3.8,  1882.0, 0.10, 0.10,  0.1329),
    (12.6, 1988.0, 0.10, 0.10,  0.09699),
    (21.0, 2172.0, 0.10, 0.10,  0.06751),
    (3.8,  1882.0, 0.10, 0.25,  0.1639),
    (21.0, 2172.0, 0.10, 0.25,  0.09172),
    (3.8,  1882.0, 0.01, 0.40,  0.1959),
    (21.0, 2172.0, 0.20, 0.40,  0.09406),
]
TAO_BENCH_T4_EC = [
    # (P, T, f, R0, expected_delta57_cl_permil) — Eclogite Table 4 (delta0=0.15, B1=4284)
    (8.5,  1943.0, 0.10, 0.136, 0.2725),
    (14.9, 2071.0, 0.10, 0.136, 0.2428),
    (22.6, 2187.0, 0.10, 0.136, 0.2171),
    (8.5,  1943.0, 0.10, 0.20,  0.2824),
    (14.9, 2071.0, 0.10, 0.20,  0.2516),
    (22.6, 2187.0, 0.10, 0.20,  0.2249),
    (8.5,  1943.0, 0.10, 0.30,  0.2918),
    (22.6, 2187.0, 0.10, 0.30,  0.2326),
    (8.5,  1943.0, 0.01, 0.40,  0.3142),
    (22.6, 2187.0, 0.20, 0.40,  0.2254),
]

# Stixrude & Lithgow-Bertelloni (2022) MGD EOS parameters + Holland & Powell (2011) andradite
SLB_MINERALS = {
    "Almandine":     dict(V0=1.1543e-4, K0_GPa=173.89637, Kp0=4.91341, Theta0=741.38227, gamma0=1.06493, q0=1.42169, n_atoms=20),
    "Pyrope":        dict(V0=1.1308e-4, K0_GPa=170.23964, Kp0=4.11067, Theta0=823.23783, gamma0=1.01422, q0=1.42169, n_atoms=20),
    "Forsterite":    dict(V0=4.3603e-5, K0_GPa=127.95550, Kp0=4.21796, Theta0=809.19770, gamma0=0.99280, q0=2.10671, n_atoms=7),
    "Fayalite":      dict(V0=4.6290e-5, K0_GPa=136.48558, Kp0=4.88157, Theta0=618.96116, gamma0=1.08388, q0=2.88055, n_atoms=7),
    "Mg-Wadsleyite": dict(V0=4.0515e-5, K0_GPa=168.70106, Kp0=4.12303, Theta0=845.20132, gamma0=1.20388, q0=2.21007, n_atoms=7),
    "Mg-Ringwoodite":dict(V0=3.9493e-5, K0_GPa=184.89993, Kp0=4.22034, Theta0=875.13511, gamma0=1.10720, q0=2.39042, n_atoms=7),
    "Andradite_MGD": dict(V0=1.3204e-4, K0_GPa=158.8,     Kp0=5.68,    Theta0=760.0,     gamma0=1.10,    q0=1.5,     n_atoms=20),
}

# Deng et al. (2020) Supplementary Table 1 FPMD silicate melt EOS (T0 = 3000 K)
DENG_FE2 = dict(V0=1180.10, K0=26.76, Kp=2.80, Kpp=0.01, a=35.70, b=71.10, c=36.60)
DENG_FE3 = dict(V0=1204.69, K0=23.18, Kp=3.22, Kpp=0.01, a=34.53, b=68.64, c=35.27)


# =============================================================================
# 3. Core Models: Dauphas (2014) Melting, Regression, MGD & Melt EOS
# =============================================================================
def dauphas_weights(f, R0, K2=1.0, K3=4.5):
    """Exact Dauphas (2014) fractional melting weights with smooth analytical K3 -> K2 limit."""
    x = 1.0 - f
    Q = x**K3
    R = x**K2
    R_cl = R0 * (1.0 - Q) / (1.0 - R)
    fe3_cl = R_cl / (1.0 + R_cl)
    E = (R + R0 * Q) / (1.0 + R0 - R - R0 * Q)
    A = math.log((R + R0 * Q) / (1.0 + R0))
    if abs(K3 - K2) > 1e-10:
        S = x**(K2 - K3)
        U = x**(K3 - K2)
        B = math.log((1.0 + R0) * S / (R0 + S))
        C = (R0 / (1.0 + R0)) * ((U - 1.0) / (1.0 + R0 * U))
        D = (K3 / (K2 - K3)) * B
    else:
        lnx = math.log(x)
        C = 0.0
        D = K2 * (R0 / (1.0 + R0)) * lnx
    w2 = -E * A
    w3l = -E * D
    w3s = -E * (C - D)
    return R_cl, fe3_cl, w2, w3l, w3s


def melting_model(T, f, R0, F2l, F3l, F2s, F3s, delta0=0.0, K2=1.0, K3=4.5, prefactor=4284.0):
    R_cl, fe3_cl, w2, w3l, w3s = dauphas_weights(f, R0, K2, K3)
    d_2l_2s = prefactor * (F2l - F2s) / (T**2)
    d_3l_2l = prefactor * (F3l - F2l) / (T**2)
    d_3s_2s = prefactor * (F3s - F2s) / (T**2)
    d_cl_minus_d0 = w2 * d_2l_2s + w3l * d_3l_2l + w3s * d_3s_2s
    return dict(
        R_cl=R_cl, fe3_cl=fe3_cl,
        d_cl_minus_d0=d_cl_minus_d0, d_cl=d_cl_minus_d0 + delta0,
        d_2l_2s=d_2l_2s, d_3l_2l=d_3l_2l, d_3s_2s=d_3s_2s,
        w2=w2, w3l=w3l, w3s=w3s,
        alpha_2l=w2 - w3l, alpha_3l=w3l, alpha_2s=-w2 - w3s, alpha_3s=w3s,
    )


def fit_wls(x, y, sy):
    w = 1.0 / (sy**2)
    Sw = np.sum(w)
    Swx = np.sum(w * x)
    Swy = np.sum(w * y)
    Swxx = np.sum(w * x * x)
    Swxy = np.sum(w * x * y)
    Delta = Sw * Swxx - Swx**2
    a = (Swxx * Swy - Swx * Swxy) / Delta
    b = (Sw * Swxy - Swx * Swy) / Delta
    var_a = Swxx / Delta
    var_b = Sw / Delta
    cov_ab = -Swx / Delta
    chi2 = float(np.sum(w * (y - (a + b * x))**2))
    dof = len(x) - 2
    mswd = chi2 / dof
    return dict(
        a=float(a), sa=math.sqrt(var_a),
        b=float(b), sb=math.sqrt(var_b),
        cov_ab=float(cov_ab), chi2=chi2, dof=dof, mswd=mswd,
        sa_rel=math.sqrt(var_a * mswd), sb_rel=math.sqrt(var_b * mswd),
    )


def fit_york(x, y, sx, sy):
    """Exact York et al. (2004, Am. J. Phys. 72:367) linear regression (uncorrelated x, y errors)."""
    b = fit_wls(x, y, sy)["b"]
    wx = 1.0 / np.maximum(sx, 1e-12)**2
    wy = 1.0 / sy**2
    for _ in range(300):
        W = (wx * wy) / (wx + (b**2) * wy)
        SW = np.sum(W)
        xbar = np.sum(W * x) / SW
        ybar = np.sum(W * y) / SW
        U = x - xbar
        V = y - ybar
        beta = W * (U / wy + b * V / wx)
        b_new = float(np.sum(W * beta * V) / np.sum(W * beta * U))
        if abs(b_new - b) < 1e-13:
            b = b_new
            break
        b = b_new
    a = float(ybar - b * xbar)
    x_adj = xbar + beta
    x_adj_bar = np.sum(W * x_adj) / SW
    u = x_adj - x_adj_bar
    var_b = float(1.0 / np.sum(W * u**2))
    var_a = float(1.0 / SW + (x_adj_bar**2) * var_b)
    cov_ab = float(-x_adj_bar * var_b)
    chi2 = float(np.sum(W * (y - a - b * x)**2))
    dof = len(x) - 2
    return dict(
        a=a, sa=math.sqrt(var_a), b=b, sb=math.sqrt(var_b),
        cov_ab=cov_ab, chi2=chi2, dof=dof, mswd=chi2 / dof,
    )


def debye_integral(x):
    if x < 1e-6:
        return 1.0 - 3.0 * x / 8.0 + x * x / 20.0
    nodes, weights = np.polynomial.legendre.leggauss(32)
    t = 0.5 * x * (nodes + 1.0)
    w = 0.5 * x * weights
    return float((3.0 / (x**3)) * np.sum(w * (t**3) / np.expm1(t)))


def slb_pressure(V, T, V0, K0_GPa, Kp0, Theta0, gamma0, q0, n_atoms, T0=300.0):
    f = 0.5 * ((V0 / V)**(2.0 / 3.0) - 1.0)
    P_iso = 3.0 * K0_GPa * f * ((1.0 + 2.0 * f)**2.5) * (1.0 + 1.5 * (Kp0 - 4.0) * f)
    a_ii = 6.0 * gamma0
    a_iikk = -12.0 * gamma0 + 36.0 * gamma0**2 - 18.0 * q0 * gamma0
    theta_sq = 1.0 + a_ii * f + 0.5 * a_iikk * f**2
    Theta = Theta0 * math.sqrt(max(theta_sq, 1e-6))
    gamma = (1.0 + 2.0 * f) * (a_ii + a_iikk * f) / (6.0 * theta_sq)
    Eth_T = 3.0 * n_atoms * R_GAS * T * debye_integral(Theta / T)
    Eth_0 = 3.0 * n_atoms * R_GAS * T0 * debye_integral(Theta / T0)
    P_th = (gamma / V) * (Eth_T - Eth_0) * 1e-9
    return P_iso + P_th


def slb_volume(P_GPa, T, params):
    V0 = params["V0"]
    return optimize.brentq(lambda V: slb_pressure(V, T, **params) - P_GPa, 0.55 * V0, 1.25 * V0)


def deng_melt_P(V, T, V0, K0, Kp, Kpp, a, b, c, T0=3000.0):
    f = 0.5 * ((V0 / V)**(2.0 / 3.0) - 1.0)
    c2 = 1.5 * (Kp - 4.0)
    c3 = 1.5 * (K0 * Kpp + Kp * (Kp - 7.0) + 143.0 / 9.0)
    P_iso = 3.0 * K0 * f * ((1.0 + 2.0 * f)**2.5) * (1.0 + c2 * f + c3 * f**2)
    B_th = (a - b * (V / V0) + c * (V / V0)**2) / 1000.0
    return P_iso + B_th * (T - T0)


def deng_melt_V(P_GPa, T, p):
    V0 = p["V0"]
    return optimize.brentq(lambda V: deng_melt_P(V, T, **p) - P_GPa, 0.45 * V0, 1.35 * V0)


def fit_gamma_fe(P_arr, F_arr, sF_arr, mineral_params):
    V0 = mineral_params["V0"]
    V_arr = np.array([slb_volume(p, 300.0, mineral_params) for p in P_arr])
    x = np.log(V0 / V_arr)
    sol = optimize.least_squares(lambda th: (th[0] * np.exp(2.0 * th[1] * x) - F_arr) / sF_arr, [F_arr[0], 1.5])
    F0, gFe = sol.x
    cov = np.linalg.inv(sol.jac.T @ sol.jac)
    return float(F0), math.sqrt(cov[0, 0]), float(gFe), math.sqrt(cov[1, 1])


# =============================================================================
# 4. Main Verification Suite
# =============================================================================
def main():
    print("=" * 78)
    print("VERIFICATION SUITE — PC-009914 (High-Pressure Mantle Melting Fe Isotopes)")
    print("=" * 78)

    # --- CHECK 1: Fundamental harmonic prefactors ---
    print("\n[1] Harmonic high-T prefactors:")
    print(f"    B1(56Fe/54Fe) = {B1_56_HARMONIC:.2f} K^2 m/N (Tao Excel Table 2: 2853; Tao text: 2904)")
    print(f"    B1(57Fe/54Fe) = {B1_57_HARMONIC:.2f} K^2 m/N (Tao Excel Tables 3-4: 4284; Tao text: 4281)")
    assert abs(B1_56_HARMONIC - 2904.49) < 0.05
    assert abs(B1_57_HARMONIC - 4284.17) < 0.05

    # --- CHECK 2: Exact benchmark reproduction of Tao et al. (2026) Tables 2-4 ---
    print("\n[2] Benchmark reproduction of Tao et al. (2026) Tables 2, 3, 4:")
    max_e_s1 = max(abs(melting_model(1573.15, f, 0.043, 199, 351, 197, 255, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - exp)
                   for f, exp in TAO_BENCH_T2_S1)
    max_e_s2 = max(abs(melting_model(1573.15, f, 0.036, 193, 362, 149, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - exp)
                   for f, exp in TAO_BENCH_T2_S2)
    max_e_t3 = max(abs(melting_model(T, f, R0, 193+1.09*P, 362, 149+4.05*P, 216+1.56*P, 0.05, 1.0, 4.5, 4284.0)["d_cl"] - exp)
                   for P, T, f, R0, exp in TAO_BENCH_T3_GP)
    max_e_t4 = max(abs(melting_model(T, f, R0, 193+1.09*P, 362, 101+3.43*P, 216+1.56*P, 0.15, 1.0, 4.5, 4284.0)["d_cl"] - exp)
                   for P, T, f, R0, exp in TAO_BENCH_T4_EC)
    print(f"    Embedded benchmark: T2-S1 max|err|={max_e_s1:.2e}, T2-S2={max_e_s2:.2e}, T3={max_e_t3:.2e}, T4={max_e_t4:.2e} permil")
    assert max_e_s1 < 1e-14 and max_e_s2 < 1e-14 and max_e_t3 < 5.1e-5 and max_e_t4 < 5.1e-5

    # Optional full-workbook check (all 526 cells) if local workbook is present
    xlsx_path = "/workspace/work/PC-009914/papers/tao2026_supp.xlsx"
    if os.path.exists(xlsx_path):
        ns = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with zipfile.ZipFile(xlsx_path) as z:
            sst = []
            if "xl/sharedStrings.xml" in z.namelist():
                root = ET.fromstring(z.read("xl/sharedStrings.xml"))
                for si in root.findall("main:si", ns):
                    sst.append("".join(t.text or "" for t in si.findall(".//main:t", ns)))
            def load_sheet(idx):
                root = ET.fromstring(z.read(f"xl/worksheets/sheet{idx}.xml"))
                out = {}
                for c in root.findall(".//main:c", ns):
                    v = c.find("main:v", ns)
                    if v is not None and v.text is not None:
                        val = sst[int(v.text)] if c.attrib.get("t") == "s" else v.text
                        try:
                            val = float(val)
                        except ValueError:
                            pass
                        out[c.attrib["r"]] = val
                return out
            t2, t3, t4 = load_sheet(2), load_sheet(3), load_sheet(4)
        e_all = []
        for r in range(45, 58):
            e_all.append(abs(melting_model(1573.15, t2[f"I{r}"], 0.043, 199, 351, 197, 255, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"Y{r}"]))
        for r in range(83, 96):
            e_all.append(abs(melting_model(1573.15, t2[f"I{r}"], 0.036, 193, 362, 149, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"Y{r}"]))
        for col in ["M", "O", "Q", "S"]:
            P, T = t2[f"{col}140"], t2[f"{col}139"]
            for r in range(142, 147):
                e_all.append(abs(melting_model(T, t2[f"K{r}"], 0.036, 193+1.09*P, 362, 149+4.05*P, 266, 0.0, 1.0, 4.5, 2853.0)["d_cl_minus_d0"] - t2[f"{col}{r}"]))
        for R0, sr in [(0.036, 52), (0.06, 59), (0.10, 66), (0.15, 73), (0.25, 80), (0.40, 87)]:
            for dr in range(5):
                r = sr + dr
                f = t3[f"J{r}"]
                for col in ["L", "N", "P", "R", "T", "V", "X", "Z", "AB", "AD"]:
                    P, T = t3[f"{col}50"], t3[f"{col}49"]
                    e_all.append(abs(melting_model(T, f, R0, 193+1.09*P, 362, 149+4.05*P, 216+1.56*P, 0.05, 1.0, 4.5, 4284.0)["d_cl"] - t3[f"{col}{r}"]))
        for R0, sr in [(0.136, 52), (0.20, 59), (0.30, 66), (0.40, 73)]:
            for dr in range(5):
                r = sr + dr
                f = t4[f"J{r}"]
                for col in ["L", "N", "P", "R", "T", "V", "X", "Z", "AB"]:
                    P, T = t4[f"{col}50"], t4[f"{col}49"]
                    e_all.append(abs(melting_model(T, f, R0, 193+1.09*P, 362, 101+3.43*P, 216+1.56*P, 0.15, 1.0, 4.5, 4284.0)["d_cl"] - t4[f"{col}{r}"]))
        print(f"    Full Excel workbook check ({len(e_all)} cells): max|err| = {max(e_all):.2e} permil [PASS]")
        assert len(e_all) == 526 and max(e_all) < 5.1e-5

    # --- CHECK 3: Forensic WLS / York (2004) Regression Reanalysis ---
    print("\n[3] Forensic WLS & York (2004) regression of DAC-NRIXS compression slopes:")
    wls_alm  = fit_wls(ALM_P,  ALM_F,  ALM_SF)
    wls_and3 = fit_wls(AND3_P, AND3_F, AND3_SF)
    wls_bas3 = fit_wls(BAS3_P, BAS3_F, BAS3_SF)
    yk_alm   = fit_york(ALM_P,  ALM_F,  ALM_SP,  ALM_SF)
    yk_alm6  = fit_york(ALM6_P, ALM6_F, ALM6_SP, ALM6_SF)
    yk_and3  = fit_york(AND3_P, AND3_F, AND3_SP, AND3_SF)
    yk_and4  = fit_york(AND4_P, AND4_F, AND4_SP, AND4_SF)
    yk_bas3  = fit_york(BAS3_P, BAS3_F, BAS3_SP, BAS3_SF)

    print(f"    Almandine (5 pts): WLS(rel) = {wls_alm['a']:.2f}+/-{wls_alm['sa_rel']:.2f} + ({wls_alm['b']:.3f}+/-{wls_alm['sb_rel']:.3f})P  [Tao: 100.72+/-5.80, 3.43+/-0.42]")
    print(f"                       York     = {yk_alm['a']:.2f}+/-{yk_alm['sa']:.2f} + ({yk_alm['b']:.3f}+/-{yk_alm['sb']:.3f})P  (MSWD={wls_alm['mswd']:.4f}, factor={yk_alm['sb']/0.42:.2f}x)")
    print(f"    Almandine (+Nie21):York     = {yk_alm6['a']:.2f}+/-{yk_alm6['sa']:.2f} + ({yk_alm6['b']:.3f}+/-{yk_alm6['sb']:.3f})P")
    print(f"    Andradite (3 pts): WLS(rel) = {wls_and3['a']:.2f}+/-{wls_and3['sa_rel']:.2f} + ({wls_and3['b']:.3f}+/-{wls_and3['sb_rel']:.3f})P  [Tao: 216.22+/-0.51, 1.56+/-0.03]")
    print(f"                       York     = {yk_and3['a']:.2f}+/-{yk_and3['sa']:.2f} + ({yk_and3['b']:.3f}+/-{yk_and3['sb']:.3f})P  (MSWD={wls_and3['mswd']:.6f}, factor={yk_and3['sb']/0.03:.1f}x)")
    print(f"    Andradite (4 pts): York     = {yk_and4['a']:.2f}+/-{yk_and4['sa']:.2f} + ({yk_and4['b']:.3f}+/-{yk_and4['sb']:.3f})P  (MSWD={yk_and4['mswd']:.4f})")
    print(f"    Basalt gl (3 pts): WLS(rel) = {wls_bas3['a']:.2f}+/-{wls_bas3['sa_rel']:.2f} + ({wls_bas3['b']:.3f}+/-{wls_bas3['sb_rel']:.3f})P  [Tao slope: 1.09]")
    print(f"                       York     = {yk_bas3['a']:.2f}+/-{yk_bas3['sa']:.2f} + ({yk_bas3['b']:.3f}+/-{yk_bas3['sb']:.3f})P  (MSWD={wls_bas3['mswd']:.4f})")

    # Assert exact forensic match to Tao et al. Fig. 2a printed numbers
    assert abs(wls_alm["a"] - 100.72) < 0.01 and abs(wls_alm["sa_rel"] - 5.80) < 0.01
    assert abs(wls_alm["b"] - 3.433) < 0.005 and abs(wls_alm["sb_rel"] - 0.417) < 0.005
    assert abs(wls_and3["a"] - 216.22) < 0.01 and abs(wls_and3["sa_rel"] - 0.51) < 0.01
    assert abs(wls_and3["b"] - 1.561) < 0.005 and abs(wls_and3["sb_rel"] - 0.027) < 0.005
    assert abs(wls_bas3["b"] - 1.091) < 0.005

    # Hypothesis tests
    z_and_zero = yk_and3["b"] / yk_and3["sb"]
    p_and_zero = float(2.0 * stats.norm.sf(abs(z_and_zero)))
    diff_alm_and = yk_alm["b"] - yk_and3["b"]
    se_alm_and = math.hypot(yk_alm["sb"], yk_and3["sb"])
    z_alm_and = diff_alm_and / se_alm_and
    p_alm_and = float(2.0 * stats.norm.sf(abs(z_alm_and)))
    z_bas_zero = yk_bas3["b"] / yk_bas3["sb"]
    p_bas_zero = float(2.0 * stats.norm.sf(abs(z_bas_zero)))
    jump_bas = BAS_35_F - BAS3_F[-1]
    s_jump_bas = math.hypot(BAS_35_SF, BAS3_SF[-1])
    print(f"    Tests: H0(b_and=0) z={z_and_zero:.2f}, p={p_and_zero:.3f} | "
          f"H0(b_alm=b_and) diff={diff_alm_and:.3f}+/-{se_alm_and:.3f}, z={z_alm_and:.2f}, p={p_alm_and:.3f} | "
          f"H0(b_bas=0) z={z_bas_zero:.2f}, p={p_bas_zero:.3f}")
    print(f"    Liu (2017) glass jump 25.8->35.1 GPa: +{jump_bas:.1f}+/-{s_jump_bas:.1f} N/m ({jump_bas/s_jump_bas:.2f} sigma)")
    assert p_and_zero > 0.35 and p_alm_and > 0.30 and p_bas_zero > 0.25

    # --- CHECK 4: Analytical Decomposition & Small-f Limit Identity ---
    print("\n[4] Exact analytical decomposition of Tao et al.'s pressure signal & small-f limit:")
    # Verify gauge invariance and small-f theorem
    for R0_t, K3_t in [(0.036, 4.5), (0.10, 4.5), (0.20, 1.5), (0.20, 1.0)]:
        _, X3l, w2, w3l, w3s = dauphas_weights(1e-7, R0_t, 1.0, K3_t)
        X3s = R0_t / (1.0 + R0_t)
        assert abs(w2 - 1.0) < 1e-6 and abs(w3l - X3l) < 1e-6 and abs(w3s + X3s) < 1e-6
    print("    Small-f limit lim_{f->0}(delta_cl-delta0) = Delta_{2l-2s} + X3l*Delta_{3l-2l} - X3s*Delta_{3s-2s}: verified to <1e-6")

    def decomp(label, P1, T1, P2, T2, f, R0, F2l0, F2lp, F3l0, F3lp, F2s0, F2sp, F3s0, F3sp, d0):
        m1 = melting_model(T1, f, R0, F2l0+F2lp*P1, F3l0+F3lp*P1, F2s0+F2sp*P1, F3s0+F3sp*P1, d0)
        m2 = melting_model(T2, f, R0, F2l0+F2lp*P2, F3l0+F3lp*P2, F2s0+F2sp*P2, F3s0+F3sp*P2, d0)
        mT = melting_model(T2, f, R0, F2l0+F2lp*P1, F3l0+F3lp*P1, F2s0+F2sp*P1, F3s0+F3sp*P1, d0)
        assert abs(m1["alpha_2l"] + m1["alpha_3l"] + m1["alpha_2s"] + m1["alpha_3s"]) < 1e-14
        d_tot = m2["d_cl"] - m1["d_cl"]
        d_T = mT["d_cl"] - m1["d_cl"]
        c2 = 4284.0 / (T2**2)
        dP = P2 - P1
        c2l = c2 * m1["alpha_2l"] * F2lp * dP
        c3l = c2 * m1["alpha_3l"] * F3lp * dP
        c2s = c2 * m1["alpha_2s"] * F2sp * dP
        c3s = c2 * m1["alpha_3s"] * F3sp * dP
        assert abs((d_T + c2l + c3l + c2s + c3s) - d_tot) < 1e-13
        print(f"    {label:30s}: drop={d_tot:+.5f} permil | 1/T^2={100*d_T/d_tot:4.1f}% | "
              f"F'2s={100*c2s/d_tot:+5.1f}% | F'2l={100*c2l/d_tot:+5.1f}% | F'3s={100*c3s/d_tot:+4.1f}%")
        return d_tot, d_T, c2s

    gp_pm = decomp("GP PM  (R0=0.036, 3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.036, 193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    gp_ox = decomp("GP Ox  (R0=0.10,  3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.10,  193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    gp_hi = decomp("GP Hi  (R0=0.25,  3.8->21)", 3.8, 1882, 21.0, 2172, 0.10, 0.25,  193, 1.09, 362, 0.0, 149, 4.05, 216, 1.56, 0.05)
    ec_mb = decomp("Ecl MB (R0=0.136, 8.5->22.6)", 8.5, 1943, 22.6, 2187, 0.10, 0.136, 193, 1.09, 362, 0.0, 101, 3.43, 216, 1.56, 0.15)
    ec_ox = decomp("Ecl Ox (R0=0.30,  8.5->22.6)", 8.5, 1943, 22.6, 2187, 0.10, 0.30,  193, 1.09, 362, 0.0, 101, 3.43, 216, 1.56, 0.15)
    P_cross_gp = (193.0 - 149.0) / (4.05 - 1.09)
    print(f"    Artificial sign inversion Delta_2l-2s < 0 in Tao GP above P_cross = {P_cross_gp:.2f} GPa")
    assert abs(P_cross_gp - 14.8649) < 0.01

    # --- CHECK 5: Quasiharmonic MGD V(P,T) Thermal Softening & Recalibration ---
    print("\n[5] Quasiharmonic MGD V(P,T) thermal softening & physical recalibrations:")
    F0_alm_qh, sF0_alm_qh, gFe_alm, sgFe_alm = fit_gamma_fe(ALM_P, ALM_F, ALM_SF, SLB_MINERALS["Almandine"])
    F0_and_qh, sF0_and_qh, gFe_and, sgFe_and = fit_gamma_fe(AND3_P, AND3_F, AND3_SF, SLB_MINERALS["Andradite_MGD"])
    print(f"    Almandine QHA: F0={F0_alm_qh:.2f}+/-{sF0_alm_qh:.2f} N/m, gamma_Fe={gFe_alm:.2f}+/-{sgFe_alm:.2f}")
    print(f"    Andradite QHA: F0={F0_and_qh:.2f}+/-{sF0_and_qh:.2f} N/m, gamma_Fe={gFe_and:.2f}+/-{sgFe_and:.2f}")

    V0_al = SLB_MINERALS["Almandine"]["V0"]
    V0_an = SLB_MINERALS["Andradite_MGD"]["V0"]
    dF_alm_85 = F0_alm_qh * ((slb_volume(8.5, 1943.0, SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm) -
                             (slb_volume(8.5, 300.0,  SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm))
    dF_alm_226 = F0_alm_qh * ((slb_volume(22.6, 2187.0, SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm) -
                              (slb_volume(22.6, 300.0,  SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm))
    dF_alm_bulk_85 = F0_alm_qh * (slb_volume(8.5, 300.0, SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm) * (
        (slb_volume(8.5, 1943.0, SLB_MINERALS["Almandine"]) / slb_volume(8.5, 300.0, SLB_MINERALS["Almandine"]))**(-2*SLB_MINERALS["Almandine"]["gamma0"]) - 1.0
    )
    print(f"    Almandine thermal softening (300 K -> adiabat): site gamma_Fe: {dF_alm_85:+.1f} (8.5 GPa) to {dF_alm_226:+.1f} N/m (22.6 GPa); bulk gamma0 at 8.5 GPa: {dF_alm_bulk_85:+.1f} N/m")

    # Eclogite QHA softening vs baseline at R0=0.20, f=0.10
    F_al_85_T = F0_alm_qh * (slb_volume(8.5, 1943.0, SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm)
    F_an_85_T = F0_and_qh * (slb_volume(8.5, 1943.0, SLB_MINERALS["Andradite_MGD"]) / V0_an)**(-2*gFe_and)
    F_al_226_T = F0_alm_qh * (slb_volume(22.6, 2187.0, SLB_MINERALS["Almandine"]) / V0_al)**(-2*gFe_alm)
    F_an_226_T = F0_and_qh * (slb_volume(22.6, 2187.0, SLB_MINERALS["Andradite_MGD"]) / V0_an)**(-2*gFe_and)
    ec_base_1 = melting_model(1943.0, 0.10, 0.20, 193+1.09*8.5,  362, 101+3.43*8.5,  216+1.56*8.5,  0.15)
    ec_base_2 = melting_model(2187.0, 0.10, 0.20, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15)
    ec_qha_1  = melting_model(1943.0, 0.10, 0.20, 193+1.29*8.5,  362, F_al_85_T,     F_an_85_T,     0.15)
    ec_qha_2  = melting_model(2187.0, 0.10, 0.20, 193+1.29*22.6, 362, F_al_226_T,    F_an_226_T,    0.15)
    print(f"    Eclogite (R0=0.20, f=0.10): Tao baseline {ec_base_1['d_cl']:.4f}->{ec_base_2['d_cl']:.4f} (Delta={ec_base_2['d_cl']-ec_base_1['d_cl']:+.4f}); "
          f"QHA solids {ec_qha_1['d_cl']:.4f}->{ec_qha_2['d_cl']:.4f} (shift {ec_qha_1['d_cl']-ec_base_1['d_cl']:+.4f} permil)")

    # Deng et al. (2020) silicate melt compression check
    V2_0 = deng_melt_V(0.0, 1882.0, DENG_FE2)
    V3_0 = deng_melt_V(0.0, 1882.0, DENG_FE3)
    V2_21 = deng_melt_V(21.0, 2172.0, DENG_FE2)
    V3_21 = deng_melt_V(21.0, 2172.0, DENG_FE3)
    print(f"    Deng (2020) melt V(21 GPa, 2172 K)/V(0, 1882 K): Fe2+={V2_21/V2_0:.4f}, Fe3+={V3_21/V3_0:.4f} (Fe3+ more compressible)")
    assert V3_21 / V3_0 < V2_21 / V2_0

    # Garnet peridotite: Tao Fa100 vs Multi-phase Fo90 (0.65*202.1 + 0.18*177 + 0.07*185 + 0.10*110 = 187.2 -> 186.1 N/m for 60/20/10/10)
    F2s_mp_0 = 0.60 * 202.1 + 0.20 * 177.0 + 0.10 * 185.0 + 0.10 * 110.0  # 186.16 N/m (60% Ol Fo90, 20% Opx, 10% Cpx, 10% Grt)
    assert abs(F2s_mp_0 - 186.16) < 0.05
    gp_tao_1 = melting_model(1882.0, 0.10, 0.10, 193+1.09*3.8,  362, 149+4.05*3.8,    216+1.56*3.8,  0.05)
    gp_tao_2 = melting_model(2172.0, 0.10, 0.10, 193+1.09*21.0, 362, 149+4.05*21.0,   216+1.56*21.0, 0.05)
    gp_mp_1  = melting_model(1882.0, 0.10, 0.10, 193+1.29*3.8,  362, 186.1+2.80*3.8,  216+1.56*3.8,  0.05)
    gp_mp_2  = melting_model(2172.0, 0.10, 0.10, 193+1.29*21.0, 362, 186.1+2.80*21.0, 216+1.56*21.0, 0.05)
    drop_gp_tao = gp_tao_2["d_cl"] - gp_tao_1["d_cl"]
    drop_gp_mp  = gp_mp_2["d_cl"] - gp_mp_1["d_cl"]
    red_pct = 100.0 * (1.0 - abs(drop_gp_mp) / abs(drop_gp_tao))
    print(f"    GP (R0=0.10, f=0.10): Tao Fa100 {gp_tao_1['d_cl']:.4f}->{gp_tao_2['d_cl']:.4f} ({drop_gp_tao:+.4f}); "
          f"Multi-phase Fo90 {gp_mp_1['d_cl']:.4f}->{gp_mp_2['d_cl']:.4f} ({drop_gp_mp:+.4f}, -{red_pct:.1f}% amplitude)")

    # Variable K3(P) check: fixed R0 AND fixed observed melt X3l
    ec_k15_fixR0 = melting_model(1943.0, 0.10, 0.20, 193+1.09*8.5, 362, 101+3.43*8.5, 216+1.56*8.5, 0.15, 1.0, 1.5)
    # Fixed observed melt X3l = 0.3393 (R_cl = 0.5135) at 14.9 GPa (2071 K), f=0.10
    X3l_ec = melting_model(2071.0, 0.10, 0.136, 193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15)["fe3_cl"]
    R_cl_ec = X3l_ec / (1.0 - X3l_ec)
    R0_k10 = R_cl_ec * (1.0 - 0.9**1.0) / (1.0 - 0.9**1.0)
    ec_149_k45 = melting_model(2071.0, 0.10, 0.136,  193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15, 1.0, 4.5)
    ec_149_k10 = melting_model(2071.0, 0.10, R0_k10, 193+1.09*14.9, 362, 101+3.43*14.9, 216+1.56*14.9, 0.15, 1.0, 1.0)
    print(f"    K3=4.5->1.5 at fixed R0=0.20 (8.5 GPa eclogite): d57 shift = {ec_k15_fixR0['d_cl']-ec_base_1['d_cl']:+.4f} permil, Fe3+/SFe: {ec_base_1['fe3_cl']:.3f}->{ec_k15_fixR0['fe3_cl']:.3f}")
    print(f"    K3=4.5->1.0 at fixed melt Fe3+/SFe={X3l_ec:.4f} (14.9 GPa eclogite): d57 shift = {ec_149_k10['d_cl']-ec_149_k45['d_cl']:+.4f} permil, R0: 0.136->{R0_k10:.3f} ({R0_k10/0.136:.2f}x)")

    # --- CHECK 6: Analytical Error Budget, Required Calibration Precision & MC Bounds ---
    print("\n[6] Barometric identifiability bounds & required experimental precision (sigma_P <= 3.0 GPa):")
    cov_alm  = np.array([[yk_alm["sa"]**2,  yk_alm["cov_ab"]],  [yk_alm["cov_ab"],  yk_alm["sb"]**2]])
    cov_and3 = np.array([[yk_and3["sa"]**2, yk_and3["cov_ab"]], [yk_and3["cov_ab"], yk_and3["sb"]**2]])
    cov_bas3 = np.array([[yk_bas3["sa"]**2, yk_bas3["cov_ab"]], [yk_bas3["cov_ab"], yk_bas3["sb"]**2]])
    cov_ol_opt = np.array([[10.0**2, 0.0], [0.0, yk_alm["sb"]**2]])

    def barometric_budget(name, P1, T1, P2, T2, Pm, Tm, f, R0,
                          F2l0, F2lp, F2s0, F2sp, d0, cov_2s, sig_src):
        m1 = melting_model(T1, f, R0, F2l0+F2lp*P1, 362, F2s0+F2sp*P1, 216+1.56*P1, d0)
        m2 = melting_model(T2, f, R0, F2l0+F2lp*P2, 362, F2s0+F2sp*P2, 216+1.56*P2, d0)
        mm = melting_model(Tm, f, R0, F2l0+F2lp*Pm, 362, F2s0+F2sp*Pm, 216+1.56*Pm, d0)
        sens = abs(m2["d_cl"] - m1["d_cl"]) / (P2 - P1)
        cTm = 4284.0 / (Tm**2)
        v = np.array([1.0, Pm])
        sig_nrixs = cTm * math.sqrt(
            (mm["alpha_2l"]**2) * float(v @ cov_bas3 @ v) +
            (mm["alpha_2s"]**2) * float(v @ cov_2s @ v) +
            (mm["alpha_3s"]**2) * float(v @ cov_and3 @ v)
        )
        sig_anal = 0.015
        sig_mg = cTm * abs(mm["w2"]) * 25.0
        sig_f3lp = cTm * abs(mm["alpha_3l"]) * (1.5 * Pm)
        sig_P_nrixs = sig_nrixs / sens
        sig_P_anal = sig_anal / sens
        sig_P_analsrc = math.hypot(sig_anal, sig_src) / sens
        sig_P_cal = math.sqrt(sig_nrixs**2 + sig_anal**2 + sig_mg**2 + sig_f3lp**2) / sens
        sig_P_tot = math.sqrt(sig_nrixs**2 + sig_anal**2 + sig_src**2 + sig_mg**2 + sig_f3lp**2) / sens
        # Precision thresholds for sigma_P <= 3.0 GPa
        d57_req = 3.0 * sens
        dF_mg_req = d57_req / (cTm * abs(mm["w2"]))
        dF3lp_req = d57_req / (cTm * abs(mm["alpha_3l"]) * Pm)
        print(f"    {name:34s} | sens={sens*1e3:.2f}e-3/GPa | "
              f"sigP(NRIXS)={sig_P_nrixs:4.1f}, (Anal+Src)={sig_P_analsrc:4.1f}, (Cal+Anal)={sig_P_cal:4.1f}, (Total)={sig_P_tot:4.1f} GPa | "
              f"Req(3 GPa): dF<={dF_mg_req:4.1f} N/m, F'3l<={dF3lp_req:4.2f}, sig_d57<={d57_req:.4f}")
        return dict(sens=sens, sig_P_cal=sig_P_cal, sig_P_tot=sig_P_tot, dF_mg_req=dF_mg_req, dF3lp_req=dF3lp_req, d57_req=d57_req)

    b_gp_pm = barometric_budget("GP Tao Fa100 (R0=0.036)", 3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.036, 193, 1.09, 149.0, 4.05, 0.05, cov_ol_opt, 0.020)
    b_gp_ox = barometric_budget("GP Tao Fa100 (R0=0.10)",  3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10,  193, 1.09, 149.0, 4.05, 0.05, cov_ol_opt, 0.020)
    b_gp_mp = barometric_budget("GP Multi-phase Fo90 (R0=0.10)", 3.8, 1882, 21.0, 2172, 12.6, 1988, 0.10, 0.10, 193, 1.29, 186.1, 2.80, 0.05, cov_ol_opt, 0.020)
    b_ec_mb = barometric_budget("Eclogite Tao (R0=0.136)", 8.5, 1943, 22.6, 2187, 14.9, 2071, 0.10, 0.136, 193, 1.09, 101.0, 3.43, 0.15, cov_alm,    0.050)
    b_ec_ox = barometric_budget("Eclogite Tao (R0=0.30)",  8.5, 1943, 22.6, 2187, 14.9, 2071, 0.10, 0.30,  193, 1.09, 101.0, 3.43, 0.15, cov_alm,    0.050)

    # Assert key identifiability bounds
    assert b_gp_ox["sig_P_tot"] > 10.0
    assert b_gp_mp["sig_P_tot"] > 17.2   # exceeds full 3.8-21.0 GPa span!
    assert b_ec_mb["sig_P_tot"] > 14.1   # exceeds full 8.5-22.6 GPa span!

    # Monte Carlo cross-check (fixed seed, N=50,000)
    print("\n[7] Monte Carlo validation (N=50,000, seed=20260227):")
    rng = np.random.default_rng(20260227)
    N = 50000
    s_alm = rng.multivariate_normal([yk_alm["a"], yk_alm["b"]], cov_alm, size=N)
    s_and = rng.multivariate_normal([yk_and3["a"], yk_and3["b"]], cov_and3, size=N)
    s_bas = rng.multivariate_normal([193.0, yk_bas3["b"]], cov_bas3, size=N)

    # Eclogite R0=0.136, 8.5 vs 22.6 GPa
    _, _, w2, w3l, w3s = dauphas_weights(0.10, 0.136, 1.0, 4.5)
    a2l, a3l, a2s, a3s = w2 - w3l, w3l, -w2 - w3s, w3s
    c1, c2 = 4284.0 / 1943.0**2, 4284.0 / 2187.0**2
    dF_mg = rng.normal(0.0, 25.0, size=N)
    b3l = rng.normal(0.0, 1.5, size=N)
    d1 = 0.15 + c1 * (a2l*(s_bas[:,0]+s_bas[:,1]*8.5) + a3l*(362+b3l*8.5) + a2s*(s_alm[:,0]+s_alm[:,1]*8.5) + a3s*(s_and[:,0]+s_and[:,1]*8.5) + w2*dF_mg)
    d2 = 0.15 + c2 * (a2l*(s_bas[:,0]+s_bas[:,1]*22.6) + a3l*(362+b3l*22.6) + a2s*(s_alm[:,0]+s_alm[:,1]*22.6) + a3s*(s_and[:,0]+s_and[:,1]*22.6) + w2*dF_mg)
    n1 = rng.normal(0.0, math.hypot(0.015, 0.050), size=N)
    n2 = rng.normal(0.0, math.hypot(0.015, 0.050), size=N)
    p_mis_ec = float(np.mean((d2 + n2) >= (d1 + n1)))
    sigP_ec_mc = float(np.std(d1 + n1) / (abs(np.mean(d2 - d1)) / 14.1))
    print(f"    Eclogite (R0=0.136, 8.5 vs 22.6 GPa): MC sigma_P={sigP_ec_mc:.1f} GPa, P(deep>=shallow, indep. MORB sources)={p_mis_ec:.3f}")
    assert 14.0 < sigP_ec_mc < 16.5 and 0.20 < p_mis_ec < 0.26

    # Multi-phase Fo90 Garnet Peridotite R0=0.10, 3.8 vs 21.0 GPa
    _, _, w2g, w3lg, w3sg = dauphas_weights(0.10, 0.10, 1.0, 4.5)
    a2lg, a3lg, a2sg, a3sg = w2g - w3lg, w3lg, -w2g - w3sg, w3sg
    cg1, cg2 = 4284.0 / 1882.0**2, 4284.0 / 2172.0**2
    s_bas_mp = rng.multivariate_normal([193.0, 1.29], cov_bas3, size=N)
    f2s_a = rng.normal(186.1, 10.0, size=N)
    f2s_b = rng.normal(2.80, yk_alm["sb"], size=N)
    dF_mg2 = rng.normal(0.0, 25.0, size=N)
    b3l2 = rng.normal(0.0, 1.5, size=N)
    dg1 = 0.05 + cg1 * (a2lg*(s_bas_mp[:,0]+s_bas_mp[:,1]*3.8) + a3lg*(362+b3l2*3.8) + a2sg*(f2s_a+f2s_b*3.8) + a3sg*(s_and[:,0]+s_and[:,1]*3.8) + w2g*dF_mg2)
    dg2 = 0.05 + cg2 * (a2lg*(s_bas_mp[:,0]+s_bas_mp[:,1]*21.0) + a3lg*(362+b3l2*21.0) + a2sg*(f2s_a+f2s_b*21.0) + a3sg*(s_and[:,0]+s_and[:,1]*21.0) + w2g*dF_mg2)
    ng1 = rng.normal(0.0, math.hypot(0.015, 0.020), size=N)
    ng2 = rng.normal(0.0, math.hypot(0.015, 0.020), size=N)
    p_mis_gp = float(np.mean((dg2 + ng2) >= (dg1 + ng1)))
    sigP_gp_mc = float(np.std(dg1 + ng1) / (abs(np.mean(dg2 - dg1)) / 17.2))
    print(f"    GP Multi-phase Fo90 (R0=0.10, 3.8 vs 21.0 GPa): MC sigma_P={sigP_gp_mc:.1f} GPa, P(deep>=shallow, indep. BSE sources)={p_mis_gp:.3f}")
    assert 16.5 < sigP_gp_mc < 19.5 and 0.14 < p_mis_gp < 0.20

    # Lithology-pressure overlap check
    gp_sh_p25 = melting_model(1882.0, 0.05, 0.25, 193+25+1.09*3.8, 362+25, 149+4.05*3.8, 216+1.56*3.8, 0.05)
    ec_dp_k15 = melting_model(2187.0, 0.15, 0.136, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.15, 1.0, 1.5)
    ec_dp_m1s = melting_model(2187.0, 0.15, 0.136, 193+1.09*22.6, 362, 101+3.43*22.6, 216+1.56*22.6, 0.10, 1.0, 4.5)
    print(f"\n[8] Lithology-pressure degeneracy check:")
    print(f"    Shallow GP (3.8 GPa, R0=0.25, +25 N/m melt offset): d57={gp_sh_p25['d_cl']:.4f} permil")
    print(f"    Deep Eclogite (22.6 GPa, K3=1.5):                   d57={ec_dp_k15['d_cl']:.4f} permil")
    print(f"    Deep Eclogite (22.6 GPa, MORB-1sigma d0=0.10):      d57={ec_dp_m1s['d_cl']:.4f} permil")
    assert gp_sh_p25["d_cl"] > ec_dp_k15["d_cl"] and gp_sh_p25["d_cl"] > ec_dp_m1s["d_cl"]

    print("\nALL VERIFICATION CHECKS PASSED (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
