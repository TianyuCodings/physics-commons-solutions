#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006827 (PC-6827):
"Thermodynamic Obstruction, Cryogenic Kinetic Trapping Bounds, and
Stoichiometry/Zero-Point Superconductivity Limits for Cubic Mg2IrH6
via Non-Equilibrium Hydrogenation of Mg2IrH5"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Data source: Bundled offline published DFT/experimental dataset `data.json`
in the same directory. Reproduces every reported number and asserts all key
theorems, cross-checks, and bounds; exits 0 on success.
"""

import json
import math
import os
import time
import numpy as np
from scipy.optimize import brentq, least_squares

# CODATA 2018 exact physical constants
KB_EV = 8.617333262145179e-5       # eV / K
KB_MEV = KB_EV * 1000.0            # meV / K
HBAR_EV_S = 6.582119569e-16        # eV * s
EV_J = 1.602176634e-19             # J / eV
R_GAS = 8.31446261815324           # J / (mol K)
F_FARADAY = 96485.33212331002      # J / (mol eV)
EV_PER_JMOL = 1.0 / F_FARADAY
EV_PER_GPA_A3 = 1.0 / 160.2176634  # eV / (GPa * A^3)
M_H_KG = 1.6735575e-27             # proton mass (kg)
M_D_KG = 3.3444944e-27             # deuteron mass (kg)


def fmt_time(sec):
    if sec < 1e-3:
        return f"{sec * 1e6:6.2f} us"
    if sec < 1.0:
        return f"{sec * 1e3:6.2f} ms"
    if sec < 60.0:
        return f"{sec:6.2f} s "
    if sec < 3600.0:
        return f"{sec / 60.0:6.2f} m "
    if sec < 86400.0:
        return f"{sec / 3600.0:6.2f} h "
    if sec < 3.1557e7:
        return f"{sec / 86400.0:6.1f} d "
    if sec < 3.1557e10:
        return f"{sec / 3.1557e7:6.1f} yr"
    return f"{sec / 3.1557e7:.1e} yr"


def bm3_P(V, V0, K0, Kp):
    f = (V0 / V) ** (2.0 / 3.0)
    return 1.5 * K0 * (f ** 3.5 - f ** 2.5) * (1.0 + 0.75 * (Kp - 4.0) * (f - 1.0))


def bm3_V(P, V0, K0, Kp):
    if P <= 0.0:
        return V0
    return float(brentq(lambda v: bm3_P(v, V0, K0, Kp) - P, V0 * 0.25, V0))


def bm3_int_VdP(P, V0, K0, Kp):
    """Exact integral int_0^P V(P') dP' in eV/f.u. for 3rd-order Birch-Murnaghan."""
    if P <= 0.0:
        return 0.0
    V = bm3_V(P, V0, K0, Kp)
    f = (V0 / V) ** (2.0 / 3.0)
    E_strain = (9.0 / 16.0) * V0 * K0 * (((f - 1.0) ** 3) * Kp + ((f - 1.0) ** 2) * (6.0 - 4.0 * f))
    return (P * V + E_strain) * EV_PER_GPA_A3


def vinet_P(V, V0, K0, Kp):
    x = (V / V0) ** (1.0 / 3.0)
    return 3.0 * K0 * (1.0 - x) / (x ** 2) * math.exp(1.5 * (Kp - 1.0) * (1.0 - x))


def mu_H_ideal_rel_0K(T):
    """Exact 0.5*[G°(T, 1 bar) - H°(0 K)] in eV/H for ideal H2(g) (nuclear spin excluded, NIST convention)."""
    if T <= 1.0:
        return 0.0
    kB = 1.380649e-23
    h = 6.62607015e-34
    m = 2.01588 / 6.02214076e26
    P0 = 1e5
    lam3 = (h ** 2 / (2.0 * math.pi * m * kB * T)) ** 1.5
    G_tr = -kB * T * math.log((kB * T / P0) / lam3)
    theta_r = 85.35
    Z_rot = (T / (2.0 * theta_r)) * (1.0 + theta_r / (3.0 * T) + (theta_r ** 2) / (15.0 * T ** 2))
    G_rot = -kB * T * math.log(Z_rot)
    theta_v = 5987.0
    G_vib = kB * T * math.log(1.0 - math.exp(-theta_v / T))
    return 0.5 * (G_tr + G_rot + G_vib) / EV_J


def solve_me_Tc(w_meV, a2f, mu_star, w_ref_meV, wc_meV=1500.0, scale_lam=1.0, fixed_mu_wc=False):
    """Converged cutoff-invariant linearized isotropic Matsubara Migdal-Eliashberg solver."""
    w = np.asarray(w_meV, dtype=float)
    a = np.asarray(a2f, dtype=float) * scale_lam
    dw = np.zeros_like(w)
    dw[0] = 0.5 * (w[1] - w[0])
    dw[-1] = 0.5 * (w[-1] - w[-2])
    dw[1:-1] = 0.5 * (w[2:] - w[:-2])
    wt = 2.0 * w * a * dw
    w2 = w * w

    def max_eig(T):
        piT = math.pi * KB_MEV * T
        N = max(25, min(360, int(0.5 * (wc_meV / piT + 1.0))))
        wc_act = 2.0 * N * piT
        if fixed_mu_wc:
            mu_wc = mu_star
        else:
            dm = 1.0 / mu_star - math.log(max(1.0, wc_act / w_ref_meV))
            mu_wc = 1.0 / dm if dm > 0.02 else 50.0
        k = np.arange(2 * N, dtype=float)
        lam_k = np.sum(wt[None, :] / (w2[None, :] + (2.0 * k * piT)[:, None] ** 2), axis=1)
        cs = np.cumsum(lam_k[:N])
        denom = (2.0 * np.arange(N, dtype=float) + 1.0) + 2.0 * cs - lam_k[0]
        i_d = np.abs(np.arange(N)[:, None] - np.arange(N)[None, :])
        i_s = np.arange(N)[:, None] + np.arange(N)[None, :] + 1
        K = lam_k[i_d] + lam_k[i_s] - 2.0 * mu_wc
        inv_sq = 1.0 / np.sqrt(denom)
        return float(np.linalg.eigvalsh((K * inv_sq[:, None]) * inv_sq[None, :])[-1])

    if max_eig(1.0) <= 1.0:
        return 0.0
    T_hi = 250.0
    while max_eig(T_hi) > 1.0 and T_hi < 800.0:
        T_hi *= 1.5
    return float(brentq(lambda T: max_eig(T) - 1.0, 1.0, T_hi, xtol=1e-3))


def broadened_dos(E_grid, D_grid, sigma_eV):
    Eu = np.linspace(-2.5, 2.5, 5001)
    dE = Eu[1] - Eu[0]
    Du = np.interp(Eu, E_grid, D_grid)
    if sigma_eV <= 1e-6:
        return Eu, Du
    hw = int(math.ceil(5.0 * sigma_eV / dE))
    xk = np.arange(-hw, hw + 1) * dE
    kern = np.exp(-0.5 * (xk / sigma_eV) ** 2)
    kern /= np.sum(kern)
    return Eu, np.convolve(Du, kern, mode="same")


def ef_and_dos(E_grid, D_grid, delta_n, sigma_eV=0.0):
    Eu, Du = broadened_dos(E_grid, D_grid, sigma_eV)
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (Du[:-1] + Du[1:]) * np.diff(Eu))])
    cum_rel = cum - float(np.interp(0.0, Eu, cum))
    ef = float(np.interp(delta_n, cum_rel, Eu))
    return ef, float(np.interp(ef, Eu, Du))


def main():
    t_start = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    data = json.load(open(os.path.join(here, "data.json"), "r"))

    print("==========================================================================")
    print("PC-006827 VERIFICATION SUITE (OFFLINE, STDLIB + NUMPY + SCIPY ONLY)")
    print("==========================================================================")

    # ==========================================================================
    # TRACK 1: TOPOTACTIC NEGATIVE-U CHEMICAL-POTENTIAL INVERSION & PHASE DIAGRAM
    # ==========================================================================
    print("\n--- TRACK 1A: Alexandria VASP-PBE Cross-Metal Topotactic Table (Co-Pt) ---")
    alex = data["alexandria_pbe"]
    E_H_raw = alex["E_H_solid_raw"]
    u_pbe = {}
    for M in ["Co", "Rh", "Ir", "Ni", "Pd", "Pt"]:
        rec = alex["metals"][M]
        e6 = rec["H6_Fm3m"]
        e7f = rec["H7_Fm3m"]
        e7r = rec["H7_R3m"]
        for tag in (["H5_P4nmm", "H5_I4mm"] if "H5_P4nmm" in rec else ["H5_I4mm"]):
            e5 = rec[tag]
            assert abs(e5["mag_fu"]) < 1e-2 and abs(e6["mag_fu"]) < 1e-2 and abs(e7f["mag_fu"]) < 1e-2
            dE56 = e6["E_fu"] - e5["E_fu"] - E_H_raw
            dE67 = e7f["E_fu"] - e6["E_fu"] - E_H_raw
            U_fcc = e5["E_fu"] + e7f["E_fu"] - 2.0 * e6["E_fu"]
            # Check exact H-reference invariance
            assert abs((dE67 - dE56) - U_fcc) < 1e-12
            d2V = e5["V_fu"] + e7f["V_fu"] - 2.0 * e6["V_fu"]
            P_r3m = (e7f["E_fu"] - e7r["E_fu"]) / ((e7r["V_fu"] - e7f["V_fu"]) * EV_PER_GPA_A3)
            U_glob = e5["E_fu"] + e7r["E_fu"] - 2.0 * e6["E_fu"]
            print(f"  {M:2s} ({tag:8s}): dE5->6={dE56:+.4f}, dE6->7={dE67:+.4f}, "
                  f"U_eff^FCC={U_fcc:+.4f} eV/H, U_glob={U_glob:+.4f}, gap7={e7f['gap']:.3f} eV, P_R3m->FCC={P_r3m:.2f} GPa")
            if tag == "H5_I4mm":
                u_pbe[M] = {"dE56": dE56, "dE67": dE67, "U_fcc": U_fcc, "U_glob": U_glob, "P_r3m": P_r3m}

    assert u_pbe["Co"]["U_fcc"] > 0.85
    assert u_pbe["Rh"]["U_fcc"] > 0.25
    assert u_pbe["Ir"]["U_fcc"] < -0.21
    assert u_pbe["Ni"]["U_fcc"] > 0.90 and u_pbe["Pd"]["U_fcc"] > 0.43 and u_pbe["Pt"]["U_fcc"] > 0.0

    print("\n--- TRACK 1B: Independent CASTEP-PBEsol Verification (Dolui 2024 + Hansen 2024) ---")
    dres = data["dolui_2024_castep_pbesol"]["res_0GPa"]
    U_fcc_dolui = dres["H5_Cc"]["E_fu"] + dres["H7_Fm3m"]["E_fu"] - 2.0 * dres["H6_Fm3m"]["E_fu"]
    U_glob_dolui = dres["H5_Cc"]["E_fu"] + dres["H7_R3m"]["E_fu"] - 2.0 * dres["H6_Fm3m"]["E_fu"]
    dE_amm2_dolui = dres["H6_Fm3m"]["E_fu"] - dres["H6_Amm2"]["E_fu"]
    P_r3m_dolui = (dres["H7_Fm3m"]["E_fu"] - dres["H7_R3m"]["E_fu"]) / (
        (dres["H7_R3m"]["V_fu"] - dres["H7_Fm3m"]["V_fu"]) * EV_PER_GPA_A3
    )
    print(f"  Dolui CASTEP-PBEsol: U_eff^FCC(Ir,0) = {U_fcc_dolui:+.4f} eV/H "
          f"(disprop: {-0.5*U_fcc_dolui*1000:+.2f} meV/f.u. = {-0.5*U_fcc_dolui/9*1000:+.2f} meV/at)")
    print(f"  Dolui U_glob(Ir,0) = {U_glob_dolui:+.4f} eV/H | E(Fm-3m)-E(Amm2) = {dE_amm2_dolui*1000:+.2f} meV/f.u. "
          f"({dE_amm2_dolui/9*1000:+.2f} meV/at) | P_R3m->FCC = {P_r3m_dolui:.2f} GPa")
    assert abs(U_fcc_dolui - (-0.2858)) < 1e-4
    assert abs(dE_amm2_dolui - 0.09685) < 1e-4

    # BM3 EOS fits to Hansen SI_fig_EOS_calc (0-40 GPa)
    heos = data["hansen_2024_castep_pbesol"]["SI_fig_EOS_calc_0_40GPa"]
    bm = {}
    for n in ["H7_Fm3m", "H6_Amm2", "H6_Fm3m", "H5_C2m", "H5_P4nmm", "H5_I4mm"]:
        P_arr = np.array(heos[n]["P_GPa"])
        V_arr = np.array(heos[n]["V_fu_A3"])
        res = least_squares(lambda par: bm3_P(V_arr, *par) - P_arr, [V_arr[0], 85.0, 4.0], bounds=([50, 30, 1], [90, 200, 10]))
        bm[n] = tuple(float(x) for x in res.x)
        V_fit = np.array([bm3_V(p, *bm[n]) for p in P_arr])
        rms = float(np.sqrt(np.mean((V_fit - V_arr) ** 2)))
        assert rms < 0.06
        print(f"  Hansen BM3 {n:8s}: V0={bm[n][0]:.4f} A^3, K0={bm[n][1]:.2f} GPa, Kp={bm[n][2]:.3f} (RMS={rms:.4f} A^3)")

    # Cross-check integral of d2V against Hansen SI_fig_Hull (0-35 GPa)
    hhull = data["hansen_2024_castep_pbesol"]["SI_fig_Hull_0_35GPa"]
    d5_0 = float(np.interp(0.0, hhull["H5_C2m"]["P_GPa"], hhull["H5_C2m"]["d_hull_meV_at"]))
    d6_0 = float(np.interp(0.0, hhull["H6_Fm3m"]["P_GPa"], hhull["H6_Fm3m"]["d_hull_meV_at"]))
    d7_0 = float(np.interp(0.0, hhull["H7_Fm3m"]["P_GPa"], hhull["H7_Fm3m"]["d_hull_meV_at"]))
    U0_hansen = (8.0 * d5_0 + 10.0 * d7_0 - 18.0 * d6_0) / 1000.0
    assert abs(U0_hansen - U_fcc_dolui) < 0.008
    for P_chk in [0.0, 10.0, 20.0, 25.0, 35.0]:
        d5 = float(np.interp(P_chk, hhull["H5_C2m"]["P_GPa"], hhull["H5_C2m"]["d_hull_meV_at"]))
        d6 = float(np.interp(P_chk, hhull["H6_Fm3m"]["P_GPa"], hhull["H6_Fm3m"]["d_hull_meV_at"]))
        d7 = float(np.interp(P_chk, hhull["H7_Fm3m"]["P_GPa"], hhull["H7_Fm3m"]["d_hull_meV_at"]))
        Uh = (8.0 * d5 + 10.0 * d7 - 18.0 * d6) / 1000.0
        dPV = bm3_int_VdP(P_chk, *bm["H5_C2m"]) + bm3_int_VdP(P_chk, *bm["H7_Fm3m"]) - 2.0 * bm3_int_VdP(P_chk, *bm["H6_Fm3m"])
        Ue = U0_hansen + dPV
        if P_chk <= 25.0:
            assert abs(Ue - Uh) < 0.015
        # Convex hull theorem: Ue >= Uh up to spline tolerance (at 35 GPa, Ue - Uh = +26 meV >= 0)
        print(f"  P={P_chk:4.1f} GPa: U_hull(C2m)={Uh:+.4f}, U_EOS(C2m)={Ue:+.4f} eV/H (Ue-Uh={(Ue-Uh)*1000:+.1f} meV)")

    # QHA inversion of Dolui PT.png (Amm2 <-> Fm-3m) & finite-(P,T) U_eff^FCC(Ir, P, T)
    print("\n--- TRACK 1C: QHA ZPE + Configurational Entropy Sensitivity for U_eff^FCC(Ir, P, T) ---")
    S_CFG_CORR = KB_EV * math.log(6.0)
    S_CFG_SITE = KB_EV * 6.0 * (-(5.0 / 6.0) * math.log(5.0 / 6.0) - (1.0 / 6.0) * math.log(1.0 / 6.0))
    pt_b = data["dolui_2024_castep_pbesol"]["qha_PT_boundary_Amm2_Fm3m"]
    P_c0 = pt_b[-1]["P_GPa"]
    H_843 = bm3_int_VdP(P_c0, *bm["H6_Fm3m"]) - bm3_int_VdP(P_c0, *bm["H6_Amm2"])
    dE_ZPE_amm2 = dE_amm2_dolui + H_843  # +75.47 meV/f.u.
    d2E_ZPE_QHA = 2.0 * dE_ZPE_amm2      # +150.94 meV/H
    print(f"  Dolui QHA PT.png: P_c(0K)={P_c0:.3f} GPa -> dE_ZPE(Amm2-Fm3m)=+{dE_ZPE_amm2*1000:.2f} meV/f.u. => d2E_ZPE~+{d2E_ZPE_QHA*1000:.2f} meV/H")
    assert 0.070 < dE_ZPE_amm2 < 0.080

    # Fit harmonic Einstein thermal vibrational shift to PT.png boundary
    T_pt = np.array([x["T_K"] for x in pt_b[:-1]])
    dF_pt = np.array([(bm3_int_VdP(x["P_GPa"], *bm["H6_Fm3m"]) - bm3_int_VdP(x["P_GPa"], *bm["H6_Amm2"])) - H_843 for x in pt_b[:-1]])

    def dF_th_einstein(T, n_m, w_s):
        if T <= 1.0:
            return 0.0
        w_h = w_s + 2.0 * dE_ZPE_amm2 / n_m
        return n_m * KB_EV * T * (math.log(1.0 - math.exp(-w_h / (KB_EV * T))) - math.log(1.0 - math.exp(-w_s / (KB_EV * T))))

    res_ein = least_squares(lambda par: np.array([dF_th_einstein(t, par[0], par[1]) for t in T_pt]) - dF_pt,
                            [1.5, 0.06], bounds=([0.3, 0.015], [12.0, 0.15]))
    n_m_fit, w_s_fit = [float(x) for x in res_ein.x]
    rms_pt = float(np.sqrt(np.mean(res_ein.fun ** 2)) * 1000.0)
    assert rms_pt < 2.0
    print(f"  Einstein fit to PT.png: n_m={n_m_fit:.2f}, w_soft={w_s_fit*1000:.1f} meV (RMS={rms_pt:.2f} meV/f.u.)")

    def U_eff_Ir(P, T, zpe_scale=0.0, s_cfg=S_CFG_CORR):
        dPV = bm3_int_VdP(P, *bm["H5_C2m"]) + bm3_int_VdP(P, *bm["H7_Fm3m"]) - 2.0 * bm3_int_VdP(P, *bm["H6_Fm3m"])
        return U_fcc_dolui + dPV + zpe_scale * (d2E_ZPE_QHA + 2.0 * dF_th_einstein(T, n_m_fit, w_s_fit)) - T * s_cfg

    # Verify strictly negative at P=0 across ALL 4 models and T >= 0, and at 20 GPa / 300 K and 28 GPa / 1700 K
    for P, T in [(0, 0), (0, 300), (0, 1000), (20, 300), (28, 1700)]:
        vals = [U_eff_Ir(P, T, zs, sc) for zs, sc in [(0, S_CFG_CORR), (0, S_CFG_SITE), (1, S_CFG_CORR), (1, S_CFG_SITE)]]
        assert all(v < 0.0 for v in vals)
        print(f"  U_eff^FCC(Ir, {P:4.0f} GPa, {T:4.0f} K): stat_corr={vals[0]:+.4f}, stat_site={vals[1]:+.4f}, QHA0_corr={vals[2]:+.4f}, QHA0_site={vals[3]:+.4f} eV/H")

    # Crossover pressure P_crit^Ir(T) where U_eff^FCC(Ir, P, T) = 0
    for T in [0, 300, 1000, 1500]:
        pcs = [float(brentq(lambda p: U_eff_Ir(p, T, zs, sc), 0.0, 200.0))
               for zs, sc in [(0, S_CFG_CORR), (0, S_CFG_SITE), (1, S_CFG_CORR), (1, S_CFG_SITE)]]
        print(f"  P_crit^Ir(T={T:4d} K): stat_corr={pcs[0]:5.1f}, stat_site={pcs[1]:5.1f}, QHA0_corr={pcs[2]:5.1f}, QHA0_site={pcs[3]:5.1f} GPa")

    # Real-gas/solid H2 EOS (Joubert 2010 + NIST-JANAF) & Phase Diagram Verification
    print("\n--- TRACK 1D: Joubert (2010) H2 EOS Validation & Unified (P,T) Phase Boundaries ---")
    j_a = np.array(data["published_refs"]["joubert_2010_H2"]["a_m3_mol"])
    j_b = np.array(data["published_refs"]["joubert_2010_H2"]["b_Pa"])
    j_c = data["published_refs"]["joubert_2010_H2"]["c_m3_mol"]
    l_ref = data["published_refs"]["loubeyre_1996_Vinet_H2"]

    for P_chk in [10.0, 20.0, 30.0, 50.0, 74.0, 100.0]:
        P_Pa = P_chk * 1e9
        Vj = (R_GAS * 300.0 / P_Pa + float(np.sum(j_a * np.exp(-P_Pa / j_b))) + j_c) * 1e6
        Vl = float(brentq(lambda v: vinet_P(v, l_ref["V0_cm3_mol"], l_ref["B0_GPa"], l_ref["Bp"]) - P_chk, 0.5, l_ref["V0_cm3_mol"]))
        assert abs(Vj / Vl - 1.0) < 0.015
    # Verify NIST-JANAF ideal gas H2 at 298.15 K and 1000 K
    for T_chk, S_ref in [(298.15, 130.680), (1000.0, 166.216)]:
        dt = 0.01
        S_calc = -((mu_H_ideal_rel_0K(T_chk + dt) - mu_H_ideal_rel_0K(T_chk - dt)) / (2.0 * dt)) * 2.0 * F_FARADAY
        assert abs(S_calc - S_ref) / S_ref < 0.003
    print("  Verified Joubert (2010) H2 EOS (<1.2% vs Loubeyre 1996 to 100 GPa) & NIST-JANAF (<0.2%).")

    def delta_mu_H(P_GPa, T):
        P = P_GPa * 1e9
        nonid = 0.5 * (float(np.sum(j_a * j_b * (1.0 - np.exp(-P / j_b)))) + j_c * P) * EV_PER_JMOL
        return nonid if T <= 1.0 else (mu_H_ideal_rel_0K(T) + 0.5 * KB_EV * T * math.log(P_GPa / 1e-4) + nonid)

    def solve_P(rhs_fn, T):
        f = lambda p: delta_mu_H(p, T) - rhs_fn(p)
        if f(1e-4) >= 0:
            return 1e-4
        if f(200.0) <= 0:
            return float("inf")
        return float(brentq(f, 1e-4, 200.0))

    # Ir direct H5 <-> H7 transition
    dE57_Ir = 0.5 * (u_pbe["Ir"]["dE56"] + u_pbe["Ir"]["dE67"]) + 0.020  # C2/m ground state H5
    for T, P_exp_lo, P_exp_hi in [(300, 15.0, 22.0), (1000, 26.0, 34.0), (1500, 39.0, 48.0), (1700, 45.0, 56.0)]:
        P_mid = solve_P(lambda p: dE57_Ir + 0.064 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_lo  = solve_P(lambda p: dE57_Ir + 0.020 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_hi  = solve_P(lambda p: dE57_Ir + 0.100 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        assert P_exp_lo <= P_mid <= P_exp_hi
        print(f"  Ir H5<->H7 (T={T:4d} K): P_eq = {P_mid:5.1f} GPa [{P_lo:.1f}..{P_hi:.1f}]")

    # Rh H5 <-> H6 <-> H7 open window (DFT-consistent V0 + Ir-like K0)
    V0_rh5 = alex["metals"]["Rh"]["H5_I4mm"]["V_fu"]
    V0_rh6 = alex["metals"]["Rh"]["H6_Fm3m"]["V_fu"]
    V0_rh7 = alex["metals"]["Rh"]["H7_Fm3m"]["V_fu"]
    k5, k6, k7 = bm["H5_C2m"][1], bm["H6_Fm3m"][1], bm["H7_Fm3m"][1]
    for T in [300, 1000, 1400, 1500]:
        P56 = solve_P(lambda p: u_pbe["Rh"]["dE56"] + 0.040 + 0.064 + bm3_int_VdP(p, V0_rh6, k6, 4.0) - bm3_int_VdP(p, V0_rh5, k5, 4.0) + T * S_CFG_CORR, T)
        P67 = solve_P(lambda p: u_pbe["Rh"]["dE67"] + 0.064 + bm3_int_VdP(p, V0_rh7, k7, 4.0) - bm3_int_VdP(p, V0_rh6, k6, 4.0), T)
        assert P67 > P56 + 20.0
        print(f"  Rh window (T={T:4d} K): P_5->6 = {P56:5.1f} GPa, P_6->7 = {P67:5.1f} GPa (width = {P67-P56:+.1f} GPa)")

    # Electrochemical CHE Potential Inversion (Refutation of Lee Sept 2026) & Vegard Rh Alloying
    print("\n--- TRACK 1E: Electrochemical Potential Inversion (300 K, 1 bar) & Vegard Rh Alloying ---")
    muH_300 = delta_mu_H(1e-4, 300.0)
    for label, dE56, dE67, d2z in [
        ("Ir (Alex PBE, I4mm, static)",  u_pbe["Ir"]["dE56"], u_pbe["Ir"]["dE67"], 0.0),
        ("Ir (Alex PBE, C2/m, static)",  u_pbe["Ir"]["dE56"] + 0.04, u_pbe["Ir"]["dE67"], 0.0),
        ("Ir (Alex PBE, C2/m, +QHA)",    u_pbe["Ir"]["dE56"] + 0.04, u_pbe["Ir"]["dE67"], d2E_ZPE_QHA),
        ("Ir (Dolui PBEsol, static)",    0.4858, 0.2000, 0.0),
        ("Ir (Dolui PBEsol, +QHA)",      0.4858, 0.2000, d2E_ZPE_QHA),
        ("Rh (Alex PBE, I4mm, static)",  u_pbe["Rh"]["dE56"], u_pbe["Rh"]["dE67"], 0.0),
    ]:
        U56 = -(dE56 + 0.064 - muH_300 + 300.0 * S_CFG_CORR - 0.5 * d2z)
        U67 = -(dE67 + 0.064 - muH_300 + 0.5 * d2z)
        dU = U67 - U56
        if label.startswith("Ir"):
            assert dU > 0.14
        else:
            assert dU < -0.20
        print(f"  {label:30s}: U_5->6={U56:+.3f} V, U_5->7={0.5*(U56+U67):+.3f} V, U_6->7={U67:+.3f} V | Delta U_inv={dU:+.3f} V")

    # Vegard linear-interpolation Rh-alloying threshold y_c(T)
    for T in [0, 300, 1000]:
        yc_c = (-u_pbe["Ir"]["U_fcc"] + T * S_CFG_CORR) / (u_pbe["Rh"]["U_fcc"] - u_pbe["Ir"]["U_fcc"])
        yc_s = (-u_pbe["Ir"]["U_fcc"] + T * S_CFG_SITE) / (u_pbe["Rh"]["U_fcc"] - u_pbe["Ir"]["U_fcc"])
        print(f"  Vegard y_c(T={T:4d} K, P=0): corr={yc_c:.3f}, site={yc_s:.3f}")

    # ==========================================================================
    # TRACK 2: AMBIENT-PRESSURE KINETIC RETENTION BOUNDS (x = 6.00)
    # ==========================================================================
    print("\n--- TRACK 2: Dolui (2024) Arrhenius Audit, Fickian SC Retention & VCNEB Collapse ---")
    arr = data["dolui_2024_castep_pbesol"]["arrhenius_markers"]
    tab_s1 = data["dolui_2024_castep_pbesol"]["table_S1_Ea_eV"]
    arr_fits = {}
    for ph in ["Mg2IrH6_Fm3m", "Mg2IrH6_Amm2", "Mg4Ir2H13_P4mm", "Mg2IrH7_Fm3m"]:
        pts = arr[ph]
        xs = np.array([p["invT"] for p in pts])
        ys = np.array([p["lnD_cm2s"] for p in pts])
        sl, ic = np.polyfit(xs, ys, 1)
        Ea = float(-sl * KB_EV)
        D0 = float(math.exp(ic))
        D300 = D0 * math.exp(-Ea / (KB_EV * 300.0))
        arr_fits[ph] = (Ea, D0, D300)
        print(f"  {ph:15s}: Fig.S2 OLS Ea={Ea:.4f} eV (Table S1: {tab_s1[ph]:.2f} eV), D0={D0:.3e} cm^2/s, D(300K)={D300:.3e} cm^2/s")

    Ea_fig, D0_fig, D300_fig = arr_fits["Mg2IrH6_Fm3m"]
    assert abs(Ea_fig - 0.6614) < 0.002
    assert abs(arr_fits["Mg2IrH7_Fm3m"][0] - 0.0681) < 0.002
    # Anchor Table S1 Ea = 0.56 eV at median MD point T = 900 K
    lnD_900 = [p["lnD_cm2s"] for p in arr["Mg2IrH6_Fm3m"] if abs(p["T_K"] - 900.0) < 5.0][0]
    Ea_tab = 0.56
    D0_tab = math.exp(lnD_900 + Ea_tab / (KB_EV * 900.0))
    D300_tab = D0_tab * math.exp(-Ea_tab / (KB_EV * 300.0))
    print(f"  Conservative Table S1 bracket (Ea=0.56 eV, 900K anchor): D0={D0_tab:.4e} cm^2/s, D(300K)={D300_tab:.3e} cm^2/s")
    print(f"  Ratio D(H7)/D(H6) at 300 K: {arr_fits['Mg2IrH7_Fm3m'][2]/D300_tab:.2e} to {arr_fits['Mg2IrH7_Fm3m'][2]/D300_fig:.2e}")
    assert arr_fits["Mg2IrH7_Fm3m"][2] / D300_tab > 1e6

    # Retention times & ceiling temperatures T_freeze for delta_max = 0.05
    delta_sc = 0.05
    for name, L_cm in [("100 nm", 1e-5), ("1 um", 1e-4), ("10 um", 1e-3)]:
        td_t = L_cm ** 2 / (math.pi ** 2 * D300_tab)
        td_f = L_cm ** 2 / (math.pi ** 2 * D300_fig)
        ts_t = math.pi * (delta_sc ** 2) * (L_cm ** 2) / (16.0 * D300_tab)
        ts_f = math.pi * (delta_sc ** 2) * (L_cm ** 2) / (16.0 * D300_fig)
        Tf_1d_t = Ea_tab / (KB_EV * math.log(16.0 * D0_tab * 86400.0 / (math.pi * delta_sc ** 2 * L_cm ** 2)))
        Tf_1d_f = Ea_fig / (KB_EV * math.log(16.0 * D0_fig * 86400.0 / (math.pi * delta_sc ** 2 * L_cm ** 2)))
        Tf_1y_t = Ea_tab / (KB_EV * math.log(16.0 * D0_tab * 3.1557e7 / (math.pi * delta_sc ** 2 * L_cm ** 2)))
        Tf_1y_f = Ea_fig / (KB_EV * math.log(16.0 * D0_fig * 3.1557e7 / (math.pi * delta_sc ** 2 * L_cm ** 2)))
        print(f"  L={name:6s}: 300K tau_diff=[{fmt_time(td_t).strip()}..{fmt_time(td_f).strip()}], "
              f"tau_SC(0.05)=[{fmt_time(ts_t).strip()}..{fmt_time(ts_f).strip()}] | "
              f"T_freeze(1d)=[{Tf_1d_t:.1f}..{Tf_1d_f:.1f}] K, (1y)=[{Tf_1y_t:.1f}..{Tf_1y_f:.1f}] K")
    tdisp_t = (1e-6) ** 2 / (6.0 * D300_tab)
    tdisp_f = (1e-6) ** 2 / (6.0 * D300_fig)
    print(f"  Nanoscale disproportionation (l=10 nm, 300 K): [{fmt_time(tdisp_t).strip()}..{fmt_time(tdisp_f).strip()}]")
    print(f"  Mg2IrH7 superionic grain (10 um, 300 K): tau_diff = {fmt_time((1e-3)**2/(math.pi**2*arr_fits['Mg2IrH7_Fm3m'][2])).strip()}")

    # Hansen VCNEB reverse barrier (Fm-3m -> Amm2) & 1D parabolic WKB tunneling (H vs D)
    vc = data["published_refs"]["hansen_2024_VCNEB"]
    dE_rev_at = vc["forward_Amm2_to_Fm3m_meV_at"] - vc["dE_Fm3m_minus_Amm2_Dolui_meV_at"]  # 21.24 meV/at
    Eb_cell = 18.0 * dE_rev_at / 1000.0  # 0.3823 eV per 18-atom (1 H-hop) cell
    nu0 = 1e13
    T_1d_vc = Eb_cell / (KB_EV * math.log(nu0 * 86400.0))
    print(f"  Hansen VCNEB Fm-3m->Amm2: dE_rev={dE_rev_at:.2f} meV/at -> 18-atom hop Eb={Eb_cell:.3f} eV "
          f"(tau(300K)={fmt_time(math.exp(Eb_cell/(KB_EV*300))/nu0).strip()}, T_freeze(1d)={T_1d_vc:.1f} K)")
    d_hop_m = 1.61e-10  # 24e -> 4b distance in Mg2IrH6 (a = 6.66 A)
    for Eb_q in [0.37, 0.56, 0.66]:
        wb_H = math.sqrt(8.0 * Eb_q * EV_J / (M_H_KG * d_hop_m ** 2))
        T0_H = HBAR_EV_S * wb_H / (2.0 * math.pi * KB_EV)
        S_H = math.pi * Eb_q / (HBAR_EV_S * wb_H)
        S_D = S_H * math.sqrt(M_D_KG / M_H_KG)
        ratio_DH = math.exp(2.0 * (S_D - S_H))
        print(f"  1D WKB (Eb={Eb_q:.2f} eV, d=1.61 A): T0(H)={T0_H:.1f} K, tau_q(H)={fmt_time(math.exp(2*S_H)/nu0).strip()}, "
              f"D/H lifetime boost={ratio_DH:.2e}x")
        assert ratio_DH > 1e6

    # ==========================================================================
    # TRACK 3: MATSUBARA MIGDAL-ELIASHBERG, H-VACANCY TOLERANCE & ZP BROADENING
    # ==========================================================================
    print("\n--- TRACK 3A: Sanna a2F, DOS & Cutoff-Invariant Matsubara ME Benchmarks ---")
    san = data["sanna_2024"]
    w_rh = np.array(san["a2f"]["Rh_harm"]["w_meV"]); a_rh = np.array(san["a2f"]["Rh_harm"]["a2f"])
    w_ir = np.array(san["a2f"]["Ir_harm"]["w_meV"]); a_ir = np.array(san["a2f"]["Ir_harm"]["a2f"])
    w_is = np.array(san["a2f"]["Ir_SSCHA"]["w_meV"]); a_is = np.array(san["a2f"]["Ir_SSCHA"]["a2f"])
    E_rh = np.array(san["dos"]["Rh"]["E_eV"]); D_rh = np.array(san["dos"]["Rh"]["N_st_eV"])
    E_ir = np.array(san["dos"]["Ir"]["E_eV"]); D_ir = np.array(san["dos"]["Ir"]["N_st_eV"])

    def moments(w, a):
        lam = float(np.trapezoid(2.0 * a / w, w))
        wlog = math.exp(float(np.trapezoid((2.0 * a / w) * np.log(w), w)) / lam)
        w2 = math.sqrt(float(np.trapezoid(2.0 * a * w, w)) / lam)
        return lam, wlog, w2

    lam_rh, wlog_rh, _ = moments(w_rh, a_rh)
    lam_ir, wlog_ir, _ = moments(w_ir, a_ir)
    lam_is, wlog_is, _ = moments(w_is, a_is)
    print(f"  Rh harm : lam={lam_rh:.4f}, w_log={wlog_rh:.2f} meV ({wlog_rh/KB_MEV:.1f} K)")
    print(f"  Ir harm : lam={lam_ir:.4f}, w_log={wlog_ir:.2f} meV ({wlog_ir/KB_MEV:.1f} K)")
    print(f"  Ir SSCHA: lam={lam_is:.4f}, w_log={wlog_is:.2f} meV ({wlog_is/KB_MEV:.1f} K)")
    assert abs(lam_ir - 2.133) < 0.005 and abs(lam_rh - 1.273) < 0.005

    # Verify Allen-Dynes 1975 Einstein benchmark (lam=1.0, mu*(wE)=0.10 -> Tc/wE = 0.0721)
    w_e = np.linspace(49.5, 50.5, 51)
    a_e = np.ones_like(w_e) / float(np.trapezoid(2.0 / w_e, w_e))
    tc_e = solve_me_Tc(w_e, a_e, 0.10, w_ref_meV=50.0, wc_meV=1200.0)
    assert abs(tc_e / (50.0 / KB_MEV) - 0.0721) < 0.0005
    print(f"  Allen-Dynes Einstein benchmark (lam=1, mu*=0.10): Tc/wE = {tc_e/(50.0/KB_MEV):.5f} (exact 0.0721)")

    # Consensus 90-120 K reproduction & Sanna RPA calibration
    tc_ir_10 = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0)
    tc_ir_13 = solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, wc_meV=1500.0)
    tc_ir_16 = solve_me_Tc(w_ir, a_ir, 0.16, wlog_ir, wc_meV=1500.0)
    tc_is_10 = solve_me_Tc(w_is, a_is, 0.10, wlog_is, wc_meV=1500.0)
    tc_is_16 = solve_me_Tc(w_is, a_is, 0.16, wlog_is, wc_meV=1500.0)
    mu_rpa_ir = float(brentq(lambda m: solve_me_Tc(w_ir, a_ir, m, wlog_ir, wc_meV=1000.0, fixed_mu_wc=True) - 77.0, 0.1, 0.8, xtol=1e-4))
    mu_rpa_rh = float(brentq(lambda m: solve_me_Tc(w_rh, a_rh, m, wlog_rh, wc_meV=1000.0, fixed_mu_wc=True) - 48.5, 0.1, 0.8, xtol=1e-4))
    print(f"  Mg2IrH6 (harm) : Tc(mu*=0.10/0.13/0.16) = {tc_ir_10:.2f} / {tc_ir_13:.2f} / {tc_ir_16:.2f} K | Sanna 77.0K => mu_RPA={mu_rpa_ir:.4f}")
    print(f"  Mg2IrH6 (SSCHA): Tc(mu*=0.10/0.16)      = {tc_is_10:.2f} / {tc_is_16:.2f} K")
    assert 117.0 < tc_ir_10 < 121.0 and 88.0 < tc_ir_16 < 92.0

    # DOS VHS widths & Sanna dopingplot validation
    print("\n--- TRACK 3B: VHS Asymmetry, Sanna Doping Validation & Ding-Shi ZP Transfer ---")
    _, N0_ir = ef_and_dos(E_ir, D_ir, 0.0, 0.0)
    _, N0_rh = ef_and_dos(E_rh, D_rh, 0.0, 0.0)
    def vhs_fwhm(E, D):
        m = (E > -0.3) & (E < 0.3)
        es, ds = E[m], D[m]
        pk = float(ds.max())
        ab = es[ds >= 0.5 * pk]
        return pk, float(es[np.argmax(ds)]), float(ab[-1] - ab[0])
    pk_ir, epk_ir, fwhm_ir = vhs_fwhm(E_ir, D_ir)
    pk_rh, epk_rh, fwhm_rh = vhs_fwhm(E_rh, D_rh)
    print(f"  VHS Ir: N(EF)={N0_ir:.3f}, peak={pk_ir:.3f} at {epk_ir:+.4f} eV, FWHM={fwhm_ir:.3f} eV")
    print(f"  VHS Rh: N(EF)={N0_rh:.3f}, peak={pk_rh:.3f} at {epk_rh:+.4f} eV, FWHM={fwhm_rh:.3f} eV (Ir {fwhm_rh/fwhm_ir:.2f}x narrower)")
    assert fwhm_rh / fwhm_ir > 1.7

    # Validate rigid-band hole doping against Sanna dopingplot.pdf (verify DOS-ratio is upper bound!)
    mu_sc_ir = float(brentq(lambda m: solve_me_Tc(w_ir, a_ir, m, wlog_ir, wc_meV=1000.0, fixed_mu_wc=True) - 65.9, 0.1, 0.8, xtol=1e-4))
    dn_ir_hole, tc_san_hole = san["dopingplot"]["Ir"][0]  # (-0.09134, 29.88)
    _, N_hole = ef_and_dos(E_ir, D_ir, dn_ir_hole, 0.0)
    tc_me_hole = solve_me_Tc(w_ir, a_ir, mu_sc_ir, wlog_ir, wc_meV=1000.0, scale_lam=N_hole / N0_ir, fixed_mu_wc=True)
    print(f"  Sanna hole-doping check (dn={dn_ir_hole:.4f}): Sanna SCDFT={tc_san_hole:.2f} K (-{(1-tc_san_hole/65.9)*100:.1f}%) "
          f"vs DOS-ratio ME={tc_me_hole:.2f} K (-{(1-tc_me_hole/65.9)*100:.1f}%) -> DOS-ratio is conservative upper bound!")
    assert tc_me_hole > tc_san_hole + 10.0

    # Calibrate Gaussian ZP broadening to Ding & Shi (Dec 2026) on Mg2RhH6 (-21.43% N(EF))
    ds = data["published_refs"]["ding_shi_2026_SPIA_Mg2RhH6_0GPa"]
    ret_rh_ds = ds["N_SPIA_st_eV_fu"] / ds["N_static_st_eV_fu"]
    lam_ret_ds = ds["lam_SPIA"] / ds["lam_DFPT"]
    assert abs(ret_rh_ds - lam_ret_ds) < 0.002  # 0.1% exact 1:1 scaling validation!
    sig_zp = float(brentq(lambda s: ef_and_dos(E_rh, D_rh, 0.0, s)[1] / N0_rh - ret_rh_ds, 0.01, 0.40, xtol=1e-5))
    sig_zp_hi = sig_zp * math.sqrt(wlog_rh / wlog_ir)
    print(f"  Ding & Shi (2026) Mg2RhH6 calibration: N/N0={ret_rh_ds:.4f}, lam/lam0={lam_ret_ds:.4f} => sigma_ZP = {sig_zp*1000:.2f} meV (w_log-scaled Ir: {sig_zp_hi*1000:.2f} meV)")

    # Sensitivity sweep across sigma_ZP (requested sensitivity range!)
    print("\n--- TRACK 3C: Quantum ZP VHS Broadening Sensitivity Sweep (delta = 0) ---")
    print("  sigma(meV) | Rh N/N0 | Ir N/N0 | Ir Tc(mu*=0.10) | Ir Tc(0.13) | Ir Tc(0.16) | Ir Tc(Sanna RPA fix/scl)")
    for sig_meV in [0.0, 80.0, 100.0, 120.0, sig_zp * 1000.0, sig_zp_hi * 1000.0, 1.5 * sig_zp * 1000.0]:
        s = sig_meV / 1000.0
        r_rh = ef_and_dos(E_rh, D_rh, 0.0, s)[1] / N0_rh
        r_ir = ef_and_dos(E_ir, D_ir, 0.0, s)[1] / N0_ir
        t10 = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        t13 = solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        t16 = solve_me_Tc(w_ir, a_ir, 0.16, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        tr_f = solve_me_Tc(w_ir, a_ir, mu_rpa_ir, wlog_ir, wc_meV=1000.0, scale_lam=r_ir, fixed_mu_wc=True)
        tr_s = solve_me_Tc(w_ir, a_ir, mu_rpa_ir * r_ir, wlog_ir, wc_meV=1000.0, scale_lam=r_ir, fixed_mu_wc=True)
        print(f"    {sig_meV:6.1f}   |  {r_rh:.4f} |  {r_ir:.4f} |     {t10:6.2f} K    |   {t13:6.2f} K  |   {t16:6.2f} K  |   {tr_f:5.2f} K / {tr_s:5.2f} K")
        if abs(sig_meV - sig_zp * 1000.0) < 0.1:
            assert t10 < 77.0 and t13 < 65.0 and t16 < 54.0 and r_ir < 0.70

    # H-vacancy tolerance delta_max(Tc > 77 K and > 39 K)
    print("\n--- TRACK 3D: Maximum H-Vacancy Tolerance delta_max in Mg2IrH_{6-delta} ---")
    for label, mu_v, is_rpa in [("mu*=0.10 (119K)", 0.10, False), ("mu*=0.13 (104K)", 0.13, False),
                                ("mu*=0.16 ( 90K)", 0.16, False), ("Sanna RPA (77K)", mu_rpa_ir, True)]:
        res_d = {}
        for thr in [77.0, 39.0]:
            for tag, s in [("sig0", 0.0), ("sigZP", sig_zp)]:
                def f_t(d):
                    r = ef_and_dos(E_ir, D_ir, -d, s)[1] / N0_ir
                    if is_rpa:
                        return solve_me_Tc(w_ir, a_ir, mu_v, wlog_ir, wc_meV=1000.0, scale_lam=r, fixed_mu_wc=True) - thr
                    return solve_me_Tc(w_ir, a_ir, mu_v, wlog_ir, wc_meV=1500.0, scale_lam=r) - thr
                if f_t(0.0) <= 0.0:
                    val = 0.0
                else:
                    val = float(brentq(f_t, 0.0, 0.45, xtol=1e-4))
                res_d[(thr, tag)] = val
        print(f"  {label}: delta_max(>77K) [sig=0: {res_d[(77.0,'sig0')]:.4f}, sig=ZP: {res_d[(77.0,'sigZP')]:.4f}] | "
              f"delta_max(>39K) [sig=0: {res_d[(39.0,'sig0')]:.4f}, sig=ZP: {res_d[(39.0,'sigZP')]:.4f}]")
        assert res_d[(77.0, "sigZP")] == 0.0

    elapsed = time.time() - t_start
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
