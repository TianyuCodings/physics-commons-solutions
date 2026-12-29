#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006827 (PC-6827, revision of #11977):
"Quantitative Thermodynamic Obstruction, Cryogenic Kinetic Trapping Bounds,
and Stoichiometry/Zero-Point Superconductivity Limits for Cubic Mg2IrH6
via Non-Equilibrium Hydrogenation of Mg2IrH5"

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Data source: Bundled offline published DFT/experimental dataset `data.json`
in the same directory (resolved via __file__, CWD-independent).
Reproduces every reported number and asserts all key identities, cross-checks,
uncertainty brackets, and bounds; exits 0 on success.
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
CM1_TO_EV = 1.239841984e-4         # hc in eV * cm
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


def fmt_P(p):
    return " >150" if math.isinf(p) else f"{p:5.1f}"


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


def vinet_V(P, V0, K0, Kp):
    if P <= 0.0:
        return V0
    return float(brentq(lambda v: vinet_P(v, V0, K0, Kp) - P, 0.2, V0))


def vinet_E(V, V0, K0, Kp):
    """Exact strain energy int_V^V0 P(V') dV' in GPa*cm^3/mol (= kJ/mol) for Vinet EOS."""
    x = (V / V0) ** (1.0 / 3.0)
    eta = 1.5 * (Kp - 1.0)
    u = eta * (1.0 - x)
    return (9.0 * K0 * V0 / (eta ** 2)) * ((u - 1.0) * math.exp(u) + 1.0)


def vinet_int_VdP_Jmol(P1, P2, V0, K0, Kp):
    """Exact integral int_{P1}^{P2} V(P') dP' in J/mol for Vinet EOS."""
    V1 = vinet_V(P1, V0, K0, Kp)
    V2 = vinet_V(P2, V0, K0, Kp)
    return 1e3 * ((P2 * V2 + vinet_E(V2, V0, K0, Kp)) - (P1 * V1 + vinet_E(V1, V0, K0, Kp)))


def mu_H_ideal_rel_0K(T):
    """0.5*[G°(T, 1 bar) - H°(0 K)] in eV/H for ideal H2(g) (nuclear spin excluded, NIST convention)."""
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


def einstein_Fvib(modes_cm1, T, scale=1.0):
    """Harmonic Einstein vibrational free energy (ZPE + thermal) in eV for a list of mode frequencies."""
    tot = 0.0
    for w in modes_cm1:
        hw = w * scale * CM1_TO_EV
        tot += 0.5 * hw
        if T > 1.0:
            tot += KB_EV * T * math.log(1.0 - math.exp(-hw / (KB_EV * T)))
    return tot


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


def ef_and_dos_ncons(E_grid, D_grid, delta_n, sigma_eV=0.0):
    """Particle-number-conserving chemical potential mu(sigma, delta_n) solving int_{-inf}^{mu} N_sigma dE = int_{-inf}^0 N_0 dE + delta_n."""
    Eu0, Du0 = broadened_dos(E_grid, D_grid, 0.0)
    cum0 = np.concatenate([[0.0], np.cumsum(0.5 * (Du0[:-1] + Du0[1:]) * np.diff(Eu0))])
    n_ref = float(np.interp(0.0, Eu0, cum0))
    Eu, Du = broadened_dos(E_grid, D_grid, sigma_eV)
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (Du[:-1] + Du[1:]) * np.diff(Eu))])
    ef = float(np.interp(n_ref + delta_n, cum, Eu))
    return ef, float(np.interp(ef, Eu, Du))


def main():
    t_start = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data.json"), "r") as f:
        data = json.load(f)

    print("==========================================================================")
    print("PC-006827 VERIFICATION SUITE (REVISION 1, OFFLINE STDLIB + NUMPY + SCIPY)")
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
            assert abs((dE67 - dE56) - U_fcc) < 1e-12
            P_r3m = (e7f["E_fu"] - e7r["E_fu"]) / ((e7r["V_fu"] - e7f["V_fu"]) * EV_PER_GPA_A3)
            U_glob = e5["E_fu"] + e7r["E_fu"] - 2.0 * e6["E_fu"]
            print(f"  {M:2s} ({tag:8s}): dE5->6={dE56:+.4f}, dE6->7={dE67:+.4f}, "
                  f"U_eff^FCC={U_fcc:+.4f} eV/H, U_glob={U_glob:+.4f}, gap7={e7f['gap']:.3f} eV, P_R3m->FCC={P_r3m:.2f} GPa")
            if tag == "H5_I4mm":
                u_pbe[M] = {"dE56": dE56, "dE67": dE67, "U_fcc": U_fcc, "U_glob": U_glob, "P_r3m": P_r3m}

    dE_ord_Co = alex["metals"]["Co"]["H5_I4mm"]["E_fu"] - alex["metals"]["Co"]["H5_P4nmm"]["E_fu"]
    assert abs(dE_ord_Co - 0.102275) < 1e-4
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

    # Cross-check integral of d2V against Hansen SI_fig_Hull (0-35 GPa) and extract H5 ordering shift
    hhull = data["hansen_2024_castep_pbesol"]["SI_fig_Hull_0_35GPa"]
    d5_0 = float(np.interp(0.0, hhull["H5_C2m"]["P_GPa"], hhull["H5_C2m"]["d_hull_meV_at"]))
    d5_i4_0 = float(np.interp(0.0, hhull["H5_I4mm"]["P_GPa"], hhull["H5_I4mm"]["d_hull_meV_at"]))
    d6_0 = float(np.interp(0.0, hhull["H6_Fm3m"]["P_GPa"], hhull["H6_Fm3m"]["d_hull_meV_at"]))
    d7_0 = float(np.interp(0.0, hhull["H7_Fm3m"]["P_GPa"], hhull["H7_Fm3m"]["d_hull_meV_at"]))
    dE_ord_Ir = 8.0 * (d5_i4_0 - d5_0) / 1000.0  # 0.03986 eV/f.u. (I4mm -> C2/m in Hansen SI_fig_Hull)
    assert abs(dE_ord_Ir - 0.03986) < 5e-4
    print(f"  Derived H5 ordering shifts (I4mm -> ground-state ordered): Ir(C2/m)={dE_ord_Ir*1000:.2f} meV/f.u., Co(P4/nmm)={dE_ord_Co*1000:.2f} meV/f.u.")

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

    for P, T in [(0, 0), (0, 300), (0, 1000), (20, 300), (28, 1700)]:
        vals = [U_eff_Ir(P, T, zs, sc) for zs, sc in [(0, S_CFG_CORR), (0, S_CFG_SITE), (1, S_CFG_CORR), (1, S_CFG_SITE)]]
        assert all(v < 0.0 for v in vals)
        print(f"  U_eff^FCC(Ir, {P:4.0f} GPa, {T:4.0f} K): stat_corr={vals[0]:+.4f}, stat_site={vals[1]:+.4f}, QHA0_corr={vals[2]:+.4f}, QHA0_site={vals[3]:+.4f} eV/H")

    for T in [0, 300, 1000, 1500]:
        pcs = [float(brentq(lambda p: U_eff_Ir(p, T, zs, sc), 0.0, 200.0))
               for zs, sc in [(0, S_CFG_CORR), (0, S_CFG_SITE), (1, S_CFG_CORR), (1, S_CFG_SITE)]]
        print(f"  P_crit^Ir(T={T:4d} K): stat_corr={pcs[0]:5.1f}, stat_site={pcs[1]:5.1f}, QHA0_corr={pcs[2]:5.1f}, QHA0_site={pcs[3]:5.1f} GPa")

    # ==========================================================================
    # TRACK 1D: H2 EOS, EXPLICIT delta_ref / SOLID-VIB BREAKDOWN & P-T BRACKETS
    # ==========================================================================
    print("\n--- TRACK 1D: Real-Gas H2 EOS, Optical-H Vibrational Audit & (P,T) Phase Boundaries ---")
    j_a = np.array(data["published_refs"]["joubert_2010_H2"]["a_m3_mol"])
    j_b = np.array(data["published_refs"]["joubert_2010_H2"]["b_Pa"])
    j_c = data["published_refs"]["joubert_2010_H2"]["c_m3_mol"]
    l_ref = data["published_refs"]["loubeyre_1996_Vinet_H2"]

    for P_chk in [10.0, 20.0, 30.0, 50.0, 74.0, 100.0]:
        P_Pa = P_chk * 1e9
        Vj = (R_GAS * 300.0 / P_Pa + float(np.sum(j_a * np.exp(-P_Pa / j_b))) + j_c) * 1e6
        Vl = vinet_V(P_chk, l_ref["V0_cm3_mol"], l_ref["B0_GPa"], l_ref["Bp"])
        assert abs(Vj / Vl - 1.0) < 0.015
    # Verify analytic Vinet integral against trapezoidal quadrature on [100, 150] GPa
    p_vchk = np.linspace(100.0, 150.0, 401)
    v_vchk = np.array([vinet_V(p, l_ref["V0_cm3_mol"], l_ref["B0_GPa"], l_ref["Bp"]) for p in p_vchk])
    assert abs(vinet_int_VdP_Jmol(100.0, 150.0, l_ref["V0_cm3_mol"], l_ref["B0_GPa"], l_ref["Bp"]) - float(np.trapezoid(v_vchk, p_vchk)) * 1e3) < 0.5
    for T_chk, S_ref in [(298.15, 130.680), (1000.0, 166.216)]:
        dt = 0.01
        S_calc = -((mu_H_ideal_rel_0K(T_chk + dt) - mu_H_ideal_rel_0K(T_chk - dt)) / (2.0 * dt)) * 2.0 * F_FARADAY
        assert abs(S_calc - S_ref) / S_ref < 0.003
    print("  Verified Joubert (2010) H2 EOS (<1.2% vs Loubeyre 1996 to 100 GPa; Loubeyre Vinet stitched >100 GPa) & NIST-JANAF (<0.2%).")

    # Explicit physical decomposition of alignment constant delta_ref and illustrative Raman-based optical-H F_vib(T)
    dE_H_ref = alex["E_H_solid_raw"] - alex["E_H_solid_lowest"]  # agm011136793 (-3.3641) - agm073370398 (-3.3921) = +0.0280 eV/H
    assert abs(dE_H_ref - 0.028023) < 1e-4
    om = data["published_refs"]["optical_H_modes_cm1"]
    ZPE_half_H2 = om["ZPE_half_H2_eV"]
    m_H5, m_H6, m_H7 = om["H5_15modes_cm1"], om["H6_18modes_cm1"], om["H7_21modes_cm1"]
    z5 = einstein_Fvib(m_H5, 0.0)
    z6 = einstein_Fvib(m_H6, 0.0)
    z7 = einstein_Fvib(m_H7, 0.0)
    dz56_0 = (z6 - z5) - ZPE_half_H2
    dz67_0 = (z7 - z6) - ZPE_half_H2
    dz57_0 = 0.5 * (z7 - z5) - ZPE_half_H2
    d2z_opt = z5 + z7 - 2.0 * z6
    print(f"  Alexandria H2 ref offset (agm011136793 - agm073370398): dE_H_ref = {dE_H_ref:+.4f} eV/H")
    print(f"  Illustrative Raman-based optical-H ZPE (O_h T2g deg=3, vs 0.5*ZPE(H2)={ZPE_half_H2:.4f} eV/H):")
    print(f"    0 K: dZPE(5->6)={dz56_0:+.4f}, dZPE(6->7)={dz67_0:+.4f}, avg 5->7={dz57_0:+.4f} eV/H | d2ZPE={d2z_opt:+.4f} eV/H (Dolui QHA: {d2E_ZPE_QHA:+.4f})")
    print(f"    Combined 0 K alignment (dE_H_ref + dZPE): 5->6={dE_H_ref+dz56_0:+.4f}, avg 5->7={dE_H_ref+dz57_0:+.4f}, 6->7={dE_H_ref+dz67_0:+.4f} eV/H (in [0.020, 0.100])")
    assert abs(dz57_0 - 0.0311) < 0.001
    assert abs(d2z_opt - 0.0767) < 0.001
    assert 0.020 <= dE_H_ref + dz57_0 <= 0.100

    def delta_mu_H_joubert(P_GPa, T):
        P = P_GPa * 1e9
        nonid = 0.5 * (float(np.sum(j_a * j_b * (1.0 - np.exp(-P / j_b)))) + j_c * P) * EV_PER_JMOL
        return nonid if T <= 1.0 else (mu_H_ideal_rel_0K(T) + 0.5 * KB_EV * T * math.log(P_GPa / 1e-4) + nonid)

    def delta_mu_H(P_GPa, T, P_stitch=100.0):
        """Joubert (2010) H2 EOS up to 100 GPa; Loubeyre (1996) Vinet EOS + ideal thermal term stitched above 100 GPa."""
        if P_GPa <= P_stitch:
            return delta_mu_H_joubert(P_GPa, T)
        base = delta_mu_H_joubert(P_stitch, T)
        dmu_l = 0.5 * vinet_int_VdP_Jmol(P_stitch, P_GPa, l_ref["V0_cm3_mol"], l_ref["B0_GPa"], l_ref["Bp"]) * EV_PER_JMOL
        dmu_th = 0.5 * KB_EV * (T - 300.0) * math.log(P_GPa / P_stitch) if T > 1.0 else 0.0
        return base + dmu_l + dmu_th

    def solve_P(rhs_fn, T, P_max=150.0, dmu_fn=delta_mu_H):
        """Scan dense pressure grid for the FIRST sign crossing of f(P) = delta_mu_H - rhs(P) (handles non-monotonic f)."""
        f = lambda p: dmu_fn(p, T) - rhs_fn(p)
        if f(1e-4) >= 0.0:
            return 1e-4
        grid = np.concatenate([np.geomspace(1e-4, 1.0, 40), np.linspace(1.0, P_max, 600)[1:]])
        p_prev = float(grid[0])
        for p in grid[1:]:
            p = float(p)
            if f(p) >= 0.0:
                return float(brentq(f, p_prev, p))
            p_prev = p
        return float("inf")

    # Ir direct H5 <-> H7 transition: static-solid delta_ref bracket [0.02, 0.064, 0.10] + S_cfg + illustrative optical-H Einstein vib
    dE57_Ir_I4mm = 0.5 * (u_pbe["Ir"]["dE56"] + u_pbe["Ir"]["dE67"])
    dE57_Ir_C2m = dE57_Ir_I4mm + 0.5 * dE_ord_Ir  # derived directly from Hansen SI_fig_Hull (0.01993 eV/H)
    print("\n  [Ir H5 <-> H7 (Fm-3m) direct 2-H boundary (GPa)]:")
    for T in [300, 1000, 1500, 1700]:
        P_lo  = solve_P(lambda p: dE57_Ir_C2m + 0.020 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_mid = solve_P(lambda p: dE57_Ir_C2m + 0.064 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_hi  = solve_P(lambda p: dE57_Ir_C2m + 0.100 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_site = solve_P(lambda p: dE57_Ir_C2m + 0.064 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_SITE, T)
        P_noord = solve_P(lambda p: dE57_Ir_I4mm + 0.064 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        dvib0 = dE_H_ref + 0.5 * (einstein_Fvib(m_H7, T, 1.0) - einstein_Fvib(m_H5, T, 1.0)) - ZPE_half_H2
        dvibp = dE_H_ref + 0.5 * (einstein_Fvib(m_H7, T, 1.2) - einstein_Fvib(m_H5, T, 1.2)) - ZPE_half_H2
        P_vib0 = solve_P(lambda p: dE57_Ir_C2m + dvib0 + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        P_vibp = solve_P(lambda p: dE57_Ir_C2m + dvibp + 0.5 * (bm3_int_VdP(p, *bm["H7_Fm3m"]) - bm3_int_VdP(p, *bm["H5_C2m"])) + 0.5 * T * S_CFG_CORR, T)
        print(f"    T={T:4d} K: static_corr={P_mid:5.1f} [{P_lo:4.1f}..{P_hi:4.1f}] (I4mm:{P_noord:4.1f}, site:{P_site:4.1f}) | "
              f"EinVib(0GPa/+20%): {P_vib0:4.1f} / {P_vibp:4.1f} GPa")
        if T == 300:
            assert 15.0 <= P_lo <= P_mid <= P_hi <= 21.0 and 17.0 <= P_vib0 <= 20.0
        if T == 1700:
            assert P_vib0 > 31.0 and P_lo > 44.0  # strictly above Hansen's 28 GPa across all models

    # Rh H5 <-> H6 <-> H7 open window: explicit EOS comparison (Alam DFT-scaled, Alam direct, Wu exp K0, Ir-proxy) + delta_ref & ordering brackets
    V0_rh5 = alex["metals"]["Rh"]["H5_I4mm"]["V_fu"]
    V0_rh6 = alex["metals"]["Rh"]["H6_Fm3m"]["V_fu"]
    V0_rh7 = alex["metals"]["Rh"]["H7_Fm3m"]["V_fu"]
    k5_ir, k6_ir, k7_ir = bm["H5_C2m"][1], bm["H6_Fm3m"][1], bm["H7_Fm3m"][1]

    alam_B = data["published_refs"]["alam_2026_Mg2TmH6_elastic"]["B_H_GPa"]
    s_alam = alam_B["Mg2RhH6"] / alam_B["Mg2IrH6"]  # 73.52 / 76.21 = 0.96470
    k5_al, k6_al, k7_al = k5_ir * s_alam, k6_ir * s_alam, k7_ir * s_alam
    k5_ad, k6_ad, k7_ad = alam_B["Mg2RhH6"] * (k5_ir / k6_ir), alam_B["Mg2RhH6"], alam_B["Mg2RhH6"] * (k7_ir / k6_ir)

    wu = data["published_refs"]["wu_2026_Mg2RhHx"]
    k5_wu = wu["Mg2RhH5_C"]["B0_GPa"]
    k6_wu = wu["Mg2RhH6"]["B0_GPa"]
    k7_wu = k6_wu * (k7_ir / k6_ir)  # ratio-scaled from Wu H6 (no experimental H7 EOS exists)

    print(f"\n  [Rh H5 <-> H6 <-> H7 boundaries across Rh EOS models & delta_ref in [0.02, 0.10] eV/H (GPa)]:")
    print(f"    Alam (2026) DFT B_H(Rh)/B_H(Ir) = {alam_B['Mg2RhH6']:.2f}/{alam_B['Mg2IrH6']:.2f} = {s_alam:.4f} -> K0=({k5_al:.2f}, {k6_al:.2f}, {k7_al:.2f}) GPa")
    print(f"    Wu (2026) exp B0(H5-C, H6, ratio-H7) = ({k5_wu:.2f}, {k6_wu:.2f}, {k7_wu:.2f}) GPa (paired w/ DFT-consistent Alex V0)")
    rh_eos_models = [
        ("Alam-scaled DFT K0 (primary)", (V0_rh5, k5_al, 4.0), (V0_rh6, k6_al, 4.0), (V0_rh7, k7_al, 4.0)),
        ("Alam direct B0=73.52 GPa    ", (V0_rh5, k5_ad, 4.0), (V0_rh6, k6_ad, 4.0), (V0_rh7, k7_ad, 4.0)),
        ("Wu exp K0 + DFT-consist. V0 ", (V0_rh5, k5_wu, 4.0), (V0_rh6, k6_wu, 4.0), (V0_rh7, k7_wu, 4.0)),
        ("Ir-proxy K0 (prev. sub. ref)", (V0_rh5, k5_ir, 4.0), (V0_rh6, k6_ir, 4.0), (V0_rh7, k7_ir, 4.0)),
    ]
    rh_p67_1000_ranges = {}
    for mlabel, e5, e6, e7 in rh_eos_models:
        print(f"    Model: {mlabel}")
        for T in [300, 1000, 1400, 1500]:
            p56 = [solve_P(lambda p, dr=dr: u_pbe["Rh"]["dE56"] + dE_ord_Ir + dr + bm3_int_VdP(p, *e6) - bm3_int_VdP(p, *e5) + T * S_CFG_CORR, T)
                   for dr in [0.020, 0.064, 0.100]]
            p67 = [solve_P(lambda p, dr=dr: u_pbe["Rh"]["dE67"] + dr + bm3_int_VdP(p, *e7) - bm3_int_VdP(p, *e6), T)
                   for dr in [0.020, 0.064, 0.100]]
            assert p67[0] > p56[2] + 15.0  # Open window strictly persists across all models & brackets
            print(f"      T={T:4d} K: P56={fmt_P(p56[1])} [{fmt_P(p56[0])}..{fmt_P(p56[2])}] | "
                  f"P67={fmt_P(p67[1])} [{fmt_P(p67[0])}..{fmt_P(p67[2])}] GPa")
            if T == 1000:
                rh_p67_1000_ranges[mlabel.strip()] = (p67[0], p67[1], p67[2])

    # Assert exact Reviewer 2 bracket checks at 1000 K
    assert 54.5 < rh_p67_1000_ranges["Ir-proxy K0 (prev. sub. ref)"][0] < 55.5
    assert 76.5 < rh_p67_1000_ranges["Ir-proxy K0 (prev. sub. ref)"][2] < 77.5
    assert 55.0 < rh_p67_1000_ranges["Alam-scaled DFT K0 (primary)"][0] < 56.5
    assert 78.0 < rh_p67_1000_ranges["Alam-scaled DFT K0 (primary)"][2] < 79.0
    assert 51.0 < rh_p67_1000_ranges["Wu exp K0 + DFT-consist. V0"][0] < 53.0
    assert 69.0 < rh_p67_1000_ranges["Wu exp K0 + DFT-consist. V0"][2] < 71.0

    # Assert non-monotonic solve_P catches first crossing even when f(150 GPa) < 0
    rhs_nm = lambda p: u_pbe["Rh"]["dE67"] + 0.020 + bm3_int_VdP(p, V0_rh7, k7_al, 4.0) - bm3_int_VdP(p, V0_rh6, k6_al, 4.0)
    assert delta_mu_H(150.0, 1400.0) - rhs_nm(150.0) < 0.0
    assert 102.0 < solve_P(rhs_nm, 1400.0) < 103.5

    # Rh ordering-shift sensitivity (0.00 to dE_ord_Co = 0.1023 eV/f.u.) & illustrative optical-H Einstein vib check
    print("    Rh P56 ordering-shift bracket (dE_ord = 0 / Ir 0.040 / Co 0.102 eV/f.u., Alam-scaled K0, dref=0.064):")
    for T in [300, 1000, 1400, 1500]:
        vo = [solve_P(lambda p, do=do: u_pbe["Rh"]["dE56"] + do + 0.064 + bm3_int_VdP(p, V0_rh6, k6_al, 4.0) - bm3_int_VdP(p, V0_rh5, k5_al, 4.0) + T * S_CFG_CORR, T)
              for do in [0.0, dE_ord_Ir, dE_ord_Co]]
        print(f"      T={T:4d} K: ord=0 -> {vo[0]:5.1f}, ord=0.040 -> {vo[1]:5.1f}, ord=0.102 -> {vo[2]:5.1f} GPa")
    print("    Rh illustrative optical-H Einstein check (O_h T2g=3 + dE_H_ref, Alam-scaled K0, ord=0.040):")
    for T in [300, 1000, 1400]:
        dv56_0 = dE_H_ref + (einstein_Fvib(m_H6, T, 1.0) - einstein_Fvib(m_H5, T, 1.0)) - ZPE_half_H2
        dv67_0 = dE_H_ref + (einstein_Fvib(m_H7, T, 1.0) - einstein_Fvib(m_H6, T, 1.0)) - ZPE_half_H2
        dv56_p = dE_H_ref + (einstein_Fvib(m_H6, T, 1.2) - einstein_Fvib(m_H5, T, 1.2)) - ZPE_half_H2
        dv67_p = dE_H_ref + (einstein_Fvib(m_H7, T, 1.2) - einstein_Fvib(m_H6, T, 1.2)) - ZPE_half_H2
        p56_0 = solve_P(lambda p: u_pbe["Rh"]["dE56"] + dE_ord_Ir + dv56_0 + bm3_int_VdP(p, V0_rh6, k6_al, 4.0) - bm3_int_VdP(p, V0_rh5, k5_al, 4.0) + T * S_CFG_CORR, T)
        p67_0 = solve_P(lambda p: u_pbe["Rh"]["dE67"] + dv67_0 + bm3_int_VdP(p, V0_rh7, k7_al, 4.0) - bm3_int_VdP(p, V0_rh6, k6_al, 4.0), T)
        p56_p = solve_P(lambda p: u_pbe["Rh"]["dE56"] + dE_ord_Ir + dv56_p + bm3_int_VdP(p, V0_rh6, k6_al, 4.0) - bm3_int_VdP(p, V0_rh5, k5_al, 4.0) + T * S_CFG_CORR, T)
        p67_p = solve_P(lambda p: u_pbe["Rh"]["dE67"] + dv67_p + bm3_int_VdP(p, V0_rh7, k7_al, 4.0) - bm3_int_VdP(p, V0_rh6, k6_al, 4.0), T)
        print(f"      T={T:4d} K: 0GPa-modes P56={fmt_P(p56_0)}, P67={fmt_P(p67_0)} | +20%-modes P56={fmt_P(p56_p)}, P67={fmt_P(p67_p)} GPa")
        if T == 1000:
            assert 58.0 < p67_0 < 65.0 and 77.0 < p67_p < 84.0

    # Electrochemical CHE Potential Inversion (Refutation of Lee Sept 2026) & Vegard Rh Alloying
    print("\n--- TRACK 1E: Electrochemical Potential Inversion (300 K, 1 bar) & Vegard Rh Alloying ---")
    muH_300 = delta_mu_H(1e-4, 300.0)
    d2F_QHA_300 = d2E_ZPE_QHA + 2.0 * dF_th_einstein(300.0, n_m_fit, w_s_fit)  # consistent with Track 1C at 300 K
    dE67_dolui = data["published_refs"]["dolui_2024_fig2a_enthalpy_0GPa"]["dE67_PBEsol_eV_H"]
    dE56_dolui = dE67_dolui - U_fcc_dolui  # 0.2000 - (-0.2858) = +0.4858 eV/H
    for label, dE56, dE67, d2f in [
        ("Ir (Alex PBE, I4mm, static)",  u_pbe["Ir"]["dE56"], u_pbe["Ir"]["dE67"], 0.0),
        ("Ir (Alex PBE, C2/m, static)",  u_pbe["Ir"]["dE56"] + dE_ord_Ir, u_pbe["Ir"]["dE67"], 0.0),
        ("Ir (Alex PBE, C2/m, +QHA)",    u_pbe["Ir"]["dE56"] + dE_ord_Ir, u_pbe["Ir"]["dE67"], d2F_QHA_300),
        ("Ir (Dolui PBEsol, static)",    dE56_dolui, dE67_dolui, 0.0),
        ("Ir (Dolui PBEsol, +QHA)",      dE56_dolui, dE67_dolui, d2F_QHA_300),
        ("Rh (Alex PBE, I4mm, static)",  u_pbe["Rh"]["dE56"], u_pbe["Rh"]["dE67"], 0.0),
    ]:
        U56 = -(dE56 + 0.064 - muH_300 + 300.0 * S_CFG_CORR - 0.5 * d2f)
        U67 = -(dE67 + 0.064 - muH_300 + 0.5 * d2f)
        dU = U67 - U56
        # Verify exact invariance of Delta U_inv to delta_ref
        dU_alt = (-(dE67 + 0.020 - muH_300 + 0.5 * d2f)) - (-(dE56 + 0.020 - muH_300 + 300.0 * S_CFG_CORR - 0.5 * d2f))
        assert abs(dU - dU_alt) < 1e-12
        if label == "Ir (Dolui PBEsol, +QHA)":
            assert abs(dU - (-U_eff_Ir(0.0, 300.0, 1.0, S_CFG_CORR))) < 1e-12
        if label.startswith("Ir"):
            assert dU > 0.14
        else:
            assert dU < -0.20
        print(f"  {label:30s}: U_5->6={U56:+.3f} V, U_5->7={0.5*(U56+U67):+.3f} V, U_6->7={U67:+.3f} V | Delta U_inv={dU:+.3f} V")

    for T in [0, 300, 1000]:
        yc_c = (-u_pbe["Ir"]["U_fcc"] + T * S_CFG_CORR) / (u_pbe["Rh"]["U_fcc"] - u_pbe["Ir"]["U_fcc"])
        yc_s = (-u_pbe["Ir"]["U_fcc"] + T * S_CFG_SITE) / (u_pbe["Rh"]["U_fcc"] - u_pbe["Ir"]["U_fcc"])
        print(f"  Vegard y_c(T={T:4d} K, P=0): corr={yc_c:.3f}, site={yc_s:.3f}")

    # ==========================================================================
    # TRACK 2: AMBIENT-PRESSURE KINETIC RETENTION BOUNDS (x = 6.00)
    # ==========================================================================
    print("\n--- TRACK 2: Dolui (2024) Arrhenius Audit, Corrected Fickian (f=delta/6) Retention & VCNEB ---")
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
    lnD_900 = [p["lnD_cm2s"] for p in arr["Mg2IrH6_Fm3m"] if abs(p["T_K"] - 900.0) < 5.0][0]
    Ea_tab = 0.56
    D0_tab = math.exp(lnD_900 + Ea_tab / (KB_EV * 900.0))
    D300_tab = D0_tab * math.exp(-Ea_tab / (KB_EV * 300.0))
    print(f"  Conservative Table S1 bracket (Ea=0.56 eV, 900K anchor): D0={D0_tab:.4e} cm^2/s, D(300K)={D300_tab:.3e} cm^2/s")
    print(f"  Ratio D(H7)/D(H6) at 300 K: {arr_fits['Mg2IrH7_Fm3m'][2]/D300_tab:.2e} to {arr_fits['Mg2IrH7_Fm3m'][2]/D300_fig:.2e}")
    assert arr_fits["Mg2IrH7_Fm3m"][2] / D300_tab > 1e6

    # Corrected short-time Fickian retention times: lost hydrogen fraction f = delta / 6
    delta_sc = 0.05
    f_loss = delta_sc / 6.0  # 6 equivalent 24e H atoms per f.u. in Fm-3m Mg2IrH6
    ratio_sc_diff = (math.pi ** 3 / 16.0) * (f_loss ** 2)
    print(f"  Corrected Fickian fractional loss f = delta/6 = {f_loss:.6f} -> tau_SC/tau_diff = {ratio_sc_diff:.4e} (1/{1.0/ratio_sc_diff:.0f}x)")
    assert abs(1.0 / ratio_sc_diff - 7430.8) < 1.0

    print("  [Two-sided free-standing slab: c(0,t)=c(L,t)=0, c0=6 H/f.u.]:")
    for name, L_cm in [("100 nm", 1e-5), ("1 um", 1e-4), ("10 um", 1e-3)]:
        td_t = L_cm ** 2 / (math.pi ** 2 * D300_tab)
        td_f = L_cm ** 2 / (math.pi ** 2 * D300_fig)
        ts_t = math.pi * (f_loss ** 2) * (L_cm ** 2) / (16.0 * D300_tab)
        ts_f = math.pi * (f_loss ** 2) * (L_cm ** 2) / (16.0 * D300_fig)
        # Verify exact 36x reduction relative to uncorrected delta formula
        ts_old_t = math.pi * (delta_sc ** 2) * (L_cm ** 2) / (16.0 * D300_tab)
        assert abs(ts_old_t / ts_t - 36.0) < 1e-12
        Tf_1d_t = Ea_tab / (KB_EV * math.log(16.0 * D0_tab * 86400.0 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1d_f = Ea_fig / (KB_EV * math.log(16.0 * D0_fig * 86400.0 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1y_t = Ea_tab / (KB_EV * math.log(16.0 * D0_tab * 3.1557e7 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1y_f = Ea_fig / (KB_EV * math.log(16.0 * D0_fig * 3.1557e7 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        print(f"    L={name:6s}: 300K tau_diff=[{fmt_time(td_t).strip()}..{fmt_time(td_f).strip()}], "
              f"tau_SC(0.05)=[{fmt_time(ts_t).strip()}..{fmt_time(ts_f).strip()}] | "
              f"T_freeze(1d)=[{Tf_1d_t:.1f}..{Tf_1d_f:.1f}] K, (1y)=[{Tf_1y_t:.1f}..{Tf_1y_f:.1f}] K")
        if name == "100 nm":
            assert 0.095e-3 < ts_t < 0.110e-3 and 1.75e-3 < ts_f < 1.90e-3
            assert 153.0 < Tf_1d_t < 155.0 and 176.5 < Tf_1d_f < 178.5
            assert 134.0 < Tf_1y_t < 136.0 and 155.0 < Tf_1y_f < 157.0

    print("  [One-sided substrate-backed film: dc/dx(0,t)=0, c(L,t)=0 -> L_eff=2L (4x longer tau_SC)]:")
    for name, L_cm in [("100 nm", 1e-5), ("1 um", 1e-4), ("10 um", 1e-3)]:
        ts_t = math.pi * (f_loss ** 2) * (L_cm ** 2) / (4.0 * D300_tab)
        ts_f = math.pi * (f_loss ** 2) * (L_cm ** 2) / (4.0 * D300_fig)
        Tf_1d_t = Ea_tab / (KB_EV * math.log(4.0 * D0_tab * 86400.0 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1d_f = Ea_fig / (KB_EV * math.log(4.0 * D0_fig * 86400.0 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1y_t = Ea_tab / (KB_EV * math.log(4.0 * D0_tab * 3.1557e7 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        Tf_1y_f = Ea_fig / (KB_EV * math.log(4.0 * D0_fig * 3.1557e7 / (math.pi * f_loss ** 2 * L_cm ** 2)))
        print(f"    L={name:6s}: 300K tau_SC(1-sided)=[{fmt_time(ts_t).strip()}..{fmt_time(ts_f).strip()}] | "
              f"T_freeze(1d)=[{Tf_1d_t:.1f}..{Tf_1d_f:.1f}] K, (1y)=[{Tf_1y_t:.1f}..{Tf_1y_f:.1f}] K")

    tdisp_t = (1e-6) ** 2 / (6.0 * D300_tab)
    tdisp_f = (1e-6) ** 2 / (6.0 * D300_fig)
    print(f"  Nanoscale disproportionation (l=10 nm, 300 K): [{fmt_time(tdisp_t).strip()}..{fmt_time(tdisp_f).strip()}]")
    print(f"  Mg2IrH7 superionic grain (10 um, 300 K): tau_diff = {fmt_time((1e-3)**2/(math.pi**2*arr_fits['Mg2IrH7_Fm3m'][2])).strip()}")

    # Hansen VCNEB reverse barrier (Fm-3m -> Amm2) & 1D parabolic WKB tunneling (H vs D)
    vc = data["published_refs"]["hansen_2024_VCNEB"]
    dE_rev_at = vc["forward_Amm2_to_Fm3m_meV_at"] - vc["dE_Fm3m_minus_Amm2_Dolui_meV_at"]
    Eb_cell = 18.0 * dE_rev_at / 1000.0
    nu0 = 1e13
    T_1d_vc = Eb_cell / (KB_EV * math.log(nu0 * 86400.0))
    print(f"  Hansen VCNEB Fm-3m->Amm2: dE_rev={dE_rev_at:.2f} meV/at -> 18-atom hop Eb={Eb_cell:.3f} eV "
          f"(tau(300K)={fmt_time(math.exp(Eb_cell/(KB_EV*300))/nu0).strip()}, T_freeze(1d)={T_1d_vc:.1f} K)")
    d_hop_m = 1.61e-10
    for Eb_q in [Eb_cell, 0.56, 0.66]:
        wb_H = math.sqrt(8.0 * Eb_q * EV_J / (M_H_KG * d_hop_m ** 2))
        T0_H = HBAR_EV_S * wb_H / (2.0 * math.pi * KB_EV)
        S_H = math.pi * Eb_q / (HBAR_EV_S * wb_H)
        S_D = S_H * math.sqrt(M_D_KG / M_H_KG)
        ratio_DH = math.exp(2.0 * (S_D - S_H))
        print(f"  1D WKB (Eb={Eb_q:.3f} eV, d=1.61 A): T0(H)={T0_H:.1f} K, tau_q(H)={fmt_time(math.exp(2*S_H)/nu0).strip()}, "
              f"D/H lifetime boost={ratio_DH:.2e}x")
        assert ratio_DH > 1e6

    # ==========================================================================
    # TRACK 3: MATSUBARA MIGDAL-ELIASHBERG, H-VACANCY TOLERANCE & ZP MODEL ESTIMATE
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

    w_e = np.linspace(49.5, 50.5, 51)
    a_e = np.ones_like(w_e) / float(np.trapezoid(2.0 / w_e, w_e))
    tc_e = solve_me_Tc(w_e, a_e, 0.10, w_ref_meV=50.0, wc_meV=1200.0)
    assert abs(tc_e / (50.0 / KB_MEV) - 0.0721) < 0.0005
    print(f"  Allen-Dynes Einstein benchmark (lam=1, mu*=0.10): Tc/wE = {tc_e/(50.0/KB_MEV):.5f} (exact 0.0721)")

    tc_ir_10 = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0)
    tc_ir_13 = solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, wc_meV=1500.0)
    tc_ir_16 = solve_me_Tc(w_ir, a_ir, 0.16, wlog_ir, wc_meV=1500.0)
    tc_is_10 = solve_me_Tc(w_is, a_is, 0.10, wlog_is, wc_meV=1500.0)
    tc_is_13 = solve_me_Tc(w_is, a_is, 0.13, wlog_is, wc_meV=1500.0)
    tc_is_16 = solve_me_Tc(w_is, a_is, 0.16, wlog_is, wc_meV=1500.0)
    mu_rpa_ir = float(brentq(lambda m: solve_me_Tc(w_ir, a_ir, m, wlog_ir, wc_meV=1000.0, fixed_mu_wc=True) - 77.0, 0.1, 0.8, xtol=1e-4))
    mu_rpa_rh = float(brentq(lambda m: solve_me_Tc(w_rh, a_rh, m, wlog_rh, wc_meV=1000.0, fixed_mu_wc=True) - 48.5, 0.1, 0.8, xtol=1e-4))
    print(f"  Mg2IrH6 (harm) : Tc(mu*=0.10/0.13/0.16) = {tc_ir_10:.2f} / {tc_ir_13:.2f} / {tc_ir_16:.2f} K | Sanna 77.0K => mu_RPA={mu_rpa_ir:.4f}")
    print(f"  Mg2IrH6 (SSCHA): Tc(mu*=0.10/0.13/0.16) = {tc_is_10:.2f} / {tc_is_13:.2f} / {tc_is_16:.2f} K")
    assert 117.0 < tc_ir_10 < 121.0 and 88.0 < tc_ir_16 < 92.0

    print("\n--- TRACK 3B: VHS Asymmetry, Sanna Doping Validation & Ding-Shi ZP Model Calibration ---")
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

    mu_sc_ir = float(brentq(lambda m: solve_me_Tc(w_ir, a_ir, m, wlog_ir, wc_meV=1000.0, fixed_mu_wc=True) - 65.9, 0.1, 0.8, xtol=1e-4))
    dn_ir_hole, tc_san_hole = san["dopingplot"]["Ir"][0]
    _, N_hole = ef_and_dos(E_ir, D_ir, dn_ir_hole, 0.0)
    tc_me_hole = solve_me_Tc(w_ir, a_ir, mu_sc_ir, wlog_ir, wc_meV=1000.0, scale_lam=N_hole / N0_ir, fixed_mu_wc=True)
    print(f"  Sanna hole-doping check (dn={dn_ir_hole:.4f}): Sanna SCDFT={tc_san_hole:.2f} K (-{(1-tc_san_hole/65.9)*100:.1f}%) "
          f"vs DOS-ratio ME={tc_me_hole:.2f} K (-{(1-tc_me_hole/65.9)*100:.1f}%) -> DOS-ratio is conservative upper bound!")
    assert tc_me_hole > tc_san_hole + 10.0

    ds = data["published_refs"]["ding_shi_2026_SPIA_Mg2RhH6_0GPa"]
    ret_rh_ds = ds["N_SPIA_st_eV_fu"] / ds["N_static_st_eV_fu"]
    lam_ret_ds = ds["lam_SPIA"] / ds["lam_DFPT"]
    assert abs(ret_rh_ds - lam_ret_ds) < 0.002
    sig_zp = float(brentq(lambda s: ef_and_dos(E_rh, D_rh, 0.0, s)[1] / N0_rh - ret_rh_ds, 0.01, 0.40, xtol=1e-5))
    sig_zp_hi = sig_zp * math.sqrt(wlog_rh / wlog_ir)
    print(f"  Ding & Shi (2026) Mg2RhH6 calibration: N/N0={ret_rh_ds:.4f}, lam/lam0={lam_ret_ds:.4f} => sigma_ZP = {sig_zp*1000:.2f} meV (w_log-scaled Ir: {sig_zp_hi*1000:.2f} meV)")

    # 77 K model crossover width sigma_77K (model-estimate sensitivity check for Reviewer Point 3)
    sig77_harm_10 = float(brentq(lambda s: solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, scale_lam=ef_and_dos(E_ir, D_ir, 0.0, s)[1] / N0_ir) - 77.0, 0.05, 0.20, xtol=1e-4))
    sig77_harm_13 = float(brentq(lambda s: solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, scale_lam=ef_and_dos(E_ir, D_ir, 0.0, s)[1] / N0_ir) - 77.0, 0.05, 0.20, xtol=1e-4))
    sig77_sscha_10 = float(brentq(lambda s: solve_me_Tc(w_is, a_is, 0.10, wlog_is, scale_lam=ef_and_dos(E_ir, D_ir, 0.0, s)[1] / N0_ir) - 77.0, 0.05, 0.20, xtol=1e-4))
    print(f"  77 K crossover width sigma_77K: harm(mu*=0.10)={sig77_harm_10*1000:.2f} meV, SSCHA(mu*=0.10)={sig77_sscha_10*1000:.2f} meV, harm(mu*=0.13)={sig77_harm_13*1000:.2f} meV")
    assert 124.0 < sig77_harm_10 * 1000.0 < 127.0
    assert 129.5 < sig77_sscha_10 * 1000.0 < 133.0

    # Particle-number-conserving chemical potential mu(sigma) robustness check
    sig_zp_nc = float(brentq(lambda s: ef_and_dos_ncons(E_rh, D_rh, 0.0, s)[1] / N0_rh - ret_rh_ds, 0.01, 0.40, xtol=1e-5))
    mu_rh_nc, _ = ef_and_dos_ncons(E_rh, D_rh, 0.0, sig_zp_nc)
    mu_ir_nc, N_ir_nc = ef_and_dos_ncons(E_ir, D_ir, 0.0, sig_zp_nc)
    r_ir_nc = N_ir_nc / N0_ir
    r_ir_fix = ef_and_dos(E_ir, D_ir, 0.0, sig_zp)[1] / N0_ir
    tc10_fix = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0, scale_lam=r_ir_fix)
    tc10_nc = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0, scale_lam=r_ir_nc)
    tc13_nc = solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, wc_meV=1500.0, scale_lam=r_ir_nc)
    tc16_nc = solve_me_Tc(w_ir, a_ir, 0.16, wlog_ir, wc_meV=1500.0, scale_lam=r_ir_nc)
    sc10_nc = solve_me_Tc(w_is, a_is, 0.10, wlog_is, wc_meV=1500.0, scale_lam=r_ir_nc)
    sig77_nc_10 = float(brentq(lambda s: solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, scale_lam=ef_and_dos_ncons(E_ir, D_ir, 0.0, s)[1] / N0_ir) - 77.0, 0.05, 0.20, xtol=1e-4))
    print(f"  Particle-number-conserving mu(sigma) check: sigma_ZP_nc={sig_zp_nc*1000:.2f} meV (mu_Rh={mu_rh_nc*1000:+.2f}, mu_Ir={mu_ir_nc*1000:+.2f} meV)")
    print(f"    Ir N(mu)/N0={r_ir_nc:.4f} (vs fixed-EF {r_ir_fix:.4f}) -> Harm Tc(0.10/0.13/0.16)={tc10_nc:.2f}/{tc13_nc:.2f}/{tc16_nc:.2f} K "
          f"(dTc={tc10_nc-tc10_fix:+.2f} K), SSCHA(0.10)={sc10_nc:.2f} K, sigma_77K_nc={sig77_nc_10*1000:.2f} meV")
    assert abs(sig_zp_nc * 1000.0 - 128.29) < 0.2
    assert abs(tc10_nc - tc10_fix) < 0.3
    assert 119.0 < sig77_nc_10 * 1000.0 < 121.0

    print("\n--- TRACK 3C: Phenomenological ZP VHS Broadening Sensitivity Sweep (delta = 0, Harm & SSCHA) ---")
    print("  sigma(meV) | Rh N/N0 | Ir N/N0 | Harm Tc(0.10/0.13/0.16) | SSCHA Tc(0.10/0.13/0.16) | Sanna RPA (fix/scl)")
    for sig_meV in [0.0, 80.0, 100.0, 120.0, sig_zp * 1000.0, sig_zp_hi * 1000.0, 1.5 * sig_zp * 1000.0]:
        s = sig_meV / 1000.0
        r_rh = ef_and_dos(E_rh, D_rh, 0.0, s)[1] / N0_rh
        r_ir = ef_and_dos(E_ir, D_ir, 0.0, s)[1] / N0_ir
        t10 = solve_me_Tc(w_ir, a_ir, 0.10, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        t13 = solve_me_Tc(w_ir, a_ir, 0.13, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        t16 = solve_me_Tc(w_ir, a_ir, 0.16, wlog_ir, wc_meV=1500.0, scale_lam=r_ir)
        s10 = solve_me_Tc(w_is, a_is, 0.10, wlog_is, wc_meV=1500.0, scale_lam=r_ir)
        s13 = solve_me_Tc(w_is, a_is, 0.13, wlog_is, wc_meV=1500.0, scale_lam=r_ir)
        s16 = solve_me_Tc(w_is, a_is, 0.16, wlog_is, wc_meV=1500.0, scale_lam=r_ir)
        tr_f = solve_me_Tc(w_ir, a_ir, mu_rpa_ir, wlog_ir, wc_meV=1000.0, scale_lam=r_ir, fixed_mu_wc=True)
        tr_s = solve_me_Tc(w_ir, a_ir, mu_rpa_ir * r_ir, wlog_ir, wc_meV=1000.0, scale_lam=r_ir, fixed_mu_wc=True)
        print(f"    {sig_meV:6.1f}   |  {r_rh:.4f} |  {r_ir:.4f} |   {t10:5.2f} / {t13:5.2f} / {t16:5.2f} K |    {s10:5.2f} / {s13:5.2f} / {s16:5.2f} K |  {tr_f:5.2f} / {tr_s:5.2f} K")
        if abs(sig_meV - 120.0) < 0.1:
            assert t10 > 77.0 and s10 > 77.0  # Explicit straddling check above 77 K at 120 meV
        if abs(sig_meV - sig_zp * 1000.0) < 0.1:
            assert t10 < 77.0 and s10 < 77.0 and t13 < 65.0 and t16 < 54.0 and r_ir < 0.70

    print("\n--- TRACK 3D: Maximum H-Vacancy Tolerance delta_max in Mg2IrH_{6-delta} ---")
    for label, mu_v, is_rpa in [("mu*=0.10 (119K)", 0.10, False), ("mu*=0.13 (104K)", 0.13, False),
                                ("mu*=0.16 ( 90K)", 0.16, False), ("Sanna RPA (77K)", mu_rpa_ir, True)]:
        res_d = {}
        for thr in [77.0, 39.0]:
            for tag, s in [("sig0", 0.0), ("sig120", 0.120), ("sigZP", sig_zp)]:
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
        print(f"  {label}: delta_max(>77K) [sig=0: {res_d[(77.0,'sig0')]:.4f}, 120meV: {res_d[(77.0,'sig120')]:.4f}, sigZP: {res_d[(77.0,'sigZP')]:.4f}] | "
              f"delta_max(>39K) [sig=0: {res_d[(39.0,'sig0')]:.4f}, sigZP: {res_d[(39.0,'sigZP')]:.4f}]")
        assert res_d[(77.0, "sigZP")] == 0.0
        if abs(mu_v - 0.10) < 1e-6:
            assert res_d[(77.0, "sig120")] > 0.01  # Confirms nonzero delta_max(>77K) at 120 meV, mu*=0.10

    elapsed = time.time() - t_start
    print(f"\nALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s.")


if __name__ == "__main__":
    main()
