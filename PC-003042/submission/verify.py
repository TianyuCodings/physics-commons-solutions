#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-003042 (revised):
"Pressure-dependent structure selection in compressed metal hydrides"

Uses ONLY Python 3 standard library + numpy + scipy (no network, no external files).
Every input parameter is taken directly from opened published sources cited inline
and listed in SOLUTION.md ## Sources.

Reproduces and asserts:
  1. Pure solid hydrogen & deuterium reference EOS (Loubeyre et al., arXiv:1906.05634
     Ext. Data Fig. 7 Vinet EOS) + QMC+SSCHA quantum phase diagram of solid H and D
     (Monacelli et al., arXiv:2202.05740) + atomic I4_1/amd H volume (Borinaga et al.,
     arXiv:1602.06877 Fig. 1b).
  2. Theorem 1 exact algebraic Volume-Curvature Identity (1000 random trials) and
     Corollary 1 numerical demonstration that a volume crossover P_V* marks a
     stability extremum (d(Delta G)/dP = 0), not a zero crossing (Delta G = 0).
  3. Complete (P, T) Gibbs free energy, shifted Murnaghan EOS fits, Clausius-Clapeyron
     motif shifts, high-T entropic stabilization of I4/mmm-AcH12, AND consistent-
     reference demixing enthalpies Delta H_demix(P) for Ac-H (Semenok et al.,
     arXiv:1802.05676 Tables S3-S7 and lossless Fig. S2), plus forward thermodynamic
     integration to 650 GPa showing AcH16 remains strongly stabilized (refuting
     the withdrawn 450-640 GPa demixing onset).
  4. Consistent-reference Fe-H demixing enthalpies and ZPE-corrected free energies
     (Kvashnin et al., arXiv:1711.11352 Figs. S1-S3, Fig. 2a; Zarifi et al.,
     arXiv:1809.08323 pure-vector Fig. 1), quantitatively accounting for the
     80.9-115.7 GPa stability window and volume-driven demixing of Cmmm-FeH6,
     plus FeH5 epitaxial coherency elasticity and clamping mismatch (Heil et al.,
     arXiv:1804.03572 Table 1; Zarifi L88).
  5. Consistent-reference demixing enthalpies and crystallographic checks for
     layered P6/mmm-LaH16 (Kruglov et al., arXiv:1810.01113 Table S1 & Fig. 1c),
     layered BeH2 across 0-400 GPa (Yu et al., arXiv:1407.2000 Table 1 & Fig. 1),
     and unstable layered PH2/PH3 (Shamp et al., arXiv:1509.05455 L68, L82).
  6. Full multicomponent motif classification audit across all 40 entries of
     La-Zr-H (Shahid et al., arXiv:2603.11590 Supp. Table 3, flagging the La3H8
     200 GPa e_bar/H typo) and all 33 state points of Li2CaH_n (Redington & Zurek,
     arXiv:2405.18544 Table 1).
"""

import math
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, least_squares

# Physical constants (CODATA 2018)
CONV = 160.2176634       # 1 eV = 160.2176634 GPa * A^3
NA = 6.02214076e23       # mol^-1
KB_EV = 8.617333262e-5   # Boltzmann constant [eV/K]


# ==============================================================================
# PART 1: PURE SOLID HYDROGEN & DEUTERIUM REFERENCE EOS + QMC+SSCHA FREE ENERGY
# ==============================================================================
# Source: Loubeyre, Occelli & Dumas (arXiv:1906.05634, Nature 2020, Ext. Data Fig. 7)
# Molecular solid H2 Vinet EOS near 80 K: K0 = 0.191 GPa, K0' = 7.039, V0 = 23.0 cm^3/mol H2
V0_H_MOL = 23.0 / (NA * 1e-24) / 2.0  # 19.096198 A^3 / H atom
K0_H_MOL = 0.191                      # GPa
K0P_H_MOL = 7.039


def vinet_P(V, V0=V0_H_MOL, K0=K0_H_MOL, K0p=K0P_H_MOL):
    X = (V / V0) ** (1.0 / 3.0)
    return 3.0 * K0 * (1.0 - X) * X**(-2) * np.exp(1.5 * (K0p - 1.0) * (1.0 - X))


def V_H_mol(P, V0=V0_H_MOL):
    return brentq(lambda V: vinet_P(V, V0=V0) - P, 1e-3, V0)


def K_T_H_mol(P, V0=V0_H_MOL):
    V = V_H_mol(P, V0=V0)
    dV = 1e-6
    return -V * (vinet_P(V + dV, V0=V0) - vinet_P(V - dV, V0=V0)) / (2.0 * dV)


# Source: Monacelli et al. (arXiv:2202.05740, Nature Physics 2023)
# Verbatim QMC+SSCHA data from H.metaltrans.dat, D.metaltrans.dat,
# QMC_staticpd_H.dat, MetalPD_QMC_H.dat, MetalPD_QMC_D.dat
MONACELLI_TRANS_H = {
    "C2c_Cmca12": (508.53, 32.75),
    "C2c_CsIV":   (579.11,  8.82),
    "Cmca12_CsIV":(604.05, 13.25),
    "CsIV_Cmca4": (540.33, 13.29),
}
MONACELLI_TRANS_D = {
    "C2c_Cmca12": (552.98, 23.84),
    "C2c_CsIV":   (635.09,  8.84),
}

# Columns: P [GPa], dH_static(CsIV-C2c) [meV/H], dG_QMC+SSCHA(CsIV-C2c) [meV/H],
#          dV_q(CsIV-C2c) [A^3/H], dG_q(Cmca12-C2c) [meV/H], dG_q(Cmca4-C2c) [meV/H],
#          dG_env_H [meV/H], dG_env_D [meV/H]
MONACELLI_GRID = np.array([
    [250.0, 158.13, 113.64, -0.1082, 11.31, 40.29,   0.00,  0.00],
    [300.0, 143.31,  90.90, -0.0998,  9.62, 32.97,   0.00,  0.00],
    [350.0, 122.20,  65.87, -0.0714,  7.54, 26.56,   0.00,  0.00],
    [400.0, 101.83,  45.91, -0.0570,  5.27, 20.94,   0.00,  0.00],
    [450.0,  83.18,  29.82, -0.0458,  2.89, 15.68,   0.00,  0.00],
    [500.0,  66.06,  16.64, -0.0380,  0.43, 11.01,   0.00,  0.00],
    [550.0,  49.82,   5.72, -0.0309, -2.03,  6.89,  -2.03,  0.00],
    [600.0,  34.19,  -3.90, -0.0288, -4.43,  3.17,  -4.43, -3.62],
    [650.0,  19.49, -12.07, -0.0234, -6.71, -0.14, -12.07, -7.50],
])


def dG_env_H(P):
    """Lowest pure-H QMC+SSCHA free-energy envelope relative to C2/c-24 [meV/H]."""
    if P <= 250.0:
        return 0.0
    return float(np.interp(P, MONACELLI_GRID[:, 0], MONACELLI_GRID[:, 6]))


def V_H_atomic(P):
    dv_q = float(np.interp(P, MONACELLI_GRID[:, 0], MONACELLI_GRID[:, 3]))
    return V_H_mol(P) + dv_q


# ==============================================================================
# PART 2: THEOREM 1 ALGEBRAIC IDENTITY & COROLLARY 1 (SLOPE VS SIGN)
# ==============================================================================
def verify_theorem_1_and_corollary():
    """Verify exact Volume-Curvature Identity across 1000 random triples (n1 < n2 < n3),
    and Corollary 1: volume crossover P_V* with B_eff > K_T marks a maximum of Delta G_demix."""
    rng = np.random.default_rng(42)
    max_err = 0.0
    for _ in range(1000):
        n1, n2, n3 = np.sort(rng.uniform(0.5, 25.0, size=3))
        if min(n2 - n1, n3 - n2) < 0.1:
            continue
        V1, V2, V3 = rng.uniform(5.0, 80.0, size=3)
        w1 = (n3 - n2) / (n3 - n1)
        w3 = (n2 - n1) / (n3 - n1)
        assert abs(w1 + w3 - 1.0) < 1e-15
        assert abs(w1 * n1 + w3 * n3 - n2) < 1e-14
        dV_direct = w1 * V1 + w3 * V3 - V2
        vH_12 = (V2 - V1) / (n2 - n1)
        vH_23 = (V3 - V2) / (n3 - n2)
        dV_identity = ((n2 - n1) * (n3 - n2) / (n3 - n1)) * (vH_23 - vH_12)
        max_err = max(max_err, abs(dV_direct - dV_identity))
    assert max_err < 1e-13, f"Identity failed: max_err={max_err}"

    # Corollary 1 numerical test: stiff slab (B_eff=800 GPa) vs softer pure H (K_T=500 GPa)
    # crossing at P_V* = 300 GPa with V* = 1.5 A^3/H and baseline Delta G(200) = +50 meV/H.
    P_v = 300.0
    V_star = 1.5
    Beff, Kt = 800.0, 500.0
    dV_fn = lambda p: V_star * (1.0 - (p - P_v) / Kt) - V_star * (1.0 - (p - P_v) / Beff)
    dG_fn = lambda p: 50.0 + quad(dV_fn, 200.0, p)[0] / CONV * 1000.0
    dG_200, dG_300, dG_400 = dG_fn(200.0), dG_fn(P_v), dG_fn(400.0)
    # At P_V*, d(dG)/dP = 0 and d^2(dG)/dP^2 < 0 -> strict stability MAXIMUM, not zero crossing!
    assert dG_300 > dG_200 and dG_300 > dG_400 and dG_300 > 0.0
    # Zero crossing occurs far above P_V*
    P_zero = brentq(dG_fn, P_v, 1000.0)
    assert P_zero > P_v + 150.0
    return max_err, dG_300, P_zero


# ==============================================================================
# PART 3: Ac-H SERIES THERMODYNAMICS & CONSISTENT-REFERENCE DEMIXING (1802.05676)
# ==============================================================================
# Verbatim Table S5 (0-70 GPa), Table S6 (100-240 GPa), Table S7 (150-350 GPa) [eV/f.u.]
P5 = np.array([0, 10, 20, 30, 40, 50, 60, 70], dtype=float)
H_AcH2_fm3m = np.array([-12.591, -9.599, -6.934, -4.491, -2.234, -0.113, 1.893, 3.789])
H_AcH2_p42  = np.array([-12.242, -9.531, -7.103, -4.871, -2.786, -0.816, 1.058, 2.855])
H_AcH2_imma = np.array([-12.188, -9.468, -7.072, -4.889, -2.863, -0.953, 0.857, 2.588])
H_AcH2_p63  = np.array([-11.107, -8.806, -6.696, -4.601, -2.672, -0.821, 0.903, 2.544])
H_AcH3_5    = np.array([-16.443, -13.565, -10.952, -8.521, -6.232, -4.055, -1.973, 0.0285])
H_AcH_5     = np.array([-16.443, -5.711, -3.568, -1.600, 0.212, 1.917, 3.534, 5.078])

P6 = np.array([100, 120, 140, 160, 180, 200, 220, 240], dtype=float)
H_AcH4_6    = np.array([3.529, 6.926, 10.161, 13.264, 16.235, 19.125, 21.927, 24.658])
H_Ac3H10_6  = np.array([13.413, 23.034, 32.205, 41.034, 49.505, 57.692, 65.628, 73.342])
H_AcH5_6    = np.array([2.109, 5.776, 9.273, 12.615, 15.850, 18.975, 22.006, 24.949])
H_AcH8_6    = np.array([-1.777, 2.602, 6.773, 10.760, 14.589, 18.285, 21.866, 25.347])

P7 = np.array([150, 170, 190, 210, 230, 250, 270, 290, 310, 330, 350], dtype=float)
H_AcH8_7    = np.array([8.789, 12.693, 16.453, 20.089, 23.618, 27.053, 30.400, 33.665, 36.857, 39.983, 43.046])
H_AcH10_7   = np.array([7.560, 11.930, 16.141, 20.219, 24.178, 28.028, 31.780, 35.441, 39.070, 42.558, 45.973])
H_AcH12_7   = np.array([6.383, 11.203, 15.836, 20.328, 24.684, 28.919, 33.046, 37.072, 41.006, 44.856, 48.636])
H_AcH16_7   = np.array([3.850,  9.551, 15.044, 20.354, 25.500, 30.500, 35.367, 40.114, 44.753, 49.292, 53.738])

# Verbatim Tables S3 (150 GPa) and S4 (250 GPa) [eV/atom]
T_GRID = np.array([0.0, 300.0, 500.0, 1000.0, 1500.0])
ZPE_150 = {
    "AcH3": 0.1358, "Ac3H10": 0.1375, "AcH5": 0.1388,
    "AcH8": 0.1394, "AcH10": 0.1405, "AcH12": 0.1519, "AcH16": 0.1590,
}
FTH_150 = {
    "AcH3":   np.array([0.0, -0.0297, -0.0738, -0.2248, -0.4107]),
    "Ac3H10": np.array([0.0, -0.0265, -0.0681, -0.2124, -0.3916]),
    "AcH5":   np.array([0.0, -0.0223, -0.0608, -0.1972, -0.3684]),
    "AcH8":   np.array([0.0, -0.0333, -0.0778, -0.2264, -0.4072]),
    "AcH10":  np.array([0.0, -0.0329, -0.0781, -0.2300, -0.4154]),
    "AcH12":  np.array([0.0, -0.0330, -0.0802, -0.2397, -0.4349]),
    "AcH16":  np.array([0.0, -0.0297, -0.0738, -0.2248, -0.4107]),
}
ZPE_250 = {"AcH10": 0.1624, "AcH12": 0.1763, "AcH16": 0.1821}
FTH_250 = {
    "AcH10": np.array([0.0, -0.0248, -0.0643, -0.2035, -0.3776]),
    "AcH12": np.array([0.0, -0.0238, -0.0620, -0.1977, -0.3682]),
    "AcH16": np.array([0.0, -0.0207, -0.0563, -0.1854, -0.3493]),
}

# Consistent-reference convex-hull formation enthalpies Delta H_f [meV/atom]
# extracted directly from lossless PNG panels of Semenok et al. (arXiv:1802.05676 Fig. S2;
# y-axis tick calibration max residual 0.34 meV/at at 150 GPa, 0.27 meV/at at 250 GPa;
# elemental Ac and H endpoints at 0.00 +/- 0.24 meV/at).
ACH_FIGS2_DHF_150 = {
    # (stoichiometry n = H/Ac): dHf [meV/atom]
    "Ac3H10": (10.0 / 3.0, -755.01),
    "AcH4":   (4.0,        -681.02),
    "AcH5":   (5.0,        -603.93),
    "AcH8":   (8.0,        -463.11),
    "AcH10":  (10.0,       -390.97),
    "AcH12":  (12.0,       -338.02),
    "AcH16":  (16.0,       -279.02),
    "AcH18":  (18.0,       -232.95),
}
ACH_FIGS2_DHF_250 = {
    "Ac3H10": (10.0 / 3.0, -736.64),
    "AcH4":   (4.0,        -655.91),
    "AcH5":   (5.0,        -572.48),
    "AcH8":   (8.0,        -493.37),
    "AcH10":  (10.0,       -415.82),
    "AcH12":  (12.0,       -368.83),
    "AcH16":  (16.0,       -320.13),
    "AcH18":  (18.0,       -268.67),
}


def eval_murnaghan(P_q, prm, P_ref=200.0):
    """Closed-form Murnaghan enthalpy H(P), volume V(P), bulk modulus B(P)."""
    Hr, Vr, Br, Bp = prm
    P_q = np.asarray(P_q, dtype=float)
    u = 1.0 + (Bp / Br) * (P_q - P_ref)
    V = Vr * u ** (-1.0 / Bp)
    B = Br + Bp * (P_q - P_ref)
    H = Hr + (Vr * Br / (CONV * (Bp - 1.0))) * (u ** (1.0 - 1.0 / Bp) - 1.0)
    return H, V, B


def fit_murnaghan_H(P_arr, H_arr, P_ref=200.0):
    V_init = float(np.interp(P_ref, P_arr, np.gradient(H_arr, P_arr) * CONV))
    H_init = float(np.interp(P_ref, P_arr, H_arr))
    res = least_squares(
        lambda prm: eval_murnaghan(P_arr, prm, P_ref)[0] - H_arr,
        [H_init, V_init, 600.0, 3.0],
        bounds=([-1e4, 2.0, 100.0, 1.2], [1e4, 200.0, 3000.0, 8.0]),
    )
    rms_mev_fu = float(np.sqrt(np.mean(res.fun ** 2)) * 1000.0)
    return res.x, rms_mev_fu


def verify_AcH_consistent_demixing(prm310, prm4, prm5, prm8, prm10_clean, prm12, prm16):
    """Recover elemental H(Ac) and H(H) on the single Table S6-S7 PBE-PAW energy scale
    via overdetermined regression against lossless Fig. S2, compute consistent-reference
    Delta H_demix at 150 & 250 GPa, and integrate forward to 650 GPa."""
    # Verbatim Table S7 entries at 150 and 250 GPa + smooth Murnaghan S6 entries
    H_150_per_Ac = {
        "Ac3H10": eval_murnaghan([150.0], prm310)[0][0] / 3.0,
        "AcH4":   eval_murnaghan([150.0], prm4)[0][0],
        "AcH5":   eval_murnaghan([150.0], prm5)[0][0],
        "AcH8":   H_AcH8_7[0],
        "AcH10":  H_AcH10_7[0],
        "AcH12":  H_AcH12_7[0],
        "AcH16":  H_AcH16_7[0],
    }
    H_250_S7 = {
        "AcH8":  H_AcH8_7[5],
        "AcH10": H_AcH10_7[5],
        "AcH12": H_AcH12_7[5],
        "AcH16": H_AcH16_7[5],
    }
    H_250_all7 = dict(H_250_S7)
    H_250_all7["Ac3H10"] = eval_murnaghan([250.0], prm310)[0][0] / 3.0
    H_250_all7["AcH4"] = eval_murnaghan([250.0], prm4)[0][0]
    H_250_all7["AcH5"] = eval_murnaghan([250.0], prm5)[0][0]

    def fit_refs(H_dict, dHf_dict):
        # For each phase: H_per_Ac(n) - (n + 1) * dHf(n) = H(Ac) + n * H(H)
        # Weighting in meV/atom minimizes RMS(dHf_reconstructed - dHf_fig):
        # [1/(n+1)] * H(Ac) + [n/(n+1)] * H(H) = H_per_Ac/(n+1) - dHf_eV
        A, b, names = [], [], []
        for nm, Hval in H_dict.items():
            n, dhf_mev = dHf_dict[nm]
            A.append([1.0 / (n + 1.0), n / (n + 1.0)])
            b.append(Hval / (n + 1.0) - dhf_mev * 1e-3)
            names.append(nm)
        A, b = np.array(A), np.array(b)
        sol, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
        H_Ac, H_H = float(sol[0]), float(sol[1])
        res_mev_at = (A @ sol - b) * 1000.0
        rms = float(np.sqrt(np.mean(res_mev_at ** 2)))
        return H_Ac, H_H, rms, float(np.max(np.abs(res_mev_at)))

    HAc_150, HH_150, rms_150, max_150 = fit_refs(H_150_per_Ac, ACH_FIGS2_DHF_150)
    HAc_250, HH_250, rms_250, max_250 = fit_refs(H_250_S7, ACH_FIGS2_DHF_250)
    HAc_250_7, HH_250_7, rms_250_7, _ = fit_refs(H_250_all7, ACH_FIGS2_DHF_250)

    # Consistent-reference Delta H_demix(AcH16 -> AcH_n1 + (16-n1) H) > 0 means AcH16 STABLE
    dH_16_8_150  = (H_AcH8_7[0] + 8.0 * HH_150 - H_AcH16_7[0]) / 17.0 * 1000.0
    dH_16_10_150 = (H_AcH10_7[0] + 6.0 * HH_150 - H_AcH16_7[0]) / 17.0 * 1000.0
    dH_16_8_250  = (H_AcH8_7[5] + 8.0 * HH_250 - H_AcH16_7[5]) / 17.0 * 1000.0
    dH_16_10_250 = (H_AcH10_7[5] + 6.0 * HH_250 - H_AcH16_7[5]) / 17.0 * 1000.0

    # Direct lever-rule check from Fig. S2 dots alone (without Table S7):
    # Delta H_demix(AcH_n2 -> AcH_n1 + (n2-n1) H) = [(n1+1)/(n2+1)]*dHf(n1) - dHf(n2)
    def lever_demix(dHf_dict, nm_hi, nm_lo):
        n2, dh2 = dHf_dict[nm_hi]
        n1, dh1 = dHf_dict[nm_lo]
        return ((n1 + 1.0) / (n2 + 1.0)) * dh1 - dh2

    dH_16_8_150_dir  = lever_demix(ACH_FIGS2_DHF_150, "AcH16", "AcH8")
    dH_16_8_250_dir  = lever_demix(ACH_FIGS2_DHF_250, "AcH16", "AcH8")
    dH_18_16_150_dir = lever_demix(ACH_FIGS2_DHF_150, "AcH18", "AcH16")
    dH_18_16_250_dir = lever_demix(ACH_FIGS2_DHF_250, "AcH18", "AcH16")

    # Cross-pressure self-consistency of pure-H reference: H(H; 250) - H(H; 150) vs Loubeyre Vinet
    dH_H_pbe = HH_250 - HH_150
    dH_H_loub = quad(V_H_mol, 150.0, 250.0)[0] / CONV
    alpha_pbe = dH_H_pbe / dH_H_loub

    # Forward thermodynamic integration of Delta H_demix(AcH16 -> AcH8 + 8H) from 250 GPa to 650 GPa:
    # d(Delta H_demix)/dP = (8 / 17) * [V_H_ref(P) - v_H(8->16)(P)]
    def vH_816(p):
        _, v8, _ = eval_murnaghan([p], prm8)
        _, v16, _ = eval_murnaghan([p], prm16)
        return float((v16[0] - v8[0]) / 8.0)

    def integrate_demix(P_target, scale_H):
        dV_int = quad(lambda p: scale_H * V_H_mol(p) - vH_816(p), 250.0, P_target)[0]
        base = dH_16_8_250 + (8.0 / 17.0) * (dV_int / CONV) * 1000.0
        with_env = base + (8.0 / 17.0) * dG_env_H(P_target)
        return base, with_env

    PV_pbe = brentq(lambda p: vH_816(p) - alpha_pbe * V_H_mol(p), 250.0, 600.0)
    PV_loub = brentq(lambda p: vH_816(p) - V_H_mol(p), 400.0, 700.0)
    dH_max_pbe, _ = integrate_demix(PV_pbe, alpha_pbe)
    dH_max_loub, _ = integrate_demix(PV_loub, 1.0)
    dH_150_check_pbe, _ = integrate_demix(150.0, alpha_pbe)
    dH_650_pbe, dH_650_pbe_env = integrate_demix(650.0, alpha_pbe)
    dH_650_loub, dH_650_loub_env = integrate_demix(650.0, 1.0)

    # Assertions
    assert rms_150 < 0.35 and rms_250 < 0.25
    assert abs(dH_16_8_150 - dH_16_8_150_dir) < 1.0
    assert abs(dH_16_8_250 - dH_16_8_250_dir) < 0.5
    assert abs(dH_150_check_pbe - dH_16_8_150) < 1.0  # EOS integration reproduces 150 GPa anchor!
    assert dH_18_16_150_dir < -10.0 and dH_18_16_250_dir < -10.0  # AcH18 unstable
    assert dH_max_pbe > dH_16_8_250 and dH_max_pbe > dH_650_pbe   # PV_pbe is a stability MAXIMUM
    assert dH_650_pbe_env > 30.0 and dH_650_loub_env > 100.0      # Still strongly stable at 650 GPa!
    return {
        "HAc_150": HAc_150, "HH_150": HH_150, "rms_150": rms_150, "max_150": max_150,
        "HAc_250": HAc_250, "HH_250": HH_250, "rms_250": rms_250, "max_250": max_250,
        "rms_250_7": rms_250_7,
        "dH_16_8_150": dH_16_8_150, "dH_16_10_150": dH_16_10_150,
        "dH_16_8_250": dH_16_8_250, "dH_16_10_250": dH_16_10_250,
        "dH_16_8_150_dir": dH_16_8_150_dir, "dH_16_8_250_dir": dH_16_8_250_dir,
        "dH_18_16_150": dH_18_16_150_dir, "dH_18_16_250": dH_18_16_250_dir,
        "dH_H_pbe": dH_H_pbe, "dH_H_loub": dH_H_loub, "alpha_pbe": alpha_pbe,
        "PV_pbe": PV_pbe, "PV_loub": PV_loub,
        "dH_150_check_pbe": dH_150_check_pbe,
        "dH_max_pbe": dH_max_pbe, "dH_max_loub": dH_max_loub,
        "dH_650_pbe": dH_650_pbe, "dH_650_pbe_env": dH_650_pbe_env,
        "dH_650_loub": dH_650_loub, "dH_650_loub_env": dH_650_loub_env,
        "integrate_fn": integrate_demix,
    }


# ==============================================================================
# PART 4: CONSISTENT-REFERENCE Fe-H FREE ENERGIES & Cmmm-FeH6 RECONCILIATION
# ==============================================================================
def verify_FeH_consistent_and_elastic():
    """Consistent-reference Fe-H demixing enthalpies & ZPE-corrected free energies from
    Kvashnin et al. (arXiv:1711.11352 Figs. S1-S3, Fig. 2a) and Zarifi et al.
    (arXiv:1809.08323 pure-vector Fig. 1), plus FeH5 epitaxial elasticity
    (Heil et al., arXiv:1804.03572 Table 1; Zarifi L88)."""
    # 4A. Kvashnin et al. (arXiv:1711.11352) Supporting Information Figs. S1, S2, S3
    # Extracted from decoded embedded plots (zero-line calibration error <= 0.002 meV/atom):
    # Fig. S2: H(Cmmm-FeH6) - H(C2/m-FeH6) [meV/atom]
    P_s2 = np.array([80., 82., 84., 86., 88., 90.])
    dH_s2 = np.array([+0.931, -1.166, -3.152, -5.249, -7.336, -9.258])
    P_c2m_cmmm = float(np.interp(0.0, dH_s2[::-1], P_s2[::-1]))
    sl_s2 = float(np.polyfit(P_s2, dH_s2, 1)[0])       # meV/(atom*GPa)
    dV_cmmm_c2m = 7.0 * sl_s2 * 1e-3 * CONV            # A^3/f.u. (7 atoms/f.u.)

    # Fig. S3: H(Cmmm-FeH6 + Fe3H13) - H(FeH5) [meV/atom]
    P_s3 = np.array([80., 82., 84., 86., 88., 90.])
    dH_s3 = np.array([-0.681, -0.370, -0.163, +0.072, +0.298, +0.486])
    P_feh5_onset = float(np.interp(0.0, dH_s3, P_s3))
    sl_s3 = float(np.polyfit(P_s3, dH_s3, 1)[0])

    # Fig. S1: H(Cmmm-FeH6) - H(FeH5 + 0.5 H2) [meV/atom] = -Delta H_demix(Cmmm-FeH6)
    P_s1 = np.array([110., 112., 114., 116., 118., 120., 125., 130., 140., 150.])
    Hdiff_s1 = np.array([-0.601, -0.335, -0.121, +0.024, +0.125, +0.228, +0.492, +0.742, +1.381, +1.823])
    dH_demix_s1 = -Hdiff_s1  # positive => Cmmm-FeH6 stable
    P_cmmm_demix = float(np.interp(0.0, Hdiff_s1, P_s1))
    # Piecewise slopes over 110-116 vs 116-150 GPa (smooth downward curvature from faster
    # initial interlayer compression of Cmmm-FeH6; pure H2 P6_3/m->C2/c is at ~105.4 GPa in Fig. 1)
    sl_s1_lo = float(np.polyfit(P_s1[:4], Hdiff_s1[:4], 1)[0])
    sl_s1_hi = float(np.polyfit(P_s1[3:], Hdiff_s1[3:], 1)[0])
    # Since Hdiff_s1 = [H(FeH6) - H(FeH5) - H(H)] / 7, dHdiff/dP = [v_H(5->6) - V_H_pure] / 7
    dV_excess_lo = 7.0 * sl_s1_lo * 1e-3 * CONV  # A^3 / H atom
    dV_excess_hi = 7.0 * sl_s1_hi * 1e-3 * CONV  # A^3 / H atom

    # Fig. 2a (150 GPa convex hull, ~3.4 meV/atom/px): FeH3=-475, Fe3H13=-386, FeH5=-353 meV/at
    dH_demix_FeH5_vs_FeH3 = (4.0 / 6.0) * (-475.0) - (-353.0)

    # 4B. Zarifi et al. (arXiv:1809.08323) pure-vector Fig. 1 (FeHn-ConvexHull.pdf,
    # calibration max residual 0.086 meV/atom). Exact atomic-lever conservation:
    # Delta G_demix(FeH_n2 -> FeH_n1 + (n2-n1)/2 H2) = [(n1+1)/(n2+1)]*dHf(n1) - dHf(n2)
    zarifi_dHf = {
        150: {
            "static": {4: -391.76, 5: -360.96, 6: -308.04, 7: -253.40, 8: -228.76},
            "zpe":    {4: -433.32, 5: -391.76, 6: -334.79, 7: -279.18, 8: -254.93},
        },
        200: {
            "static": {4: -451.40, 5: -409.07, 6: -348.65, 7: -287.65, 8: -260.13},
            "zpe":    {4: -489.71, 5: -437.36, 6: -373.28, 7: -311.70, 8: -285.33},
        },
        300: {
            "static": {4: -544.55, 5: -476.62, 6: -420.62, 7: -358.08, 8: -312.47},
            "zpe":    {4: -546.85, 5: -496.06, 6: -438.71, 7: -375.98, 8: -340.18},
        },
    }

    def z_demix(P, mode, n_hi, n_lo):
        d = zarifi_dHf[P][mode]
        return ((n_lo + 1.0) / (n_hi + 1.0)) * d[n_lo] - d[n_hi]

    def z_xh2_distorted(P, mode, n_hi, n_lo):
        # Shows the artifact if one erroneously reads vertical distance on x_H2 = n/(n+2) plot
        d = zarifi_dHf[P][mode]
        x_lo, x_hi = n_lo / (n_lo + 2.0), n_hi / (n_hi + 2.0)
        tie = d[n_lo] * (1.0 - x_hi) / (1.0 - x_lo)
        return tie - d[n_hi]

    # Cross-check Kvashnin vs Zarifi at 150 GPa:
    # Zarifi L132: Pmma-FeH6 is 0.6 meV/atom below Cmmm-FeH6 at 150 GPa.
    z_pmma_150_stat = z_demix(150, "static", 6, 5)
    z_cmmm_150_implied = z_pmma_150_stat - 0.60
    k_cmmm_150_stat = float(dH_demix_s1[-1])
    assert abs(z_cmmm_150_implied - k_cmmm_150_stat) < 0.20

    # Verify Zarifi text L76: at 300 GPa +ZPE, FeH7 & FeH8 are < 10 meV/atom above C2/c-FeH6+H2 hull
    z_feh7_300_zpe = z_demix(300, "zpe", 7, 6)
    z_feh8_300_zpe = z_demix(300, "zpe", 8, 6)
    assert -10.0 < z_feh7_300_zpe < 0.0 and -10.0 < z_feh8_300_zpe < 0.0

    # Verify stability windows:
    assert 80.0 < P_c2m_cmmm < 82.0 and 84.5 < P_feh5_onset < 86.0 and 115.0 < P_cmmm_demix < 116.5
    assert dH_demix_s1[0] > 0.5 and dH_demix_s1[-1] < -1.5
    assert dV_excess_lo > 0.05 and dV_excess_hi > 0.03
    assert z_demix(150, "zpe", 5, 4) > 25.0 and z_demix(300, "zpe", 5, 4) > 35.0
    assert z_demix(300, "zpe", 6, 5) > 10.0  # 3D C2/c-FeH6 stable at 300 GPa

    # 4C. Epitaxial coherency elasticity & clamping mismatch (Heil 1804.03572 Table 1; Zarifi L88)
    a_FeH3 = 2.33
    V_FeH3 = a_FeH3 ** 3
    a_FeH5, c_FeH5 = 2.39, 11.50
    V_FeH5 = a_FeH5 ** 2 * c_FeH5 / 4.0
    vH_FeH5 = (V_FeH5 - V_FeH3) / 2.0
    vH_mol_150 = V_H_mol(150.0)
    # Unified sign convention: Delta V_demix(FeH5 -> FeH3 + 2H) = V(FeH3) + 2*V_H_mol - V(FeH5) > 0
    dV_demix_150 = (V_FeH3 + 2.0 * vH_mol_150) - V_FeH5

    dz_Fe_slab = 0.20 * c_FeH5
    dz_H_gap = 0.30 * c_FeH5
    eps_par = (a_FeH5 - a_FeH3) / a_FeH3
    eps_perp = (dz_Fe_slab - a_FeH3) / a_FeH3
    r_strain = eps_perp / eps_par
    nu_implied = -r_strain / (2.0 - r_strain)

    coh_mev_fu_600 = V_FeH3 * (3.0 * 600.0 * (1.0 - 2.0 * nu_implied) / (1.0 - nu_implied)) * eps_par**2 / CONV * 1000.0
    coh_mev_fu_750 = V_FeH3 * (3.0 * 750.0 * (1.0 - 2.0 * nu_implied) / (1.0 - nu_implied)) * eps_par**2 / CONV * 1000.0

    a_FeH5_300 = 2.238
    area_ratio_FeH5 = (a_FeH5_300 / a_FeH5) ** 2
    area_ratio_H2 = (V_H_mol(300.0) / vH_mol_150) ** (2.0 / 3.0)
    clamping_mismatch = area_ratio_FeH5 / area_ratio_H2 - 1.0

    V_CoH3 = 2.33 ** 3
    V_CoH5 = 2.40 ** 2 * 11.39 / 4.0
    vH_CoH5 = (V_CoH5 - V_CoH3) / 2.0

    assert dV_demix_150 > 0.0 and abs(nu_implied - 0.200) < 0.002 and clamping_mismatch > 0.05
    return {
        "P_c2m_cmmm": P_c2m_cmmm, "sl_s2": sl_s2, "dV_cmmm_c2m": dV_cmmm_c2m,
        "P_feh5_onset": P_feh5_onset, "sl_s3": sl_s3,
        "P_cmmm_demix": P_cmmm_demix, "dH_s1_110": float(dH_demix_s1[0]),
        "dH_s1_150": k_cmmm_150_stat, "sl_demix_lo": -sl_s1_lo, "sl_demix_hi": -sl_s1_hi,
        "dV_excess_lo": dV_excess_lo, "dV_excess_hi": dV_excess_hi,
        "dH_FeH5_vs_FeH3": dH_demix_FeH5_vs_FeH3,
        "z_demix": z_demix, "z_xh2": z_xh2_distorted,
        "z_cmmm_150_implied": z_cmmm_150_implied,
        "V_FeH3": V_FeH3, "V_FeH5": V_FeH5, "vH_FeH5": vH_FeH5,
        "dV_demix_150": dV_demix_150, "dGdP_demix_fu": dV_demix_150 / CONV * 1000.0,
        "eps_par": eps_par, "eps_perp": eps_perp, "nu_implied": nu_implied,
        "dz_Fe_slab": dz_Fe_slab, "dz_H_gap": dz_H_gap,
        "coh_mev_fu": (coh_mev_fu_600, coh_mev_fu_750),
        "area_comp_FeH5": area_ratio_FeH5 - 1.0, "area_comp_H2": area_ratio_H2 - 1.0,
        "clamping_mismatch": clamping_mismatch, "vH_CoH5": vH_CoH5,
    }


# ==============================================================================
# PART 5: CONSISTENT-REFERENCE La-H, Be-H, AND P-H LAYERED SYSTEMS
# ==============================================================================
def verify_LaH16_and_LaH_series():
    """Crystal geometry & partial molar volumes (Kruglov et al., arXiv:1810.01113
    Table S1) and consistent-reference 150 GPa convex-hull demixing enthalpy (Fig. 1c)."""
    V_LaH2 = math.sqrt(3) / 2.0 * 2.80**2 * 2.72
    V_LaH3 = 2.76 * 10.69 * 2.80 / 4.0
    V_LaH4 = 2.74**2 * 6.03 / 2.0
    V_LaH10_fcc = 5.08**3 / 4.0
    V_LaH10_r3m = math.sqrt(3) / 2.0 * 3.66**2 * 8.53 / 3.0
    V_LaH16 = math.sqrt(3) / 2.0 * 3.68**2 * 3.70

    vH_23 = V_LaH3 - V_LaH2
    vH_34 = V_LaH4 - V_LaH3
    vH_4_10 = (V_LaH10_fcc - V_LaH4) / 6.0
    vH_10_16 = (V_LaH16 - V_LaH10_fcc) / 6.0
    vH_mol_150 = V_H_mol(150.0)

    # Wyckoff reconstruction of P6/mmm-LaH16 (a=3.68, c=3.70 A)
    a, c = 3.68, 3.70
    cell = np.array([[a, 0.0, 0.0], [-0.5 * a, math.sqrt(3) / 2.0 * a, 0.0], [0.0, 0.0, c]])
    x1 = (-0.276) % 1.0
    z2, z3 = 0.245, 0.203
    fH1 = [np.array(f) % 1.0 for f in [(x1,0,0.5),(0,x1,0.5),(-x1,-x1,0.5),(-x1,0,0.5),(0,-x1,0.5),(x1,x1,0.5)]]
    fH2 = [np.array(f) % 1.0 for f in [(0.5,0,z2),(0,0.5,z2),(0.5,0.5,z2),(0.5,0,1-z2),(0,0.5,1-z2),(0.5,0.5,1-z2)]]
    fH3 = [np.array(f) % 1.0 for f in [(1/3,2/3,z3),(2/3,1/3,z3),(1/3,2/3,1-z3),(2/3,1/3,1-z3)]]
    fLa = [np.array([0.0, 0.0, 0.0])]
    assert len(fH1) + len(fH2) + len(fH3) == 16

    def min_dist(A, B, same=False):
        dmin = 1e9
        for i, fa in enumerate(A):
            for j, fb in enumerate(B):
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            if same and i == j and dx == 0 and dy == 0 and dz == 0:
                                continue
                            d = float(np.linalg.norm((fa - fb + np.array([dx, dy, dz])) @ cell))
                            if d < dmin:
                                dmin = d
        return dmin

    d_H1H1 = min_dist(fH1, fH1, True)
    d_H2H3 = min_dist(fH2, fH3, False)
    d_H1H2 = min_dist(fH1, fH2, False)
    d_LaH1 = min_dist(fLa, fH1, False)
    d_LaH2 = min_dist(fLa, fH2, False)
    d_LaH3 = min_dist(fLa, fH3, False)

    # Consistent-reference Fig. 1c (150 GPa convex hull, 3.6 meV/atom/px):
    dHf_LaH10_150 = -417.3  # meV/atom
    dHf_LaH16_150 = -291.7  # meV/atom
    dH_demix_LaH16_150 = (11.0 / 17.0) * dHf_LaH10_150 - dHf_LaH16_150  # +21.68 meV/atom

    assert abs(d_H1H1 - 1.016) < 0.002 and abs(d_H2H3 - 1.074) < 0.002 and abs(d_H1H2 - 1.253) < 0.002
    assert vH_4_10 < vH_10_16 < vH_mol_150
    assert dH_demix_LaH16_150 > 15.0
    return {
        "V": (V_LaH2, V_LaH3, V_LaH4, V_LaH10_fcc, V_LaH10_r3m, V_LaH16),
        "vH": (vH_23, vH_34, vH_4_10, vH_10_16),
        "d_HH": (d_H1H1, d_H2H3, d_H1H2),
        "d_LaH": (d_LaH2, d_LaH1, d_LaH3),
        "dH_demix_150": dH_demix_LaH16_150,
        "dH_demix_150_fu": dH_demix_LaH16_150 * 17.0,
    }


def verify_BeH2_and_PH_series():
    """Consistent-reference demixing enthalpies & volumes for layered BeH2
    (Yu et al., arXiv:1407.2000 Table 1 & lossless Fig. 1) and unstable layered
    PH2/PH3 (Shamp et al., arXiv:1509.05455 verbatim lines 68, 82)."""
    # Yu et al. Table 1 volumes + lossless Fig. 1 Delta H_demix(BeH2 -> Be + H2) = -Delta H_f(BeH2)
    beh2_hull = [
        (0.0,   "Ibam",   None,                                     46.7),
        (50.0,  "P-3m1",  math.sqrt(3)/2.0 * 2.085**2 * 3.104,     107.9),
        (150.0, "R-3m",   math.sqrt(3)/2.0 * 1.886**2 * 8.316/3.0, 143.7),
        (250.0, "Cmcm",   1.796 * 5.503 * 2.840 / 4.0,             160.1),
        (400.0, "P4/nmm", 1.906**2 * 3.240 / 2.0,                  196.5),
    ]
    be_out = []
    for p, sg, v, dhd in beh2_hull:
        v2h = 2.0 * V_H_mol(p) if p > 0 else float("nan")
        diff = (v - v2h) if v is not None else float("nan")
        be_out.append((p, sg, v, v2h, diff, dhd, dhd * 3.0))
    # Monotonic increase in Delta H_demix across 0-400 GPa & monotonic compression across 50-400 GPa
    assert all(be_out[i][5] < be_out[i+1][5] for i in range(4))
    assert all(be_out[i][2] > be_out[i+1][2] for i in range(1, 4))
    assert all(be_out[i][4] > be_out[i+1][4] for i in range(1, 4))

    # Shamp et al. (arXiv:1509.05455 verbatim lines 68, 82):
    # Delta H_demix(PH_n -> P + (n/2) H2) <= 0 (unstable toward phase separation)
    ph_hull = {
        "PH2_upper_bound": [(100, -38.7), (150, -29.4), (200, -31.9)],  # meV/atom
        "PH3":             [(100, -58.0), (150, -45.2), (200, -42.6)],  # meV/atom
    }
    assert all(v < -25.0 for _, v in ph_hull["PH2_upper_bound"])
    assert all(v < -40.0 for _, v in ph_hull["PH3"])
    return be_out, ph_hull


# ==============================================================================
# PART 6: FULL MULTICOMPONENT MOTIF BENCHMARK AUDIT (40 La-Zr-H + 33 Li2CaH_n)
# ==============================================================================
def verify_ternary_benchmarks():
    """Audit ALL 40 entries of Shahid et al. (arXiv:2603.11590 Supp. Table 3)
    and all 33 state points of Redington & Zurek (arXiv:2405.18544 Table 1)."""
    # Full 40 rows of Shahid Supp. Table 3:
    # (formula, n_La, n_Zr, n_H, P_GPa, printed_eb, HDOS_frac, motif)
    lazrh_all40 = [
        ("La3H8",    3, 0,  8, 150, 1.10, 0.07, "ionic"),
        ("La4H17",   4, 0, 17, 150, 0.70, 0.26, "mixed"),
        ("LaH3",     1, 0,  3, 150, 1.00, 0.12, "ionic"),
        ("LaH11",    1, 0, 11, 150, 0.27, 0.35, "clathrate"),
        ("LaH23",    1, 0, 23, 150, 0.13, 0.42, "molecular"),
        ("LaZrH7",   1, 1,  7, 150, 1.00, 0.14, "ionic"),
        ("Zr3H14",   0, 3, 14, 150, 0.85, 0.17, "ionic"),
        ("ZrH",      0, 1,  1, 150, 4.00, 0.02, "ionic"),
        ("ZrH3",     0, 1,  3, 150, 1.33, 0.10, "ionic"),
        ("ZrH14",    0, 1, 14, 150, 0.28, 0.35, "clathrate"),
        ("La3H8",    3, 0,  8, 200, 0.37, 0.07, "ionic"),     # Printed typo 0.37 vs exact 9/8=1.125!
        ("LaH3",     1, 0,  3, 200, 1.00, 0.13, "ionic"),
        ("LaH10",    1, 0, 10, 200, 0.30, 0.41, "clathrate"),
        ("LaH11",    1, 0, 11, 200, 0.27, 0.37, "clathrate"),
        ("LaH23",    1, 0, 23, 200, 0.13, 0.47, "molecular"),
        ("ZrH",      0, 1,  1, 200, 4.00, 0.03, "ionic"),
        ("ZrH3",     0, 1,  3, 200, 1.33, 0.10, "ionic"),
        ("ZrH4",     0, 1,  4, 200, 1.00, 0.18, "ionic"),
        ("ZrH6",     0, 1,  6, 200, 0.66, 0.34, "mixed"),
        ("ZrH14",    0, 1, 14, 200, 0.28, 0.38, "clathrate"),
        ("LaZr2H24", 1, 2, 24, 200, 0.46, 0.40, "clathrate"),
        ("LaH2",     1, 0,  2, 250, 1.50, 0.05, "ionic"),
        ("LaH3",     1, 0,  3, 250, 1.00, 0.13, "ionic"),
        ("LaH4",     1, 0,  4, 250, 0.75, 0.24, "mixed"),
        ("LaH10",    1, 0, 10, 250, 0.30, 0.42, "clathrate"),
        ("LaH11",    1, 0, 11, 250, 0.27, 0.39, "clathrate"),
        ("LaH23",    1, 0, 23, 250, 0.13, 0.50, "molecular"),
        ("ZrH3",     0, 1,  3, 250, 1.33, 0.10, "ionic"),
        ("ZrH6",     0, 1,  6, 250, 0.66, 0.34, "mixed"),
        ("ZrH14",    0, 1, 14, 250, 0.28, 0.42, "clathrate"),
        ("La2ZrH12", 2, 1, 12, 250, 0.83, 0.20, "ionic"),
        ("LaZr2H12", 1, 2, 12, 250, 0.91, 0.13, "ionic"),
        ("LaH2",     1, 0,  2, 300, 1.50, 0.06, "ionic"),
        ("LaH3",     1, 0,  3, 300, 1.00, 0.14, "ionic"),
        ("LaH11",    1, 0, 11, 300, 0.27, 0.40, "clathrate"),
        ("LaH23",    1, 0, 23, 300, 0.13, 0.54, "molecular"),
        ("Zr4H25",   0, 4, 25, 300, 0.64, 0.30, "mixed"),
        ("ZrH3",     0, 1,  3, 300, 1.33, 0.12, "ionic"),
        ("LaZrH18",  1, 1, 18, 300, 0.38, 0.40, "clathrate"),
        ("Zr2H17",   0, 2, 17, 300, 0.47, 0.69, "clathrate"),
    ]
    assert len(lazrh_all40) == 40
    # Compute exact stoichiometric e_bar/H = (3*n_La + 4*n_Zr)/n_H and detect printed typos
    rows = []
    typos = []
    for fm, nLa, nZr, nH, P, pr_eb, hdos, motif in lazrh_all40:
        eb = (3.0 * nLa + 4.0 * nZr) / float(nH)
        if abs(eb - pr_eb) > 0.05:
            typos.append((fm, P, pr_eb, eb))
        rows.append((fm, P, eb, hdos, motif))
    assert len(typos) == 1 and typos[0][0] == "La3H8" and typos[0][1] == 200

    ionic = [r for r in rows if r[4] == "ionic"]
    mixed = [r for r in rows if r[4] == "mixed"]
    clath = [r for r in rows if r[4] == "clathrate"]
    molec = [r for r in rows if r[4] == "molecular"]
    assert (len(ionic), len(mixed), len(clath), len(molec)) == (19, 5, 12, 4)

    # 100% disjoint ordering across all 40 entries in stoichiometric e_bar/H AND independently computed HDOS(ionic < mixed < clath/extended)
    assert min(r[2] for r in ionic) > max(r[2] for r in mixed) > max(r[2] for r in clath) > max(r[2] for r in molec)
    assert max(r[3] for r in ionic) < min(r[3] for r in mixed) < min(r[3] for r in clath)

    # Redington & Zurek (arXiv:2405.18544 Table 1): Li2CaH_n (n=10..20) at 100, 200, 300 GPa
    lica = {
        10: ("mol", "mol", "mol"),
        11: ("mol", "mol", "mol"),
        12: ("mol", "mol", "mol"),
        13: ("mol", "mol", "mol"),
        14: ("mol", "mol", "inc-clath"),
        15: ("mol", "mol", "inc-clath"),
        16: ("mol", "inc-clath", "clath"),
        17: ("mol", "clath", "clath"),
        18: ("mol", "mol", "inc-clath"),
        19: ("mol", "mol", "inc-clath"),
        20: ("mol", "mol", "mol"),
    }
    naive_correct, total_pts = 0, 0
    for n, states in lica.items():
        eb = 4.0 / n
        for st in states:
            total_pts += 1
            if (0.30 <= eb <= 0.47) == (st == "clath"):
                naive_correct += 1
    assert total_pts == 33 and (total_pts - naive_correct) == 15
    return {
        "lazrh_counts": (len(ionic), len(mixed), len(clath), len(molec)),
        "ionic_e": (min(r[2] for r in ionic), max(r[2] for r in ionic)),
        "mixed_e": (min(r[2] for r in mixed), max(r[2] for r in mixed)),
        "clath_e": (min(r[2] for r in clath), max(r[2] for r in clath)),
        "molec_e": (min(r[2] for r in molec), max(r[2] for r in molec)),
        "ionic_hdos": (min(r[3] for r in ionic), max(r[3] for r in ionic)),
        "mixed_hdos": (min(r[3] for r in mixed), max(r[3] for r in mixed)),
        "clath_hdos": (min(r[3] for r in clath), max(r[3] for r in clath)),
        "molec_hdos": (min(r[3] for r in molec), max(r[3] for r in molec)),
        "typos": typos,
        "lica_total": total_pts,
        "lica_naive_errors": total_pts - naive_correct,
    }


def main():
    t0 = time.perf_counter()
    print("=" * 80)
    print("PC-003042 VERIFICATION (REVISED): CONSISTENT-REFERENCE FREE-ENERGY ANALYSIS")
    print("=" * 80)

    # 1. Theorem 1 & Corollary 1
    max_err, dG_max_demo, P_zero_demo = verify_theorem_1_and_corollary()
    print(f"\n[1] Theorem 1 Volume-Curvature Identity (1000 random trials): max_err = {max_err:.2e}")
    print(f"    Corollary 1 slope-vs-sign demo (P_V*=300 GPa): Delta G(300)={dG_max_demo:+.2f} meV/H (MAXIMUM), zero-crossing at P={P_zero_demo:.1f} GPa")

    # 2. Pure solid H & D reference
    V_borinaga_500 = 1.21**2 * 3.08 / 4.0
    print("\n[2] Pure Solid H/D Reference (Loubeyre 1906.05634 Ext. Data Fig. 7; Monacelli 2202.05740; Borinaga 1602.06877)")
    print(f"    V0_H_mol = {V0_H_MOL:.4f} A^3/H | V_mol(150)={V_H_mol(150):.4f}, V_mol(300)={V_H_mol(300):.4f}, V_mol(500)={V_H_mol(500):.4f} A^3/H")
    print(f"    K_T_mol(150)={K_T_H_mol(150):.1f}, K_T_mol(300)={K_T_H_mol(300):.1f}, K_T_mol(500)={K_T_H_mol(500):.1f} GPa")
    print(f"    V_CsIV(500) = {V_H_atomic(500):.4f} A^3/H vs Borinaga I4_1/amd(500) = {V_borinaga_500:.4f} A^3/H")
    dP_pure_elem = MONACELLI_TRANS_D["C2c_CsIV"][0] - MONACELLI_TRANS_H["C2c_CsIV"][0]
    print(f"    Elemental D - H atomization shift (pure H/D ONLY, NOT a hydride shift): {MONACELLI_TRANS_D['C2c_CsIV'][0]:.2f} - {MONACELLI_TRANS_H['C2c_CsIV'][0]:.2f} = +{dP_pure_elem:.2f} GPa")
    assert abs(V_H_mol(150) - 2.0746) < 1e-3 and abs(V_borinaga_500 - 1.1274) < 1e-3 and abs(dP_pure_elem - 55.98) < 0.05

    # 3. Ac-H complete EOS, (P,T) boundaries, AND consistent-reference demixing integration
    P_all8 = np.concatenate([P6, P7])
    H_all8 = np.concatenate([H_AcH8_6, H_AcH8_7])
    idx8 = np.argsort(P_all8)
    P_all8, H_all8 = P_all8[idx8], H_all8[idx8]

    prm4, rms4 = fit_murnaghan_H(P6, H_AcH4_6)
    prm310, rms310 = fit_murnaghan_H(P6, H_Ac3H10_6)
    prm5, rms5 = fit_murnaghan_H(P6, H_AcH5_6)
    prm8, rms8 = fit_murnaghan_H(P_all8, H_all8)
    prm10_all, rms10_all = fit_murnaghan_H(P7, H_AcH10_7)
    prm10_clean, rms10_clean = fit_murnaghan_H(P7[P7 != 310], H_AcH10_7[P7 != 310])
    prm12, rms12 = fit_murnaghan_H(P7, H_AcH12_7)
    prm16, rms16 = fit_murnaghan_H(P7, H_AcH16_7)

    print("\n[3] Ac-H Shifted Murnaghan EOS Fits & (P,T) Phase Boundaries (Semenok 1802.05676 Tables S3-S7)")
    for nm, prm, rms, nat in [
        ("Cmmm-Ac3H10", prm310, rms310, 13),
        ("Cmcm-AcH4", prm4, rms4, 5),
        ("P-1-AcH5", prm5, rms5, 6),
        ("C2/m-AcH8 (S6+S7)", prm8, rms8, 9),
        ("R-3m-AcH10 (all 11)", prm10_all, rms10_all, 11),
        ("R-3m-AcH10 (excl 310)", prm10_clean, rms10_clean, 11),
        ("I4/mmm-AcH12", prm12, rms12, 13),
        ("P-6m2-AcH16 (layered)", prm16, rms16, 17),
    ]:
        print(f"    {nm:22s}: H(200)={prm[0]:7.3f} eV, V(200)={prm[1]:6.3f} A^3, B(200)={prm[2]:6.1f} GPa, B'={prm[3]:.3f} | RMS={rms:5.2f} meV/fu ({rms/nat:.3f} meV/at)")
    assert rms16 < 1.0 and rms8 < 2.5 and rms12 < 2.5

    # Low-P and mid-P static reactions
    H2_best = np.minimum.reduce([H_AcH2_fm3m, H_AcH2_p42, H_AcH2_imma, H_AcH2_p63])
    dH_S5 = (H_AcH_5[1:] + H_AcH3_5[1:] - 2 * H2_best[1:]) / 6.0 * 1000.0
    P_S5_stab = float(np.interp(0.0, dH_S5, P5[1:]))
    dH_B = (2 * H_Ac3H10_6 + H_AcH8_6 - 7 * H_AcH4_6) / 35.0 * 1000.0
    P_B_stat = float(np.interp(0.0, dH_B[::-1], P6[::-1]))
    print(f"    Static benchmarks: AcH2 stable above {P_S5_stab:.1f} GPa; AcH4 decomposes above {P_B_stat:.1f} GPa")
    assert abs(P_S5_stab - 68.9) < 0.2 and abs(P_B_stat - 154.7) < 0.2

    # Reaction S6-C (molecular-bearing AcH5 -> Ac3H10 + AcH8, negative dP*/dT)
    dH_C = (3 * H_Ac3H10_6 + 5 * H_AcH8_6 - 14 * H_AcH5_6) / 84.0 * 1000.0
    dZ_C = (3 * 13 * ZPE_150["Ac3H10"] + 5 * 9 * ZPE_150["AcH8"] - 14 * 6 * ZPE_150["AcH5"]) / 84.0 * 1000.0
    P_C = []
    for iT, T in enumerate(T_GRID):
        dF_C = (3 * 13 * FTH_150["Ac3H10"][iT] + 5 * 9 * FTH_150["AcH8"][iT] - 14 * 6 * FTH_150["AcH5"][iT]) / 84.0 * 1000.0
        dG_C = dH_C + dZ_C + dF_C
        p_star = float(np.interp(0.0, dG_C[::-1], P6[::-1])) if (dG_C[0] > 0 > dG_C[-1]) else np.nan
        P_C.append((T, dF_C, p_star, dG_C[0]))
    cc_slope_S6C = (P_C[2][2] - P_C[0][2]) / 500.0
    print(f"    Reaction S6-C (AcH5): dZPE={dZ_C:+.3f}, dFth(300/500/1000/1500 K)={'/'.join(f'{x[1]:+.3f}' for x in P_C[1:])} meV/at")
    print(f"      P*(0/300/500 K) = {P_C[0][2]:.1f}/{P_C[1][2]:.1f}/{P_C[2][2]:.1f} GPa (unstable >=100 GPa at 1000 K, dG={P_C[3][3]:+.2f} meV/at); dP*/dT = {cc_slope_S6C:+.4f} GPa/K")
    assert abs(P_C[0][2] - 167.3) < 0.2 and abs(P_C[1][2] - 139.2) < 0.2 and abs(P_C[2][2] - 125.9) < 0.2

    # Reaction R1 (3D clathrate AcH10 -> AcH8 + layered AcH16, positive dP*/dT)
    dH_R1_raw = (3 * H_AcH8_7 + H_AcH16_7 - 4 * H_AcH10_7) / 44.0 * 1000.0
    dZ_R1 = (3 * 9 * ZPE_150["AcH8"] + 17 * ZPE_150["AcH16"] - 4 * 11 * ZPE_150["AcH10"]) / 44.0 * 1000.0
    P_R1_eos, P_R1_raw_lit, P_R1_raw_alt = [], [], []
    for iT, T in enumerate(T_GRID):
        dF_lit = (3 * 9 * FTH_150["AcH8"][iT] + 17 * FTH_150["AcH16"][iT] - 4 * 11 * FTH_150["AcH10"][iT]) / 44.0 * 1000.0
        F16_est = FTH_250["AcH16"][iT] - (FTH_250["AcH10"][iT] - FTH_150["AcH10"][iT])
        dF_alt = (3 * 9 * FTH_150["AcH8"][iT] + 17 * F16_est - 4 * 11 * FTH_150["AcH10"][iT]) / 44.0 * 1000.0
        def dG_eos_fn(p):
            h8, _, _ = eval_murnaghan([p], prm8)
            h10, _, _ = eval_murnaghan([p], prm10_clean)
            h16, _, _ = eval_murnaghan([p], prm16)
            return ((3 * h8[0] + h16[0] - 4 * h10[0]) / 44.0 * 1000.0) + dZ_R1 + dF_lit
        P_R1_eos.append(brentq(dG_eos_fn, 120.0, 350.0))
        P_R1_raw_lit.append(float(np.interp(0.0, (dH_R1_raw + dZ_R1 + dF_lit)[::-1], P7[::-1])))
        P_R1_raw_alt.append(float(np.interp(0.0, (dH_R1_raw + dZ_R1 + dF_alt)[::-1], P7[::-1])))
    dF_arr = np.array([(3 * 9 * FTH_150["AcH8"][i] + 17 * FTH_150["AcH16"][i] - 4 * 11 * FTH_150["AcH10"][i]) / 44.0 for i in range(len(T_GRID))])
    dS_R1 = -(dF_arr[3] - dF_arr[1]) / 700.0
    _, v8_230, _ = eval_murnaghan([230.0], prm8)
    _, v10_230, _ = eval_murnaghan([230.0], prm10_clean)
    _, v16_230, _ = eval_murnaghan([230.0], prm16)
    dV_R1_230 = (3 * v8_230[0] + v16_230[0] - 4 * v10_230[0]) / 44.0
    cc_slope_R1 = (dS_R1 * CONV) / dV_R1_230
    mean_slope_R1 = (P_R1_eos[-1] - P_R1_eos[0]) / 1500.0
    print(f"    Reaction R1 (AcH10): dH_stat(150/350 GPa)={dH_R1_raw[0]:+.2f}/{dH_R1_raw[-1]:+.2f}, dZPE={dZ_R1:+.3f} meV/at")
    print(f"      P*_EOS(0/300/500/1000/1500 K) = {'/'.join(f'{x:.1f}' for x in P_R1_eos)} GPa | dP*/dT = {cc_slope_R1:+.4f} GPa/K (300-1000 K, 230 GPa; dS={dS_R1/KB_EV:+.4f} kB/at, dV={dV_R1_230:+.4f} A^3/at; mean 0-1500 K = {mean_slope_R1:+.4f})")
    print(f"      Raw-grid brackets: lit S3 = {'/'.join(f'{x:.1f}' for x in P_R1_raw_lit)} | 250GPa-anchored = {'/'.join(f'{x:.1f}' for x in P_R1_raw_alt)} GPa")
    assert abs(P_R1_eos[0] - 217.6) < 0.2 and abs(cc_slope_R1 - 0.0389) < 0.001

    # Reactions R2 & R3 (high-T entropic island of AcH12)
    dH_R2_150 = (2 * H_AcH10_7[0] + H_AcH16_7[0] - 3 * H_AcH12_7[0]) / 39.0 * 1000.0
    dZ_R2_150 = (2 * 11 * ZPE_150["AcH10"] + 17 * ZPE_150["AcH16"] - 3 * 13 * ZPE_150["AcH12"]) / 39.0 * 1000.0
    dH_R2_250 = (2 * H_AcH10_7[5] + H_AcH16_7[5] - 3 * H_AcH12_7[5]) / 39.0 * 1000.0
    dZ_R2_250 = (2 * 11 * ZPE_250["AcH10"] + 17 * ZPE_250["AcH16"] - 3 * 13 * ZPE_250["AcH12"]) / 39.0 * 1000.0
    dG_R2_150_lit, dG_R2_150_alt, dG_R2_150_soft, dG_R2_250 = [], [], [], []
    for iT in range(len(T_GRID)):
        f16_est = FTH_250["AcH16"][iT] - (FTH_250["AcH10"][iT] - FTH_150["AcH10"][iT])
        dG_R2_150_lit.append(dH_R2_150 + dZ_R2_150 + (2*11*FTH_150["AcH10"][iT] + 17*FTH_150["AcH16"][iT] - 3*13*FTH_150["AcH12"][iT]) / 39.0 * 1000.0)
        dG_R2_150_alt.append(dH_R2_150 + dZ_R2_150 + (2*11*FTH_150["AcH10"][iT] + 17*f16_est - 3*13*FTH_150["AcH12"][iT]) / 39.0 * 1000.0)
        dG_R2_150_soft.append(dH_R2_150 + dZ_R2_150 + (2*11*FTH_150["AcH10"][iT] + 17*FTH_150["AcH10"][iT] - 3*13*FTH_150["AcH12"][iT]) / 39.0 * 1000.0)
        dG_R2_250.append(dH_R2_250 + dZ_R2_250 + (2*11*FTH_250["AcH10"][iT] + 17*FTH_250["AcH16"][iT] - 3*13*FTH_250["AcH12"][iT]) / 39.0 * 1000.0)
    T_R2_lit = float(np.interp(0.0, dG_R2_150_lit, T_GRID))
    T_R2_alt = float(np.interp(0.0, dG_R2_150_alt, T_GRID))
    T_R2_soft = float(np.interp(0.0, dG_R2_150_soft, T_GRID))
    dH_R3_150 = (H_AcH8_7[0] + H_AcH16_7[0] - 2 * H_AcH12_7[0]) / 26.0 * 1000.0
    dZ_R3_150 = (9 * ZPE_150["AcH8"] + 17 * ZPE_150["AcH16"] - 2 * 13 * ZPE_150["AcH12"]) / 26.0 * 1000.0
    dG_R3_150_lit = [dH_R3_150 + dZ_R3_150 + (9*FTH_150["AcH8"][i] + 17*FTH_150["AcH16"][i] - 2*13*FTH_150["AcH12"][i]) / 26.0 * 1000.0 for i in range(len(T_GRID))]
    T_R3_lit = float(np.interp(0.0, dG_R3_150_lit, T_GRID))
    print(f"    Reactions R2/R3 (AcH12): 150 GPa dH_R2={dH_R2_150:+.2f}, dZ_R2={dZ_R2_150:+.2f}, dG_R2(0K)={dG_R2_150_lit[0]:+.2f} meV/at, T_stab={T_R2_lit:.0f} K (bracket {T_R2_alt:.0f}-{T_R2_soft:.0f} K), dG_R2(1500K)={dG_R2_150_lit[-1]:+.2f}")
    print(f"      R3(150 GPa): dG(0K)={dG_R3_150_lit[0]:+.2f}, T_stab={T_R3_lit:.0f} K, dG(1500K)={dG_R3_150_lit[-1]:+.2f} | R2(250 GPa): dG(0/1500K)={dG_R2_250[0]:+.2f}/{dG_R2_250[-1]:+.2f} meV/at")
    assert dG_R2_150_lit[0] < 0 < dG_R2_150_lit[3] and dG_R2_250[-1] < 0

    # Partial molar H volumes & B_eff in AcH_n (in-grid 150-350 GPa)
    for p in [150, 200, 250, 300, 350]:
        _, v8, B8 = eval_murnaghan([p], prm8)
        _, v10, B10 = eval_murnaghan([p], prm10_clean)
        _, v16, B16 = eval_murnaghan([p], prm16)
        vh_810 = (v10[0] - v8[0]) / 2.0
        vh_1016 = (v16[0] - v10[0]) / 6.0
        vh_816 = (v16[0] - v8[0]) / 8.0
        Beff_816 = -vh_816 / (-(v16[0] / B16[0] - v8[0] / B8[0]) / 8.0)
        assert vh_810 > vh_1016  # Theorem 1 concavity across 150-350 GPa
        if p in (150, 200, 300, 350):
            print(f"    AcH_n vol ({p:3d} GPa): vH(8->10)={vh_810:.4f} > vH(10->16)={vh_1016:.4f}, vH(8->16)={vh_816:.4f} vs V_mol={V_H_mol(p):.4f} A^3/H | B_eff(8->16)={Beff_816:.1f} vs K_mol={K_T_H_mol(p):.1f} GPa")

    # Consistent-reference Ac-H demixing enthalpy & Corollary 1 forward integration
    ac_dem = verify_AcH_consistent_demixing(prm310, prm4, prm5, prm8, prm10_clean, prm12, prm16)
    print("\n[4] Ac-H Consistent-Reference Demixing Free Energy (Tables S6-S7 + Lossless Fig. S2)")
    print(f"    150 GPa (7-phase fit, RMS={ac_dem['rms_150']:.3f} meV/at): H(Ac)={ac_dem['HAc_150']:.4f} eV/Ac, H(H)={ac_dem['HH_150']:+.4f} eV/H")
    print(f"      Delta H_demix(AcH16 -> AcH8 + 8H)  = {ac_dem['dH_16_8_150']:+.2f} meV/at ({ac_dem['dH_16_8_150']*17:+.1f} meV/fu) [direct S2: {ac_dem['dH_16_8_150_dir']:+.2f}]")
    print(f"      Delta H_demix(AcH16 -> AcH10 + 6H) = {ac_dem['dH_16_10_150']:+.2f} meV/at ({ac_dem['dH_16_10_150']*17:+.1f} meV/fu)")
    print(f"      Delta H_demix(AcH18 -> AcH16 + H2) = {ac_dem['dH_18_16_150']:+.2f} meV/at (unstable)")
    print(f"    250 GPa (4-phase S7 fit, RMS={ac_dem['rms_250']:.3f} meV/at; 7-phase RMS={ac_dem['rms_250_7']:.3f}): H(Ac)={ac_dem['HAc_250']:.4f} eV/Ac, H(H)={ac_dem['HH_250']:+.4f} eV/H")
    print(f"      Delta H_demix(AcH16 -> AcH8 + 8H)  = {ac_dem['dH_16_8_250']:+.2f} meV/at ({ac_dem['dH_16_8_250']*17:+.1f} meV/fu) [direct S2: {ac_dem['dH_16_8_250_dir']:+.2f}]")
    print(f"      Delta H_demix(AcH16 -> AcH10 + 6H) = {ac_dem['dH_16_10_250']:+.2f} meV/at ({ac_dem['dH_16_10_250']*17:+.1f} meV/fu)")
    print(f"      Delta H_demix(AcH18 -> AcH16 + H2) = {ac_dem['dH_18_16_250']:+.2f} meV/at (unstable)")
    print(f"    Pure-H cross-check: H(H;250)-H(H;150) = {ac_dem['dH_H_pbe']:.4f} eV/H = {ac_dem['alpha_pbe']:.4f} x Loubeyre Vinet integral ({ac_dem['dH_H_loub']:.4f} eV/H)")
    print(f"    Forward integration of Delta H_demix(AcH16 -> AcH8 + 8H) from 250 GPa (refuting 450-640 GPa demixing onset):")
    traj_pbe_base = [f"{p}:{ac_dem['integrate_fn'](p, ac_dem['alpha_pbe'])[0]:+.1f}" for p in (150, 250, 350, 450, 550, 650)]
    traj_pbe_env  = [f"{p}:{ac_dem['integrate_fn'](p, ac_dem['alpha_pbe'])[1]:+.1f}" for p in (150, 250, 350, 450, 550, 650)]
    print(f"      PBE-matched solid-H (scale={ac_dem['alpha_pbe']:.4f}): 150 GPa check={ac_dem['dH_150_check_pbe']:+.2f} meV/at; slope-reversal MAXIMUM at P_V*={ac_dem['PV_pbe']:.1f} GPa (Delta H={ac_dem['dH_max_pbe']:+.2f} meV/at); at 650 GPa = {ac_dem['dH_650_pbe']:+.2f} ({ac_dem['dH_650_pbe_env']:+.2f} +Monacelli env) meV/at")
    print(f"        Trajectory (base C2/c H2, meV/at):     {', '.join(traj_pbe_base)}")
    print(f"        Trajectory (+Monacelli env, meV/at):   {', '.join(traj_pbe_env)}")
    print(f"      Unscaled Loubeyre V_mol (scale=1.0000): slope-reversal MAXIMUM at P_V*={ac_dem['PV_loub']:.1f} GPa (Delta H={ac_dem['dH_max_loub']:+.2f} meV/at); at 650 GPa = {ac_dem['dH_650_loub']:+.2f} ({ac_dem['dH_650_loub_env']:+.2f} +Monacelli env) meV/at")

    # 4. Fe-H consistent-reference free energies, Cmmm-FeH6 reconciliation & elasticity
    fe = verify_FeH_consistent_and_elastic()
    print("\n[5] Fe-H Consistent-Reference Free Energies & Cmmm-FeH6 Reconciliation (Kvashnin 1711.11352; Zarifi 1809.08323; Heil 1804.03572)")
    print(f"    Kvashnin Fig. S2: C2/m -> Cmmm-FeH6 at P* = {fe['P_c2m_cmmm']:.2f} GPa (slope={fe['sl_s2']:+.4f} meV/(at*GPa) => Delta V = {fe['dV_cmmm_c2m']:+.3f} A^3/fu)")
    print(f"    Kvashnin Fig. S3: I4/mmm-FeH5 onset vs Fe3H13+Cmmm-FeH6 at P* = {fe['P_feh5_onset']:.2f} GPa (slope={fe['sl_s3']:+.4f} meV/(at*GPa))")
    print(f"    Kvashnin Fig. S1: Cmmm-FeH6 STABLE up to P_demix = {fe['P_cmmm_demix']:.2f} GPa (Delta H_demix(110)={fe['dH_s1_110']:+.3f}, Delta H_demix(150)={fe['dH_s1_150']:+.3f} meV/at)")
    print(f"      d(Delta H_demix)/dP = {fe['sl_demix_lo']:+.4f} (110-116 GPa => vH(5->6)-V_H_pure={fe['dV_excess_lo']:+.4f} A^3/H) -> {fe['sl_demix_hi']:+.4f} meV/(at*GPa) (116-150 GPa => {fe['dV_excess_hi']:+.4f} A^3/H; faster initial Cmmm compression)")
    print(f"    Kvashnin Fig. 2a (150 GPa): Delta H_demix(FeH5 -> FeH3 + H2) ~ {fe['dH_FeH5_vs_FeH3']:+.1f} meV/at ({fe['dH_FeH5_vs_FeH3']*6:+.0f} meV/fu)")
    print("    Zarifi pure-vector Fig. 1 (exact atomic lever Delta G_demix [meV/atom], static / +ZPE):")
    zd = fe["z_demix"]
    print(f"      150 GPa: FeH5(vs FeH4)={zd(150,'static',5,4):+.2f}/{zd(150,'zpe',5,4):+.2f} | Pmma-FeH6(vs FeH5)={zd(150,'static',6,5):+.2f}/{zd(150,'zpe',6,5):+.2f} [Cmmm implied={fe['z_cmmm_150_implied']:+.2f} vs Kvashnin {fe['dH_s1_150']:+.2f}] | C2/c-FeH7={zd(150,'static',7,5):+.2f}/{zd(150,'zpe',7,5):+.2f} | Pmma-FeH8={zd(150,'static',8,5):+.2f}/{zd(150,'zpe',8,5):+.2f}")
    print(f"      200 GPa: FeH5(vs FeH4)={zd(200,'static',5,4):+.2f}/{zd(200,'zpe',5,4):+.2f} | P2/c-FeH6(vs FeH5)={zd(200,'static',6,5):+.2f}/{zd(200,'zpe',6,5):+.2f} | P1-FeH7={zd(200,'static',7,5):+.2f}/{zd(200,'zpe',7,5):+.2f} | Pmma-FeH8={zd(200,'static',8,5):+.2f}/{zd(200,'zpe',8,5):+.2f}")
    print(f"      300 GPa: FeH5(vs FeH4)={zd(300,'static',5,4):+.2f}/{zd(300,'zpe',5,4):+.2f} | 3D C2/c-FeH6(vs FeH5)={zd(300,'static',6,5):+.2f}/{zd(300,'zpe',6,5):+.2f} | P1-FeH7(vs FeH6)={zd(300,'static',7,6):+.2f}/{zd(300,'zpe',7,6):+.2f} | Ima2-FeH8(vs FeH6)={zd(300,'static',8,6):+.2f}/{zd(300,'zpe',8,6):+.2f}")
    print(f"      (x_H2 plotting-axis audit at 150 GPa static: Pmma-FeH6 apparent={fe['z_xh2'](150,'static',6,5):+.2f} vs true atomic-lever={zd(150,'static',6,5):+.2f} meV/at)")
    print(f"    FeH5 epitaxial elasticity (150 GPa, Heil Table 1; 300 GPa, Zarifi L88):")
    print(f"      vH(FeH3->FeH5)={fe['vH_FeH5']:.4f} vs V_mol={V_H_mol(150):.4f} A^3/H (Delta V_demix={fe['dV_demix_150']:+.4f} A^3/fu, dDeltaG_demix/dP={fe['dGdP_demix_fu']:+.3f} meV/(fu*GPa) = {fe['dGdP_demix_fu']/6.0:+.3f} meV/(at*GPa)); CoH5 control vH={fe['vH_CoH5']:.4f}")
    print(f"      FeH3 slab strain: eps_par={fe['eps_par']*100:+.2f}%, eps_perp={fe['eps_perp']*100:+.2f}% => nu={fe['nu_implied']:.3f}; coherency energy = +{fe['coh_mev_fu'][0]:.1f} to +{fe['coh_mev_fu'][1]:.1f} meV/fu (+{fe['coh_mev_fu'][0]/6:.1f} to +{fe['coh_mev_fu'][1]/6:.1f} meV/at)")
    print(f"      150->300 GPa area compression: FeH5={fe['area_comp_FeH5']*100:.2f}% vs isotropic H2={fe['area_comp_H2']*100:.2f}% (clamping mismatch=+{fe['clamping_mismatch']*100:.2f}%)")

    # 5. La-H, Be-H, P-H consistent-reference checks
    la = verify_LaH16_and_LaH_series()
    print("\n[6] La-H, Be-H, and P-H Consistent-Reference Demixing Enthalpies")
    print(f"    LaH_n (150 GPa, Kruglov 1810.01113 Table S1 & Fig. 1c):")
    print(f"      vH(2->3)={la['vH'][0]:.3f}, vH(3->4)={la['vH'][1]:.3f}, vH(4->10 clath)={la['vH'][2]:.3f}, vH(10->16 layer)={la['vH'][3]:.3f} vs V_mol={V_H_mol(150):.3f} A^3/H")
    print(f"      P6/mmm-LaH16 Wyckoff H-H = {la['d_HH'][0]:.3f}, {la['d_HH'][1]:.3f}, {la['d_HH'][2]:.3f} A | La-H = {la['d_LaH'][0]:.3f}/{la['d_LaH'][1]:.3f}/{la['d_LaH'][2]:.3f} A")
    print(f"      Delta H_demix(P6/mmm-LaH16 -> Fm-3m-LaH10 + 6H, 150 GPa) = {la['dH_demix_150']:+.1f} meV/at ({la['dH_demix_150_fu']:+.0f} meV/fu, stable)")

    be_out, ph_hull = verify_BeH2_and_PH_series()
    print("    BeH2 (0-400 GPa, Yu 1407.2000 Table 1 & lossless Fig. 1):")
    for p, sg, v, v2h, diff, dhd, dhfu in be_out:
        vs = f"V={v:.3f}, V-2V_H={diff:.3f} A^3/Be" if v is not None else "ambient Ibam"
        print(f"      P={p:3.0f} GPa ({sg:6s}): Delta H_demix(BeH2->Be+H2) = {dhd:+6.1f} meV/at ({dhfu:+6.1f} meV/fu) | {vs}")
    print("    P-H (100-200 GPa, Shamp 1509.05455 verbatim L68, L82):")
    print(f"      Layered PH2 vs P+H2: Delta H_demix <= {', '.join(f'{v:+.1f} ({p} GPa)' for p, v in ph_hull['PH2_upper_bound'])} meV/at (unstable)")
    print(f"      PH3 vs P+1.5H2:      Delta H_demix =  {', '.join(f'{v:+.1f} ({p} GPa)' for p, v in ph_hull['PH3'])} meV/at (unstable)")

    # 6. Multicomponent motif audit (all 40 La-Zr-H + 33 Li2CaH_n)
    tb = verify_ternary_benchmarks()
    print("\n[7] Multicomponent Benchmark Audit (All 40 La-Zr-H 2603.11590 + 33 Li2CaH_n 2405.18544)")
    c_io, c_mx, c_cl, c_mo = tb["lazrh_counts"]
    print(f"    La-Zr-H (all 40 entries: {c_io} ionic, {c_mx} mixed, {c_cl} clathrate, {c_mo} molecular):")
    print(f"      Exact e_bar/H: ionic=[{tb['ionic_e'][0]:.3f}, {tb['ionic_e'][1]:.3f}], mixed=[{tb['mixed_e'][0]:.3f}, {tb['mixed_e'][1]:.3f}], clath=[{tb['clath_e'][0]:.3f}, {tb['clath_e'][1]:.3f}], mol=[{tb['molec_e'][0]:.3f}, {tb['molec_e'][1]:.3f}]")
    print(f"      HDOS fraction: ionic=[{tb['ionic_hdos'][0]:.2f}, {tb['ionic_hdos'][1]:.2f}], mixed=[{tb['mixed_hdos'][0]:.2f}, {tb['mixed_hdos'][1]:.2f}], clath=[{tb['clath_hdos'][0]:.2f}, {tb['clath_hdos'][1]:.2f}], mol=[{tb['molec_hdos'][0]:.2f}, {tb['molec_hdos'][1]:.2f}] (ionic/mixed/clath 100% disjoint)")
    t0_fm, t0_P, t0_pr, t0_ex = tb["typos"][0]
    print(f"      Data audit flag: {t0_fm} ({t0_P} GPa) printed e_bar/H={t0_pr:.2f} vs exact stoichiometric {t0_ex:.3f}")
    print(f"    Li2CaH_n ({tb['lica_total']} state points): naive e_bar/H in [0.30, 0.47] makes {tb['lica_naive_errors']}/{tb['lica_total']} errors (45.5%).")

    dt = time.perf_counter() - t0
    print(f"\nALL ASSERTIONS PASSED (EXIT 0) in {dt:.3f} s.")


if __name__ == "__main__":
    main()
