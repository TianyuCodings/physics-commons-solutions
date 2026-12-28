#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-000497 (PC-497):
"Experimental verification of the solid atomic metallic phase of hydrogen"

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network calls).
Reproduces every theorem, numerical bound, statistical test, and cross-calibration table
reported in SOLUTION.md from primary-source data tables (data_tables.json, SHA-256 verified,
with embedded identical fallback for standalone execution).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import sys
import time
import json
import math
import hashlib
import numpy as np
from scipy import optimize, integrate, stats

EXPECTED_DATA_SHA256 = "624901300394aa6dac878f08bdedbb3f5fc8252e955b0c02fec62384be102010"
EMBEDDED_DATA_JSON = '{"ds2017":{"R_raw_5K":[0.8825,0.8573,0.67,0.5213],"alumina_thickness_nm":50.0,"claimed_2pt_tau_fs":[0.59,0.08],"claimed_2pt_wp_eV":[33.2,3.5],"claimed_4pt_tau_fs":[0.598,0.039],"claimed_4pt_wp_eV":[30.1,1.23],"culet_diameter_um":[28.0,30.0],"energies_eV":[0.7958,1.9254,2.324,3.0643],"raman_edge_cm1_Eremets2017_mid":2054.0,"raman_edge_cm1_Eremets2017_step":[1885.0,1910.0],"raman_edge_cm1_claimed":2034.0,"sigma_R_5K":[0.0278,0.0347,0.033,0.026],"source":"Dias & Silvera Science 355, 715 (2017) / arXiv:1610.01634 & 1703.03064; exact digitized coordinates & error bars from Borinaga et al. PRL 120, 057402 (2018) arXiv:1707.00134 fitting.eps","wavelengths_nm":[1550.0,642.6,532.0,405.0]},"hilberer2026_Fig1e":{"BEV_OD1_a10":[[283.0,2.622858],[295.0,2.626615],[303.0,2.547781],[306.0,2.529505],[307.0,2.486962],[313.0,2.481577],[320.0,2.457628],[327.0,2.409191]],"BEV_OD2_a10":[[327.0,2.673336]],"TOR_OD1_a12":[[286.0,2.710483],[307.0,2.444522],[319.0,2.356553],[332.0,2.261789],[346.0,2.121028],[354.0,2.18732],[366.0,2.048517],[382.0,2.013868],[392.0,1.948799],[397.0,1.920227],[408.0,1.868946],[422.0,1.810269],[437.0,1.711264],[446.0,1.660435],[461.0,1.631188],[474.0,1.574866],[487.0,1.565989],[499.0,1.523316],[513.0,1.448238]],"TOR_OD2_a12":[[319.0,2.617616],[332.0,2.574251],[346.0,2.374252],[354.0,2.551327],[366.0,2.482921],[382.0,2.388478],[392.0,2.292327],[397.0,2.28718],[408.0,2.216404],[422.0,2.123485],[437.0,2.035328],[446.0,1.973975],[461.0,1.933591],[474.0,1.870853],[487.0,1.845991],[499.0,1.785241],[513.0,1.710307]],"UV_OD1_a35":[[26.0,5.380095],[34.0,5.318623],[40.0,5.258539],[47.0,5.176677],[58.0,5.053084],[69.0,4.883518],[80.0,4.763649],[88.0,4.640275],[94.0,4.53195],[105.0,4.437023],[112.0,4.345991],[122.0,4.258649],[130.0,4.189758],[127.0,4.115786],[139.0,4.037394],[146.0,3.948527],[150.0,3.895773]],"UV_OD2_a35":[[69.0,5.119762],[80.0,4.956277],[88.0,4.812865],[94.0,4.705899],[105.0,4.612713],[112.0,4.523155],[122.0,4.445487],[130.0,4.378653],[127.0,4.313813],[139.0,4.227747],[146.0,4.137701],[150.0,4.086929]]},"hilberer2026_Fig3c_OD1_rho_E":[[3.65752,5.380095],[3.698832,5.318623],[3.729083,5.258539],[3.763633,5.176677],[3.81643,5.053084],[3.867556,4.883518],[3.917164,4.763649],[3.952363,4.640275],[3.978309,4.53195],[4.024923,4.437023],[4.053981,4.345991],[4.094728,4.258649],[4.126712,4.189758],[4.11478,4.115786],[4.162078,4.037394],[4.189157,3.948527],[4.20447,3.895773],[4.22345,3.709928],[4.242256,3.503895],[4.661034,2.622858],[4.69825,2.626615],[4.722769,2.547781],[4.731905,2.529505],[4.734944,2.486962],[4.753101,2.481577],[4.77413,2.457628],[4.794996,2.409191],[4.670388,2.710483],[4.734944,2.444522],[4.771136,2.356553],[4.809804,2.261789],[4.850845,2.121028],[4.874028,2.18732],[4.90845,2.048517],[4.953712,2.013868],[4.981647,1.948799],[4.995516,1.920227],[5.025801,1.868946],[5.063911,1.810269],[5.104222,1.711264],[5.128158,1.660435],[5.167652,1.631188],[5.201487,1.574866],[5.234971,1.565989],[5.265578,1.523316],[5.300931,1.448238]],"hilberer2026_Fig4a_Eg":{"BEV_Eg_a10":[[284.0,1.985487],[296.0,2.035266],[304.0,1.933156],[307.0,1.996447],[308.0,1.853171],[315.0,1.852411],[321.0,1.90982],[328.0,1.849641]],"UV_Eg_a35":[[26.0,5.033766],[34.0,4.996029],[40.0,4.907587],[47.0,4.835162],[58.0,4.720792],[69.0,4.486677],[80.0,4.347205],[88.0,4.21808],[94.0,4.112309],[105.0,4.006805],[112.0,3.903737],[122.0,3.815016],[130.0,3.74518],[127.0,3.665223],[139.0,3.582057],[146.0,3.520072],[150.0,3.463326]]},"hilberer2026_R2_TOR_307_513":[[307,0.9686,0.973844],[319,0.97593,0.980424],[332,0.973003,0.97753],[346,0.946755,0.953153],[354,0.983319,0.986619],[366,0.990303,0.992011],[382,0.990143,0.992089],[392,0.993175,0.994056],[397,0.970233,0.972438],[408,0.972216,0.973895],[422,0.981746,0.983814],[437,0.982203,0.984783],[446,0.98879,0.990589],[461,0.978686,0.979587],[474,0.979558,0.979797],[487,0.981432,0.981612],[499,0.981603,0.981808],[513,0.977909,0.978359]],"hilberer2026_R2_UV_88_150":[[88,0.999082,0.999316],[94,0.998176,0.999251],[105,0.996725,0.998394],[112,0.997763,0.999104],[122,0.992868,0.99535],[127,0.990884,0.99389],[132,0.996692,0.998228],[139,0.994937,0.996296],[146,0.975731,0.980355],[150,0.975029,0.980164]],"hilberer2026_SuppFig11b_P_rho_E":[[265.0,4.604171,2.987857],[276.0,4.639071,2.868208],[290.0,4.682808,2.787964],[298.0,4.707471,2.749502],[304.0,4.725818,2.683508],[325.0,4.789051,2.556306],[331.0,4.806848,2.457628],[345.0,4.847933,2.384751],[355.0,4.876912,2.302691],[365.0,4.905597,2.231509],[377.0,4.939643,2.164086],[389.0,4.973294,2.099174],[395.0,4.989976,2.01919],[407.0,5.023061,1.951703],[411.0,5.034008,1.901113],[420.0,5.058496,1.85533],[423.0,5.066615,1.81925],[429.0,5.082788,1.806702],[437.0,5.104222,1.764624],[446.0,5.128158,1.752816],[446.0,5.128158,1.752816],[441.0,5.114883,1.765644],[433.0,5.093523,1.785937],[423.0,5.066615,1.825408],[404.0,5.014824,1.950043],[385.0,4.96212,2.166131],[376.0,4.936822,2.182633],[362.0,4.897022,2.274132],[357.0,4.882672,2.291182],[333.0,4.812755,2.460927],[321.0,4.777121,2.558446],[305.0,4.728863,2.650919],[278.0,4.645366,2.805882],[274.0,4.632762,2.84242],[268.0,4.613738,2.890818],[345.0,4.847933,2.994689],[355.0,4.876912,2.825774],[365.0,4.905597,2.672557],[377.0,4.939643,2.593916],[389.0,4.973294,2.532299],[395.0,4.989976,2.466886],[407.0,5.023061,2.399732],[411.0,5.034008,2.349909],[420.0,5.058496,2.288893],[423.0,5.066615,2.238046],[429.0,5.082788,2.216404],[437.0,5.104222,2.159498],[446.0,5.128158,2.126933],[446.0,5.128158,2.126933],[441.0,5.114883,2.148868],[433.0,5.093523,2.180557],[423.0,5.066615,2.236409],[404.0,5.014824,2.387234],[385.0,4.96212,2.580046],[376.0,4.936822,2.597591],[362.0,4.897022,2.734739],[357.0,4.882672,2.725795],[333.0,4.812755,2.893555]],"hilberer2026_direct_OD_BEV_a10":[[220,0.0,-0.09755,-0.01674,-0.0178,-0.01838],[227,0.03446,0.2654,0.09887,0.05198,0.0484],[235,0.02866,0.0974,0.05983,0.02242,0.02058],[243,0.0,0.19199,0.02741,-0.03055,-0.03405],[251,0.01132,0.31262,0.08445,0.01034,0.00778],[259,0.03721,0.53613,0.14126,0.03925,0.0387],[268,0.03734,0.58232,0.16209,0.03404,0.03322],[278,0.02176,0.41966,0.2282,0.0326,0.02956],[284,0.01745,0.30286,0.28899,0.03568,0.03333],[296,0.02263,0.33385,0.26651,0.00078,0.00012],[304,0.03462,0.27163,0.42469,0.06812,0.05653],[307,0.02444,0.39867,0.41144,0.02761,0.01763],[308,0.0461,0.68796,0.50135,0.06545,0.05362],[315,0.02862,0.50581,0.53688,0.06804,0.05301],[321,0.03672,0.43639,0.59245,0.0756,0.05982],[328,0.03568,0.23656,0.73937,0.12683,0.10363]],"hilberer2026_direct_OD_TOR_a12":[[234,0.03029,0.1213,0.04451,0.02373,0.0225],[243,0.0,0.22908,0.08245,0.01462,0.0079],[255,0.08,0.89325,0.31105,0.17528,0.15844],[265,0.12666,0.67889,0.44544,0.25362,0.2283],[276,0.14553,0.56384,0.5391,0.2995,0.2647],[286,0.1299,0.89106,0.62825,0.31999,0.27935],[307,0.14584,1.59374,0.7841,0.33337,0.28779],[319,0.1081,1.42675,0.92584,0.35668,0.29882],[332,0.14123,1.44579,1.23772,0.45247,0.38532],[346,0.19056,1.47264,1.80699,0.59732,0.51526],[354,0.1714,1.38365,1.37926,0.60302,0.52222],[366,0.19553,1.46107,1.60228,0.72795,0.63791],[382,0.19419,1.33279,1.78007,0.78029,0.68069],[392,0.20891,1.49348,2.21884,0.94499,0.82587],[397,0.23089,1.4513,2.18998,1.02343,0.90473],[408,0.24141,1.86994,2.5523,1.15456,1.02385],[422,0.2443,1.5014,3.33743,1.29928,1.14282],[437,0.29804,1.855,3.50774,1.53137,1.34539],[446,0.31061,1.35657,3.69474,1.77621,1.56622],[461,0.31421,1.4761,3.59883,1.98082,1.73766],[474,0.43213,1.49863,3.77676,2.30724,2.04022],[487,0.41339,1.4831,3.62977,2.494,2.16831],[499,0.4835,1.76971,3.95417,2.89988,2.47726],[513,0.62077,1.6198,3.92026,3.74536,2.94517]],"hilberer2026_direct_OD_cols":["P_GPa","A_bg","OD_405nm","OD_532nm","OD_642.6nm","OD_660nm"],"monacelli2023":{"D_Cmca12_vs_C2c":[552.985,-0.07119],"D_CsIV_vs_C2c":[635.092,-0.19186],"FN_nodal_shift_GPa":20.0,"FN_nodal_shift_meV_per_H":3.0,"H_Cmca12_vs_C2c":[508.53,-0.05182],"H_CsIV_vs_C2c":[579.108,-0.19233],"H_CsIV_vs_Cmca12":[604.047,-0.12804],"published_D_III_VI_GPa":[442.0,30.0,452.0,432.0],"published_D_VI_atom_GPa":[640.0,14.0,646.0,683.0],"published_H_III_VI_GPa":[422.0,40.0,404.0],"published_H_VI_atom_GPa":[577.0,10.0,575.0,616.0]},"provenance":{"borinaga2018":"Borinaga et al., Phys. Rev. Lett. 120, 057402 (2018), arXiv:1707.00134","diassilvera2017":"Dias & Silvera, Science 355, 715 (2017), arXiv:1610.01634 & arXiv:1703.03064","eremets2023":"Eremets et al., Nat. Commun. 14, 907 (2023), doi:10.1038/s41467-023-36429-9, PMCID:PMC9938121","hilberer2026":"Hilberer et al., Nat. Commun. 17, 2644 (2026), doi:10.1038/s41467-026-69533-7, Zenodo doi:10.5281/zenodo.18350936","monacelli2023":"Monacelli et al., Nat. Phys. 19, 845 (2023), doi:10.1038/s41567-023-01960-5, arXiv:2202.05740"}}'


def load_verified_data():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(script_dir, "data_tables.json")
    if os.path.isfile(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        src_mode = f"external ({json_path})"
    else:
        data = json.loads(EMBEDDED_DATA_JSON)
        src_mode = "embedded fallback"
    canon = json.dumps(data, sort_keys=True, separators=(",", ":"))
    sha = hashlib.sha256(canon.encode("utf-8")).hexdigest()
    assert sha == EXPECTED_DATA_SHA256, f"Data SHA-256 mismatch: {sha} != {EXPECTED_DATA_SHA256}"
    return data, sha, src_mode


# ==============================================================================
# DIAMOND VINET EOS (Hilberer et al. Nat. Commun. 17, 2644 (2026), Methods)
# ==============================================================================
V0_DIA = 3.4178      # cm^3/mol (IPPS-Ruby2020 / Dewaele 2008 diamond EOS)
K0_DIA = 443.3       # GPa
K0P_DIA = 3.7        # dimensionless
M_CARBON = 12.011    # g/mol
RHO0_DIA = M_CARBON / V0_DIA  # 3.51424893... g/cm^3

# Physical constants (CODATA 2018 exact SI)
HBAR_EVS = 6.582119569e-16   # eV * s
E_CHARGE = 1.602176634e-19   # C
EPS0_SI = 8.8541878128e-12   # F/m
M_ELEC = 9.1093837015e-31    # kg
HC_EVUM = 1.239841984        # eV * um
HC_EVNM = 1239.841984        # eV * nm


def vinet_P_hydro(rho):
    X = (RHO0_DIA / rho) ** (1.0 / 3.0)
    return 3.0 * K0_DIA * (1.0 - X) / (X ** 2) * np.exp(1.5 * (K0P_DIA - 1.0) * (1.0 - X))


def rho_from_Ps(Ps, delta=0.6):
    Pm = Ps * (1.0 + 2.0 * delta) / 3.0
    if Pm <= 0.0:
        return RHO0_DIA
    return optimize.brentq(lambda r: vinet_P_hydro(r) - Pm, RHO0_DIA, 12.0)


def Ps_from_rho(rho, delta=0.6):
    return vinet_P_hydro(rho) * 3.0 / (1.0 + 2.0 * delta)


# Precompute smooth lookup table for Ps -> rho (delta=0.6) accurate to <1e-7 g/cm^3
_P_TAB = np.linspace(0.0, 1400.0, 2801)
_RHO_TAB = np.array([rho_from_Ps(p, 0.6) for p in _P_TAB])


def rho_fast(P):
    return np.interp(P, _P_TAB, _RHO_TAB)


# 48-point Gauss-Legendre nodes on [0, 1]
_GL_T, _GL_W = np.polynomial.legendre.leggauss(48)
_GL_T = 0.5 * (_GL_T + 1.0)
_GL_W = 0.5 * _GL_W


def alpha_pauli_vec(E, Eg_arr, C_cm=5000.0, alpha_max=3500.0):
    """Exact Pauli-blocked indirect absorption coefficient for both Eg >= 0 and Eg < 0."""
    Eg_arr = np.asarray(Eg_arr, dtype=float)
    out = np.zeros_like(Eg_arr)
    m_semi = (Eg_arr >= 0.0) & (E > Eg_arr)
    out[m_semi] = C_cm * (E - Eg_arr[m_semi]) ** 2
    m_met = Eg_arr < 0.0
    if np.any(m_met):
        D = -Eg_arr[m_met]
        S = E + D
        x = np.clip(E / S, 0.0, 1.0)
        out[m_met] = C_cm * (2.0 / np.pi) * (S ** 2) * (np.arcsin(x) + x * np.sqrt(np.maximum(1.0 - x ** 2, 0.0)))
    return np.minimum(out, alpha_max)


def exact_A_w(E, Ps, a_um, Eg_fn, C_cm=5000.0, alpha_max=3500.0, pauli=True, Eg_tab=None):
    """
    Exact two-anvil Timoshenko-Goodier absorbance integral via exact w -> s^3 mapping:
        w(u) = u^3 / (1 + u^2)^(3/2),   u = z/a = w^(1/3) / sqrt(1 - w^(2/3))
        w = w_max * s^3  eliminates the w^(-2/3) endpoint singularity identically.
    When Eg_tab = Eg_fn(_RHO_TAB) is supplied (monotone decreasing in P), w_max and Eg(P)
    are evaluated via O(1) linear interpolation with zero inner brentq overhead (~50x speedup,
    matching direct quad to < 1e-5).
    """
    if Eg_tab is not None:
        Eg0 = float(np.interp(Ps, _P_TAB, Eg_tab))
        Eg_amb = float(Eg_tab[0])
    else:
        Eg0 = float(Eg_fn(rho_fast(Ps)))
        Eg_amb = float(Eg_fn(RHO0_DIA))
    if (not pauli) and (E <= Eg0):
        return 0.0
    if pauli and (Eg0 >= 0.0) and (E <= Eg0):
        return 0.0
    if E >= Eg_amb:
        w_max = 0.999
    elif Eg_tab is not None:
        # Eg_tab is decreasing with P; find P_edge where Eg(P_edge) = E (clamped to <= Ps)
        P_edge = float(np.interp(E, Eg_tab[::-1], _P_TAB[::-1]))
        w_max = max(min(1.0 - P_edge / Ps, 0.999999), 1e-12)
    else:
        w_max = optimize.brentq(lambda w: float(Eg_fn(rho_fast(Ps * (1.0 - w)))) - E, 0.0, 1.0 - 1e-9)
    s = _GL_T
    w = w_max * (s ** 3)
    P_w = Ps * (1.0 - w)
    if Eg_tab is not None:
        Eg_w = np.interp(P_w, _P_TAB, Eg_tab)
    else:
        Eg_w = Eg_fn(rho_fast(P_w))
    if pauli:
        alpha = alpha_pauli_vec(E, Eg_w, C_cm, alpha_max)
    else:
        alpha = np.minimum(C_cm * np.maximum(E - Eg_w, 0.0) ** 2, alpha_max)
    val = np.sum(_GL_W * alpha * (1.0 - (w_max ** (2.0 / 3.0)) * (s ** 2)) ** (-1.5))
    return float((2.0 / np.log(10.0)) * (a_um * 1e-4) * (w_max ** (1.0 / 3.0)) * val)


def invert_E_for_OD(A_target, Ps, a_um, Eg_fn, C_cm=5000.0, alpha_max=3500.0, Eg_tab=None):
    Eg0 = float(np.interp(Ps, _P_TAB, Eg_tab)) if Eg_tab is not None else float(Eg_fn(rho_fast(Ps)))
    lo = max(Eg0 + 1e-5, 1e-4)
    return optimize.brentq(
        lambda E: exact_A_w(E, Ps, a_um, Eg_fn, C_cm, alpha_max, pauli=True, Eg_tab=Eg_tab) - A_target,
        lo,
        lo + 5.0,
        xtol=1e-6,
    )


def tauc_predict(Ps, a_um, Eg_fn, C_cm, alpha_max=3500.0, power=0.5, Eg_tab=None):
    e_lo = invert_E_for_OD(0.25, Ps, a_um, Eg_fn, C_cm, alpha_max, Eg_tab=Eg_tab)
    e_hi = invert_E_for_OD(2.0, Ps, a_um, Eg_fn, C_cm, alpha_max, Eg_tab=Eg_tab)
    Es = np.linspace(e_lo, e_hi, 8)
    y = np.array([exact_A_w(e, Ps, a_um, Eg_fn, C_cm, alpha_max, pauli=True, Eg_tab=Eg_tab) ** power for e in Es])
    c = np.polyfit(Es, y, 1)
    return float(-c[1] / c[0])


# ==============================================================================
# SUITE 1: THEOREM 1 - EXACT TIMOSHENKO-GOODIER (E - Eg)^(7/3) LAW & TAUC BIAS
# ==============================================================================
def run_suite_1(data):
    print("\n" + "=" * 78)
    print("SUITE 1: THEOREM 1 - TIMOSHENKO-GOODIER (E - Eg)^(7/3) LAW & TAUC BIAS AUDIT")
    print("=" * 78)

    # Hilberer et al. (2026) linear-in-rho model: Eg(rho) = 5.47 - 2.896854233962333*(rho - 3.517)
    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)

    # 1a. Verify exact s-substituted Gauss-Legendre integral against direct scipy.integrate.quad over z in [0, inf)
    max_rel_quad = 0.0
    for Ps, a_um, dE in [(100.0, 35.0, 0.5), (300.0, 10.0, 0.6), (495.0, 12.0, 0.5)]:
        Eg0 = Eg_H26(rho_from_Ps(Ps))
        E = Eg0 + dE
        A_fast = exact_A_w(E, Ps, a_um, Eg_H26, 5000.0, 3500.0, pauli=False)

        def integrand_z(z_um):
            sig = Ps * (1.0 - (z_um / math.sqrt(a_um ** 2 + z_um ** 2)) ** 3)
            eg = Eg_H26(rho_from_Ps(sig))
            if E <= eg:
                return 0.0
            return min(5000.0 * (E - eg) ** 2, 3500.0) * 1e-4

        # Exact upper cutoff z_max where Eg(sigma_z) = E
        w_max = optimize.brentq(lambda w: Eg_H26(rho_from_Ps(Ps * (1.0 - w))) - E, 0.0, 0.999999)
        z_max = a_um * (w_max ** (1.0 / 3.0)) / math.sqrt(1.0 - w_max ** (2.0 / 3.0))
        A_quad, _ = integrate.quad(integrand_z, 0.0, z_max, epsabs=1e-10, epsrel=1e-10, limit=200)
        A_quad *= 2.0 / math.log(10.0)
        rel = abs(A_fast - A_quad) / A_quad
        max_rel_quad = max(max_rel_quad, rel)
        print(f"  [Quadrature check] Ps={Ps:5.1f} GPa, a={a_um:4.1f} um, dE={dE:.2f} eV: "
              f"A_sGL={A_fast:.6f}, A_quad={A_quad:.6f}, rel_err={rel:.2e}")
    assert max_rel_quad < 1e-4, f"Quadrature check failed: {max_rel_quad}"

    # 1b. Exact rational prefactors 9/7 and 7/27 + 2-term asymptotic accuracy across 80-550 GPa
    i1, _ = integrate.quad(lambda u: (1.0 - u ** 3) ** 2, 0.0, 1.0)
    pref1 = 2.0 * i1
    assert abs(pref1 - 9.0 / 7.0) < 1e-14
    i2_num, _ = integrate.quad(lambda y: 0.5 * (1.0 - y) ** 2, 0.0, 1.0)
    pref2_ratio = i2_num / (pref1 / 2.0)
    assert abs(pref2_ratio - 7.0 / 27.0) < 1e-14
    print(f"  [Exact prefactors] 2*int_0^1 (1-u^3)^2 du = {pref1:.12f} (9/7={9/7:.12f}); "
          f"2nd/1st ratio = {pref2_ratio:.12f} (7/27={7/27:.12f})")

    max_asymp_err_030 = 0.0
    max_asymp_err_hiP = 0.0
    for Ps, a_um in [(80.0, 35.0), (150.0, 35.0), (300.0, 10.0), (495.0, 12.0), (550.0, 12.0)]:
        Eg0 = Eg_H26(rho_from_Ps(Ps))
        h = 0.05
        dEg_dPs = abs((Eg_H26(rho_from_Ps(Ps + h)) - Eg_H26(rho_from_Ps(Ps - h))) / (2.0 * h))
        gamma1 = Ps * dEg_dPs
        for dE in (0.30, 0.45):
            E = Eg0 + dE
            A_ex = exact_A_w(E, Ps, a_um, Eg_H26, 5000.0, 1e9, pauli=False)
            A_as = (9.0 / (7.0 * math.log(10.0))) * 5000.0 * (a_um * 1e-4) * (dE ** (7.0 / 3.0)) / (gamma1 ** (1.0 / 3.0)) * (
                1.0 + (7.0 / 27.0) * ((dE / gamma1) ** (2.0 / 3.0))
            )
            rel = abs(A_as - A_ex) / A_ex
            if abs(dE - 0.30) < 1e-9:
                max_asymp_err_030 = max(max_asymp_err_030, rel)
            elif Ps >= 150.0:
                max_asymp_err_hiP = max(max_asymp_err_hiP, rel)
            print(f"  [2-term asymp] Ps={Ps:5.1f} GPa, dE={dE:.2f} eV (dE/g1={dE/gamma1:.3f}): "
                  f"A_exact={A_ex:.5f}, A_asymp2={A_as:.5f}, rel_err={100*rel:.2f}%")
    assert max_asymp_err_030 < 0.025, f"2-term asymptotic error (dE=0.30) exceeded 2.5%: {max_asymp_err_030}"
    assert max_asymp_err_hiP < 0.020, f"2-term asymptotic error (dE=0.45, P>=150) exceeded 2.0%: {max_asymp_err_hiP}"

    # 1c. Systematic positive linear-Tauc (A^1/2) bias vs A^(3/7) estimator
    # Note: for C=5000 cm^-1 eV^-2, alpha_max=3500 cm^-1 saturates at dE_sat = sqrt(3500/5000) = 0.837 eV.
    # Over the unsaturated edge A in [0.10, 1.0] (dE_hi <= 0.71 eV < 0.837 eV for all culets),
    # and over unsaturated A in [0.25, 2.0], A^(1/2) is strictly convex -> positive bias, cut 3-8x by A^(3/7).
    for tag, alo, ahi, amax in [
        ("alpha_max=3500, unsaturated A in [0.10, 1.0]", 0.10, 1.0, 3500.0),
        ("unsaturated A in [0.25, 2.0]", 0.25, 2.0, 1e9),
    ]:
        print(f"  [Tauc bias audit: {tag}]")
        tauc_biases, p73_biases = [], []
        for Ps, a_um in [(47.0, 35.0), (150.0, 35.0), (283.0, 10.0), (327.0, 10.0), (495.0, 12.0)]:
            Eg_true = Eg_H26(rho_from_Ps(Ps))
            elo = invert_E_for_OD(alo, Ps, a_um, Eg_H26, 5000.0, amax)
            ehi = invert_E_for_OD(ahi, Ps, a_um, Eg_H26, 5000.0, amax)
            Es = np.linspace(elo, ehi, 8)
            As = np.array([exact_A_w(e, Ps, a_um, Eg_H26, 5000.0, amax, pauli=False) for e in Es])
            c2 = np.polyfit(Es, As ** 0.5, 1)
            c7 = np.polyfit(Es, As ** (3.0 / 7.0), 1)
            b_t = float(-c2[1] / c2[0] - Eg_true)
            b_73 = float(-c7[1] / c7[0] - Eg_true)
            tauc_biases.append(b_t)
            p73_biases.append(b_73)
            print(f"    Ps={Ps:5.1f} GPa (a={a_um:4.1f} um, dE_hi={ehi-Eg_true:.3f} eV): "
                  f"A^(1/2) bias={b_t:+.4f} eV | A^(3/7) bias={b_73:+.4f} eV | ratio={b_t/b_73:.1f}x")
        assert all(bt > 0.035 for bt in tauc_biases)
        assert all(0.0 < b73 < bt / 2.9 for bt, b73 in zip(tauc_biases, p73_biases))

    # 1d. Empirical R^2 test on all 28 Hilberer raw spectra (10 UV + 18 Toroidal)
    uv_r2 = data["hilberer2026_R2_UV_88_150"]
    tor_r2 = data["hilberer2026_R2_TOR_307_513"]
    wins_uv = sum(1 for _, r2_2, r2_73 in uv_r2 if r2_73 > r2_2)
    wins_tor = sum(1 for _, r2_2, r2_73 in tor_r2 if r2_73 > r2_2)
    tot_wins = wins_uv + wins_tor
    tot_n = len(uv_r2) + len(tor_r2)
    p_binom = 2.0 ** (-tot_n)
    mean_dr2_uv = float(np.mean([r2_73 - r2_2 for _, r2_2, r2_73 in uv_r2]))
    mean_dr2_tor = float(np.mean([r2_73 - r2_2 for _, r2_2, r2_73 in tor_r2]))
    print(f"  [Empirical R^2 audit] UV (88-150 GPa): {wins_uv}/{len(uv_r2)} wins (mean dR^2={mean_dr2_uv:+.6f}); "
          f"TOR (307-513 GPa): {wins_tor}/{len(tor_r2)} wins (mean dR^2={mean_dr2_tor:+.6f}); "
          f"TOTAL = {tot_wins}/{tot_n}, exact binomial p = {p_binom:.3e}")
    assert tot_wins == 28 and tot_n == 28


# ==============================================================================
# SUITE 2: THEOREM 2 - FULL-DATASET CURVATURE AUDIT & JOINT N=99 INVERSION
# ==============================================================================
def run_suite_2(data):
    print("\n" + "=" * 78)
    print("SUITE 2: THEOREM 2 - FULL-DATASET CURVATURE AUDIT & JOINT N=99 INVERSION")
    print("=" * 78)

    fig4a = data["hilberer2026_Fig4a_Eg"]
    fig1e = data["hilberer2026_Fig1e"]
    fig3c = np.array(data["hilberer2026_Fig3c_OD1_rho_E"])
    sf11b = np.array(data["hilberer2026_SuppFig11b_P_rho_E"])

    # 2a. Reproduce Hilberer's linear-in-rho fit anchored at Eg(rho0)=5.47 eV on N=25 Fig4a Eg points (P <= 328 GPa)
    eg_pts = np.array(fig4a["UV_Eg_a35"] + fig4a["BEV_Eg_a10"])
    P_eg, E_eg = eg_pts[:, 0], eg_pts[:, 1]
    assert len(P_eg) == 25 and np.max(P_eg) < 330.0
    print(f"  [Hilberer N=25 Fig4a linear-in-rho fit (P <= {np.max(P_eg):.1f} GPa, anchored at Eg(rho0)=5.47 eV) & delta-invariance]")
    Pclose_by_delta = {}
    for d in [0.50, 0.55, 0.60, 0.65, 0.70]:
        rhos = np.array([rho_from_Ps(p, d) for p in P_eg])
        dx = rhos - RHO0_DIA
        s_anc = float(np.dot(dx, 5.47 - E_eg) / np.dot(dx, dx))
        rho_c = RHO0_DIA + 5.47 / s_anc
        Pc = Ps_from_rho(rho_c, d)
        c_lin = np.polyfit(rhos, E_eg, 1)
        Pc_unc = Ps_from_rho(-c_lin[1] / c_lin[0], d)
        Pclose_by_delta[d] = Pc
        print(f"    delta={d:.2f}: anchored slope=-{s_anc:.4f} eV/(g/cm^3), P_close(anchored)={Pc:.2f} GPa "
              f"(unconstrained={Pc_unc:.2f} GPa)")
    assert 550.0 < Pclose_by_delta[0.50] < 553.0 and 559.5 < Pclose_by_delta[0.70] < 563.0

    # 2b. Nested linear-vs-quadratic F-tests across ALL high-pressure datasets (up to 513 GPa)
    def ftest_quad(x, y):
        n = len(x)
        c1 = np.polyfit(x, y, 1)
        c2 = np.polyfit(x, y, 2)
        rss1 = float(np.sum((y - np.polyval(c1, x)) ** 2))
        rss2 = float(np.sum((y - np.polyval(c2, x)) ** 2))
        df2 = n - 3
        F = ((rss1 - rss2) / 1.0) / (rss2 / df2)
        pval = float(stats.f.sf(F, 1, df2))
        return n, math.sqrt(rss1 / n), math.sqrt(rss2 / n), F, pval, c1, c2

    # Fig3c OD=1 (N=46)
    n3c, r1_3c, r2_3c, F_3c, p_3c, c1_3c, c2_3c = ftest_quad(fig3c[:, 0], fig3c[:, 1])
    print(f"  [Curvature F-test] Fig3c OD=1 (N={n3c}): RMSE {r1_3c:.4f} -> {r2_3c:.4f} eV, "
          f"F(1,{n3c-3})={F_3c:.2f}, p={p_3c:.2e}, quad_coeff={c2_3c[0]:+.4f}")
    assert n3c == 46 and F_3c > 90.0 and c2_3c[0] > 0.0

    # Fig1e OD=1 (N=44) and OD=2 (N=30)
    od1_all = np.array(fig1e["UV_OD1_a35"] + fig1e["BEV_OD1_a10"] + fig1e["TOR_OD1_a12"])
    od2_all = np.array(fig1e["UV_OD2_a35"] + fig1e["BEV_OD2_a10"] + fig1e["TOR_OD2_a12"])
    rho_od1 = np.array([rho_from_Ps(p, 0.6) for p in od1_all[:, 0]])
    rho_od2 = np.array([rho_from_Ps(p, 0.6) for p in od2_all[:, 0]])
    n1e1, r1_1, r2_1, F_1, p_1, _, c2_1 = ftest_quad(rho_od1, od1_all[:, 1])
    n1e2, r1_2, r2_2, F_2, p_2, _, c2_2 = ftest_quad(rho_od2, od2_all[:, 1])
    print(f"  [Curvature F-test] Fig1e OD=1 (N={n1e1}): RMSE {r1_1:.4f} -> {r2_1:.4f} eV, "
          f"F(1,{n1e1-3})={F_1:.2f}, p={p_1:.2e}, quad_coeff={c2_1[0]:+.4f}")
    print(f"  [Curvature F-test] Fig1e OD=2 (N={n1e2}): RMSE {r1_2:.4f} -> {r2_2:.4f} eV, "
          f"F(1,{n1e2-3})={F_2:.2f}, p={p_2:.2e}, quad_coeff={c2_2[0]:+.4f}")
    assert n1e1 == 44 and F_1 > 100.0 and n1e2 == 30 and F_2 > 80.0

    # Robustness of Fig1e OD=1 curvature across ALL constant delta in [0.3, 1.0]
    min_F_delta = min(
        ftest_quad(np.array([rho_from_Ps(p, d) for p in od1_all[:, 0]]), od1_all[:, 1])[3]
        for d in np.linspace(0.3, 1.0, 15)
    )
    print(f"  [Delta-robustness] min F(1,41) for Fig1e OD=1 across delta in [0.3, 1.0]: F_min = {min_F_delta:.2f}")
    assert min_F_delta > 70.0

    # Culet-corrected Eg(rho) from Fig1e OD=1 (N=44) using exact Timoshenko-Goodier offset
    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)
    a_list_od1 = [35.0] * len(fig1e["UV_OD1_a35"]) + [10.0] * len(fig1e["BEV_OD1_a10"]) + [12.0] * len(fig1e["TOR_OD1_a12"])
    eg_corr = []
    for (p, e_obs), a_um in zip(od1_all, a_list_od1):
        dE_off = invert_E_for_OD(1.0, p, a_um, Eg_H26, 5000.0, 3500.0) - Eg_H26(rho_from_Ps(p, 0.6))
        eg_corr.append(e_obs - dE_off)
    eg_corr = np.array(eg_corr)
    n_cc, r1_cc, r2_cc, F_cc, p_cc, _, c2_cc = ftest_quad(rho_od1, eg_corr)
    # Closure root of quadratic culet-corrected Eg(rho)
    roots_cc = np.roots(c2_cc)
    rho_c_cc = float(min(r.real for r in roots_cc if abs(r.imag) < 1e-8 and r.real > RHO0_DIA))
    P_c_cc = Ps_from_rho(rho_c_cc, 0.6)
    print(f"  [Culet-corrected Eg(rho), N={n_cc}] RMSE {r1_cc:.4f} -> {r2_cc:.4f} eV, "
          f"F(1,{n_cc-3})={F_cc:.2f}, p={p_cc:.2e}, quad P_close={P_c_cc:.1f} GPa")
    assert F_cc > 65.0 and 660.0 < P_c_cc < 705.0

    # Sub-run local slopes dE_OD1/drho + independent SuppFig11b reversing run
    for lbl, pts in [
        ("UV beveled (26-150 GPa)", np.array(fig1e["UV_OD1_a35"])),
        ("VIS beveled (283-327 GPa)", np.array(fig1e["BEV_OD1_a10"])),
        ("VIS toroidal (286-513 GPa)", np.array(fig1e["TOR_OD1_a12"])),
    ]:
        rhos = np.array([rho_from_Ps(p, 0.6) for p in pts[:, 0]])
        sl = np.polyfit(rhos, pts[:, 1], 1)[0]
        print(f"  [Sub-run slope dE_OD1/drho] {lbl:28s}: {sl:.3f} eV/(g/cm^3) (N={len(pts)})")
    sl_11b = np.polyfit(sf11b[:, 1], sf11b[:, 2], 1)[0]
    print(f"  [Sub-run slope dE_OD1/drho] {'SuppFig11b indep. (265-446)':28s}: {sl_11b:.3f} eV/(g/cm^3) (N={len(sf11b)})")
    assert -2.1 < sl_11b < -1.8

    # Strain-variable RMSE comparison on Fig1e OD=1 and OD=2 (2-parameter linear fits)
    print("  [Strain-variable 2-parameter linear RMSE comparison]")
    for vname, vfn in [
        ("Density rho", lambda r: r - RHO0_DIA),
        ("Hencky strain ln(rho/rho0)", lambda r: np.log(r / RHO0_DIA)),
        ("Linear lattice strain 1-(r0/r)^(1/3)", lambda r: 1.0 - (RHO0_DIA / r) ** (1.0 / 3.0)),
        ("Volumetric strain 1-rho0/rho", lambda r: 1.0 - RHO0_DIA / r),
    ]:
        x1 = vfn(rho_od1)
        x2 = vfn(rho_od2)
        rmse1 = float(np.sqrt(np.mean((od1_all[:, 1] - np.polyval(np.polyfit(x1, od1_all[:, 1], 1), x1)) ** 2)))
        rmse2 = float(np.sqrt(np.mean((od2_all[:, 1] - np.polyval(np.polyfit(x2, od2_all[:, 1], 1), x2)) ** 2)))
        print(f"    {vname:38s}: OD=1 RMSE={rmse1:.4f} eV | OD=2 RMSE={rmse2:.4f} eV")

    # 2c. Full Joint N=99 Exact Timoshenko-Goodier Depth-Integral Inversion
    data_99 = []
    for p, e in fig4a["UV_Eg_a35"]:  data_99.append((p, e, "Eg", 35.0))
    for p, e in fig4a["BEV_Eg_a10"]: data_99.append((p, e, "Eg", 10.0))
    for p, e in fig1e["UV_OD1_a35"]: data_99.append((p, e, "OD1", 35.0))
    for p, e in fig1e["UV_OD2_a35"]: data_99.append((p, e, "OD2", 35.0))
    for p, e in fig1e["BEV_OD1_a10"]: data_99.append((p, e, "OD1", 10.0))
    for p, e in fig1e["BEV_OD2_a10"]: data_99.append((p, e, "OD2", 10.0))
    for p, e in fig1e["TOR_OD1_a12"]: data_99.append((p, e, "OD1", 12.0))
    for p, e in fig1e["TOR_OD2_a12"]: data_99.append((p, e, "OD2", 12.0))
    assert len(data_99) == 99

    models = [
        ("M1: Linear rho",            lambda r, p: 5.47 - p[0] * (r - RHO0_DIA),                       [2.9, 5000.0]),
        ("M2: Hencky ln(rho/rho0)",   lambda r, p: 5.47 - p[0] * np.log(r / RHO0_DIA),                 [12.5, 5000.0]),
        ("M3: Linear strain",         lambda r, p: 5.47 - p[0] * (1.0 - (RHO0_DIA / r) ** (1.0 / 3.0)),[38.0, 5000.0]),
        ("M4: Volumetric strain",     lambda r, p: 5.47 - p[0] * (1.0 - RHO0_DIA / r),                 [15.5, 5000.0]),
        ("M5: Quadratic rho",         lambda r, p: 5.47 - p[0] * (r - RHO0_DIA) + p[2] * (r - RHO0_DIA) ** 2, [3.3, 5000.0, 0.3]),
    ]

    fitted_models = {}
    for mode in ["FREE_C", "FIXED_C5000"]:
        print(f"  [Joint N=99 Exact-Integral Inversion: {mode}]")
        fitted_models[mode] = {}
        for mname, mfn, p0 in models:
            if mode == "FIXED_C5000":
                p0_use = [p0[0]] + (p0[2:] if len(p0) > 2 else [])
                eval_par = lambda par: [par[0], 5000.0] + list(par[1:])
            else:
                p0_use = list(p0)
                eval_par = lambda par: list(par)

            def resid(par_in):
                par = eval_par(par_in)
                C_val = par[1]
                if C_val < 500.0 or C_val > 5e5:
                    return np.ones(len(data_99)) * 1e3
                efn = lambda r: mfn(r, par)
                Eg_tab = efn(_RHO_TAB)
                # Ensure monotonicity over physical pressure window [0, 600 GPa] for fast lookup
                if np.any(np.diff(Eg_tab[:1201]) >= 0.0):
                    Eg_tab = None
                out = np.empty(len(data_99))
                for idx, (p, e_obs, kind, a_um) in enumerate(data_99):
                    try:
                        if kind == "Eg":
                            ep = tauc_predict(p, a_um, efn, C_val, 3500.0, power=0.5, Eg_tab=Eg_tab)
                        elif kind == "OD1":
                            ep = invert_E_for_OD(1.0, p, a_um, efn, C_val, 3500.0, Eg_tab=Eg_tab)
                        else:
                            ep = invert_E_for_OD(2.0, p, a_um, efn, C_val, 3500.0, Eg_tab=Eg_tab)
                        out[idx] = ep - e_obs
                    except Exception:
                        out[idx] = 10.0
                return out

            res = optimize.least_squares(resid, p0_use, method="lm", xtol=1e-5, ftol=1e-5)
            par = eval_par(res.x)
            r_vec = res.fun
            rmse = float(np.sqrt(np.mean(r_vec ** 2)))
            rmse_eg = float(np.sqrt(np.mean(r_vec[:25] ** 2)))
            rmse_od = float(np.sqrt(np.mean(r_vec[25:] ** 2)))
            rss = float(np.sum(r_vec ** 2))
            bic = len(data_99) * math.log(rss / len(data_99)) + len(p0_use) * math.log(len(data_99))
            try:
                r_c = optimize.brentq(lambda r: float(mfn(r, par)), RHO0_DIA, 10.0)
                P_c = Ps_from_rho(r_c, 0.6)
            except Exception:
                r_c, P_c = float("nan"), float("nan")
            eg_513 = float(mfn(rho_from_Ps(513.0, 0.6), par))
            fitted_models[mode][mname] = {"par": par, "rmse": rmse, "bic": bic, "P_close": P_c, "Eg513": eg_513, "fn": mfn}
            print(f"    {mname:26s} | RMSE={rmse:.4f} (Eg:{rmse_eg:.4f}, OD:{rmse_od:.4f}) | "
                  f"BIC={bic:7.1f} | C={par[1]:5.0f} | Eg(513)={eg_513:+.3f} | P_close={P_c:6.1f} GPa")

        # Verify quadratic & Hencky beat linear-rho in BIC in both modes
        dBIC_M5 = fitted_models[mode]["M5: Quadratic rho"]["bic"] - fitted_models[mode]["M1: Linear rho"]["bic"]
        assert dBIC_M5 < -10.0, f"Expected strong BIC preference for M5 in {mode}: {dBIC_M5}"
    dBIC_M2_free = fitted_models["FREE_C"]["M2: Hencky ln(rho/rho0)"]["bic"] - fitted_models["FREE_C"]["M1: Linear rho"]["bic"]
    assert dBIC_M2_free < -6.0
    return fitted_models


# ==============================================================================
# SUITE 3: THEOREM 3 - DIAS-SILVERA PASSIVITY, CRAMER-RAO VIOLATION, & Al2O3 TMM
# ==============================================================================
def run_suite_3(data):
    print("\n" + "=" * 78)
    print("SUITE 3: THEOREM 3 - PASSIVITY BOUND, CRAMER-RAO VIOLATION, & 3-LAYER Al2O3 TMM")
    print("=" * 78)

    ds = data["ds2017"]
    E_ds = np.array(ds["energies_eV"])
    R_ds = np.array(ds["R_raw_5K"])
    sR_ds = np.array(ds["sigma_R_5K"])

    # 3a. Model-free passivity ceiling directly from Hilberer 2026 toroidal (24um) & beveled (20um) raw spectra
    tor_od = np.array(data["hilberer2026_direct_OD_TOR_a12"])  # [P, A_bg, 405, 532, 642.6, 660]
    bev_od = np.array(data["hilberer2026_direct_OD_BEV_a10"])

    row_499 = tor_od[np.argmin(np.abs(tor_od[:, 0] - 499.0))]
    assert abs(row_499[0] - 499.0) < 1e-6
    A_bg_499 = row_499[1]
    od_532_raw, od_642_raw, od_660_raw = row_499[3], row_499[4], row_499[5]
    od_532_sub = od_532_raw - A_bg_499
    od_642_sub = od_642_raw - A_bg_499
    od_660_sub = od_660_raw - A_bg_499
    # Scale 24um -> 28um DS culet conservatively (factor 28/24 = 1.1667) AND also evaluate unscaled (1.0)
    od_660_sub_28 = od_660_sub * (28.0 / 24.0)
    Rmax_642_sub = 10.0 ** (-od_642_sub)
    Rmax_660_sub_28 = 10.0 ** (-od_660_sub_28)
    Rmax_532_sub = 10.0 ** (-od_532_sub)
    stray_642 = 1.0 - Rmax_642_sub / R_ds[1]
    stray_660_28 = 1.0 - Rmax_660_sub_28 / R_ds[1]
    print(f"  [Direct Passivity Ceiling at P=499 GPa (Hilberer toroidal 24um, A_bg={A_bg_499:.3f})]")
    print(f"    642.6 nm (red):   OD_raw={od_642_raw:.3f}, OD_sub={od_642_sub:.3f} -> R_raw_max={Rmax_642_sub:.4e} "
          f"({R_ds[1]/Rmax_642_sub:.0f}x below DS R={R_ds[1]:.4f}, stray >= {100*stray_642:.2f}%)")
    print(f"    660.0 nm (-0.05eV cryo + 28/24 culet): OD_sub*28/24={od_660_sub_28:.3f} -> R_raw_max={Rmax_660_sub_28:.4e} "
          f"({R_ds[1]/Rmax_660_sub_28:.0f}x below DS R={R_ds[1]:.4f}, stray >= {100*stray_660_28:.2f}%)")
    print(f"    532.0 nm (green): OD_raw={od_532_raw:.3f}, OD_sub={od_532_sub:.3f} -> R_raw_max={Rmax_532_sub:.4e} "
          f"({R_ds[2]/Rmax_532_sub:.0f}x below DS R={R_ds[2]:.4f})")
    assert Rmax_642_sub < 4.0e-3 and stray_642 > 0.995
    assert Rmax_660_sub_28 < 5.0e-3 and stray_660_28 > 0.994 and Rmax_532_sub < 5.0e-4

    # Inverted model-free upper pressure ceilings from beveled 20um (bg-sub, scaled 28/20 + 10 GPa cryogenic margin)
    print("  [Inverted Model-Free Pressure Ceilings on Beveled 20um (scaled 28/20 + 10 GPa cryo margin)]")
    p_bev = bev_od[:, 0]
    for col_idx, r_idx, wlbl in [(4, 1, "642.6 nm (red)"), (3, 2, "532.0 nm (green)"), (2, 3, "405.0 nm (blue)")]:
        od_scaled = (bev_od[:, col_idx] - bev_od[:, 1]) * (28.0 / 20.0)
        od_limit = -math.log10(R_ds[r_idx])  # max OD allowed if R_intrinsic <= 1
        # Find where od_scaled crosses od_limit
        idx = np.where(od_scaled >= od_limit)[0][0]
        if idx == 0:
            p_lim = p_bev[0]
        else:
            p_lim = p_bev[idx - 1] + (p_bev[idx] - p_bev[idx - 1]) * (od_limit - od_scaled[idx - 1]) / (od_scaled[idx] - od_scaled[idx - 1])
        p_lim_cryo = p_lim + 10.0
        print(f"    {wlbl:18s}: R_DS={R_ds[r_idx]:.4f} -> OD_max={od_limit:.4f} -> P_s <= {p_lim:.1f} GPa (300K) / {p_lim_cryo:.1f} GPa (+10 GPa cryo)")

    # 3b. Exact Weighted Cramér-Rao Lower Bound on DS 2017 Drude Reflectance (2-layer diamond/Drude-H)
    def R_drude_2layer(E_arr, wp, gam, n_dia=2.41):
        eps = 1.0 - (wp ** 2) / (E_arr * (E_arr + 1j * gam))
        n_h = np.sqrt(eps)
        n_h = np.where(np.imag(n_h) < 0, -n_h, n_h)
        r = (n_dia - n_h) / (n_dia + n_h)
        return np.abs(r) ** 2

    def fisher_crlb(E_arr, cov_mat, wp, gam, n_dia=2.41):
        eps_fd = 1e-6
        dR_dwp = (R_drude_2layer(E_arr, wp + eps_fd, gam, n_dia) - R_drude_2layer(E_arr, wp - eps_fd, gam, n_dia)) / (2 * eps_fd)
        dR_dgam = (R_drude_2layer(E_arr, wp, gam + eps_fd, n_dia) - R_drude_2layer(E_arr, wp, gam - eps_fd, n_dia)) / (2 * eps_fd)
        J = np.column_stack([dR_dwp, dR_dgam])
        inv_cov = np.linalg.inv(cov_mat)
        FIM = J.T @ inv_cov @ J
        C = np.linalg.inv(FIM)
        s_wp = math.sqrt(C[0, 0])
        s_gam = math.sqrt(C[1, 1])
        r_corr = C[0, 1] / (s_wp * s_gam)
        cond = float(np.linalg.cond(FIM))
        s_wp_cond = 1.0 / math.sqrt(FIM[0, 0])
        return FIM, s_wp, s_gam, r_corr, cond, s_wp_cond

    # Exact tau -> gamma conversion: gamma = hbar / tau
    gam_4pt = HBAR_EVS / (ds["claimed_4pt_tau_fs"][0] * 1e-15)
    gam_2pt = HBAR_EVS / (ds["claimed_2pt_tau_fs"][0] * 1e-15)
    wp_4pt, swp_4pt_claimed = ds["claimed_4pt_wp_eV"]
    wp_2pt, swp_2pt_claimed = ds["claimed_2pt_wp_eV"]

    _, swp_4, sgam_4, r_4, cond_4, swp_4c = fisher_crlb(E_ds, np.diag(sR_ds ** 2), wp_4pt, gam_4pt)
    _, swp_2, sgam_2, r_2, cond_2, swp_2c = fisher_crlb(E_ds[:2], np.diag(sR_ds[:2] ** 2), wp_2pt, gam_2pt)
    print("  [Exact Weighted Cramér-Rao Bound on DS 2017 Drude Reflectance]")
    print(f"    4-pt (wp={wp_4pt:.2f}, gam={gam_4pt:.3f} eV): CRLB sigma(wp)={swp_4:.2f} eV ({100*swp_4/wp_4pt:.1f}%), "
          f"claimed={swp_4pt_claimed:.2f} eV -> {swp_4/swp_4pt_claimed:.1f}x violation! "
          f"r={r_4:.5f}, cond={cond_4:.2e}, fixed-gam={swp_4c:.2f} eV")
    print(f"    2-pt (wp={wp_2pt:.2f}, gam={gam_2pt:.3f} eV): CRLB sigma(wp)={swp_2:.2f} eV ({100*swp_2/wp_2pt:.1f}%), "
          f"claimed={swp_2pt_claimed:.2f} eV -> {swp_2/swp_2pt_claimed:.1f}x violation! "
          f"r={r_2:.5f}, cond={cond_2:.2e}, fixed-gam={swp_2c:.2f} eV")
    assert swp_4 / swp_4pt_claimed > 25.0 and swp_2 / swp_2pt_claimed > 17.0
    assert r_4 > 0.994 and r_2 > 0.995

    # Future broadband IR FTIR CRLB on electron density n_e (N=50, 1% stat + 1% correlated sys, Borinaga wp=22.6 eV, gam=1.0 eV)
    print("  [Future Broadband IR FTIR CRLB on Free-Electron Density n_e (Borinaga wp_intra=22.6 eV, gam=1.0 eV)]")
    for Emax in [0.4, 0.6, 0.8]:
        Eg_ir = np.linspace(0.10, Emax, 50)
        cov_ir = (0.01 ** 2) * np.eye(50) + (0.01 ** 2) * np.ones((50, 50))
        _, swp_ir, _, r_ir, _, _ = fisher_crlb(Eg_ir, cov_ir, 22.6, 1.0)
        # Since n_e proportional to wp^2, sigma(n_e)/n_e = 2 * sigma(wp)/wp
        sne_rel = 2.0 * swp_ir / 22.6
        print(f"    IR band [0.10, {Emax:.1f}] eV (N=50, 1% stat + 1% sys): sigma_CRLB(wp)={swp_ir:.2f} eV, "
              f"sigma_CRLB(n_e)/n_e = {100*sne_rel:.1f}%, r={r_ir:.5f}")
        if abs(Emax - 0.8) < 1e-9:
            assert sne_rel > 0.35

    # 3c. Exact 3-layer Transfer Matrix (Diamond / 50nm Al2O3 / Drude-H)
    def R_3layer_alumina(E_eV, wp, gam, n1, d1_nm, n0=2.41):
        eps2 = 1.0 - (wp ** 2) / (E_eV * (E_eV + 1j * gam))
        n2 = np.sqrt(eps2)
        if np.imag(n2) < 0:
            n2 = -n2
        r01 = (n0 - n1) / (n0 + n1)
        r12 = (n1 - n2) / (n1 + n2)
        beta = 2.0 * np.pi * n1 * d1_nm / (HC_EVNM / E_eV)
        rtot = (r01 + r12 * np.exp(2j * beta)) / (1.0 + r01 * r12 * np.exp(2j * beta))
        return float(np.abs(rtot) ** 2)

    R2_ir = float(R_drude_2layer(E_ds[0], wp_4pt, gam_4pt))
    R2_red = float(R_drude_2layer(E_ds[1], wp_4pt, gam_4pt))
    dR_2layer = R2_red - R2_ir
    print(f"  [3-Layer Diamond / Al2O3 / Drude-H Transfer Matrix (wp={wp_4pt:.2f}, gam={gam_4pt:.3f} eV)]")
    print(f"    2-layer (no Al2O3): R(0.80eV)={R2_ir:.4f}, R(1.93eV)={R2_red:.4f}, R_red - R_IR = {dR_2layer:+.4f}")
    assert dR_2layer < -0.01
    for n1, d1 in [(1.77, 50.0), (1.90, 50.0), (2.05, 50.0), (1.90, 42.0)]:
        R3_ir = R_3layer_alumina(E_ds[0], wp_4pt, gam_4pt, n1, d1)
        R3_red = R_3layer_alumina(E_ds[1], wp_4pt, gam_4pt, n1, d1)
        dR_3 = R3_red - R3_ir
        print(f"    3-layer (n1={n1:.2f}, d1={d1:4.1f} nm): R(0.80eV)={R3_ir:.4f}, R(1.93eV)={R3_red:.4f}, R_red - R_IR = {dR_3:+.4f}")
        assert dR_3 > 0.005, f"Expected sign reversal for (n1={n1}, d1={d1})"


# ==============================================================================
# SUITE 4: THEOREM 4 - POST-CLOSURE METALLIZED SKIN & DOUBLE-SIDED PINCH-OFF
# ==============================================================================
def z_met_exact(Ps, Pclose, a_um):
    if Ps <= Pclose:
        return 0.0
    eta = 1.0 - Pclose / Ps
    return a_um * (eta ** (1.0 / 3.0)) / math.sqrt(1.0 - eta ** (2.0 / 3.0))


def abeles_skin_eval(E_eV, Ps, Pclose, a_um, Eg_fn, m_red=0.45, m_opt=0.25, g_scatt=0.20, n_dia=2.41, n_sample=1.6 + 0j, n_layers=80):
    zm = z_met_exact(Ps, Pclose, a_um)
    if zm <= 0.0:
        r0 = (n_dia - n_sample) / (n_dia + n_sample)
        return float(abs(r0) ** 2), 0.0, 0.0
    zs = np.linspace(zm, 0.0, n_layers + 1)
    z_mid = 0.5 * (zs[:-1] + zs[1:])
    dz_m = (zm / n_layers) * 1e-6
    sigma_z = Ps * (1.0 - (z_mid / np.sqrt(a_um ** 2 + z_mid ** 2)) ** 3)
    Delta_eV = np.maximum(-Eg_fn(rho_fast(sigma_z)), 0.0)
    Delta_J = Delta_eV * E_CHARGE
    hbar_Js = HBAR_EVS * E_CHARGE
    n_carr = (1.0 / (3.0 * np.pi ** 2)) * ((2.0 * m_red * M_ELEC * Delta_J) / (hbar_Js ** 2)) ** 1.5
    wp_eV = HBAR_EVS * np.sqrt(n_carr * (E_CHARGE ** 2) / (EPS0_SI * m_opt * M_ELEC))
    eps_z = (n_dia ** 2) - (wp_eV ** 2) / (E_eV * (E_eV + 1j * g_scatt))
    n_z = np.sqrt(eps_z)
    n_z = np.where(np.imag(n_z) < 0, -n_z, n_z)
    k0 = 2.0 * np.pi / ((HC_EVUM / E_eV) * 1e-6)

    # Vectorized 2x2 Abeles matrix chain product
    dj = k0 * n_z * dz_m
    cj = np.cos(dj)
    sj = np.sin(dj)
    M00, M01, M10, M11 = 1.0 + 0j, 0.0j, 0.0j, 1.0 + 0j
    for c, s, nj in zip(cj, sj, n_z):
        a00, a01, a10, a11 = c, -1j * s / nj, -1j * nj * s, c
        M00, M01, M10, M11 = (
            M00 * a00 + M01 * a10,
            M00 * a01 + M01 * a11,
            M10 * a00 + M11 * a10,
            M10 * a01 + M11 * a11,
        )
    # Reflectance into sample n_sample
    denom = (M00 + M01 * n_sample) * n_dia + (M10 + M11 * n_sample)
    r = ((M00 + M01 * n_sample) * n_dia - (M10 + M11 * n_sample)) / denom
    R_tot = float(abs(r) ** 2)
    # Matched-dielectric 2-pass optical density of the skin
    denom_m = (M00 + M01 * n_dia) * n_dia + (M10 + M11 * n_dia)
    T1 = float(abs(2.0 * n_dia / denom_m) ** 2)
    od_free = -math.log10(max(T1 ** 2, 1e-300))
    return R_tot, od_free, float(wp_eV[-1])


def run_suite_4(fitted_models):
    print("\n" + "=" * 78)
    print("SUITE 4: THEOREM 4 - METALLIZED DIAMOND SKIN & DOUBLE-SIDED ALL-OPTICAL PINCH-OFF")
    print("=" * 78)

    # 4a. Verify exact Pauli-blocked indirect JDOS formula against scipy.integrate.quad
    max_pauli_err = 0.0
    for E, D in [(0.01, 0.2), (0.3, 0.2), (1.0, 0.2), (0.5, 0.001), (0.5, 0.0)]:
        num, _ = integrate.quad(lambda t: math.sqrt(0.5 * D + E * t) * math.sqrt(0.5 * D + E * (1.0 - t)), 0.0, 1.0)
        num_norm = (8.0 / math.pi) * E * num
        ana = float(alpha_pauli_vec(E, np.array([-D]), C_cm=1.0, alpha_max=1e9)[0])
        rel = abs(num_norm - ana) / (ana + 1e-30)
        max_pauli_err = max(max_pauli_err, rel)
    print(f"  [Exact Pauli-blocked indirect JDOS check] max rel error vs quad = {max_pauli_err:.2e}")
    assert max_pauli_err < 1e-9

    # Circular waveguide cutoff for toroidal DAC gasket hole d_hole = 5 um (n_dia = 2.41)
    E_cut_5um = 1.84118378 * HC_EVUM / (2.0 * math.pi * 2.41 * (5.0 / 2.0)) * 2.0  # TE11: lambda_c = pi * d * n / 1.841
    # Note: circular waveguide TE11 cutoff lambda_c = 2*pi*R*n / 1.8412 = pi*d*n / 1.8412 => E_c = hc / lambda_c
    E_cut_5um = HC_EVUM * 1.84118378 / (math.pi * 5.0 * 2.41)
    print(f"  [Waveguide diffraction cutoff] d_hole=5 um, n_dia=2.41 -> TE11 E_cut = {E_cut_5um:.4f} eV "
          f"(lambda_c = {HC_EVUM/E_cut_5um:.1f} um)")

    # 4b. Exact cubic-plateau metallized skin depth under Hilberer linear-in-rho P_close = 555.18 GPa (a = 12 um)
    Eg_H26 = lambda r: 5.47 - 2.896854233962333 * (r - 3.517)
    Pclose_H26 = Ps_from_rho(3.517 + 5.47 / 2.896854233962333, 0.6)
    print(f"  [Cubic-plateau metallized skin z_met(Ps, a=12 um), P_close={Pclose_H26:.2f} GPa]")
    for Ps in [556.0, 560.0, 565.0, 577.0, 600.0, 640.0]:
        zm = z_met_exact(Ps, Pclose_H26, 12.0)
        Delta0 = -Eg_H26(rho_from_Ps(Ps, 0.6))
        print(f"    Ps={Ps:5.1f} GPa: z_met={zm:.3f} um, Delta_0={Delta0:.4f} eV")
    assert abs(z_met_exact(577.0, Pclose_H26, 12.0) - 4.274) < 0.02

    # 4c. Double-sided all-optical pinch-off (min_{E in [0.05, 1.80] eV} OD_tot(E) = 2)
    E_grid = np.geomspace(0.05, 1.80, 60)

    def find_pinch(Pclose, Eg_fn, C_cm, m_red, m_opt, g_sc):
        Eg_tab = Eg_fn(_RHO_TAB)
        if np.any(np.diff(Eg_tab) >= 0.0):
            Eg_tab = None

        def min_od(Ps):
            best = 1e9
            best_e = 0.0
            for e in E_grid:
                od_i = exact_A_w(e, Ps, 12.0, Eg_fn, C_cm, 3500.0, pauli=True, Eg_tab=Eg_tab)
                _, od_f, _ = abeles_skin_eval(e, Ps, Pclose, 12.0, Eg_fn, m_red, m_opt, g_sc)
                tot = od_i + od_f
                if tot < best:
                    best = tot
                    best_e = e
            return best, best_e

        Pp = optimize.brentq(lambda P: min_od(P)[0] - 2.0, Pclose + 1.0, Pclose + 110.0, xtol=0.05)
        return Pp, min_od

    print(f"  [Double-Sided Pinch-Off under Hilberer P_close={Pclose_H26:.2f} GPa, a=12 um, E in [0.05, 1.80] eV]")
    for lbl, mr, mo, gs in [
        ("Nominal (m_red=0.45, m_opt=0.25, g=0.20)", 0.45, 0.25, 0.20),
        ("Clean   (m_red=0.45, m_opt=0.25, g=0.05)", 0.45, 0.25, 0.05),
        ("Weak    (m_red=0.25, m_opt=0.50, g=0.50)", 0.25, 0.50, 0.50),
    ]:
        Pp, min_od_fn = find_pinch(Pclose_H26, Eg_H26, 5000.0, mr, mo, gs)
        od577, e577 = min_od_fn(577.0)
        od600, e600 = min_od_fn(600.0)
        print(f"    {lbl:42s}: P_pinch={Pp:6.2f} GPa (+{Pp-Pclose_H26:5.2f} GPa) | "
              f"minOD(577)={od577:.2f}@{e577:.2f}eV | minOD(600)={od600:.2f}@{e600:.2f}eV")
        assert 15.0 < (Pp - Pclose_H26) < 40.0
        if lbl.startswith("Nominal"):
            assert Pp < 576.0 and od577 > 2.3

    # Differential reflectance masking at Ps=565, 577, 600 GPa (Nominal diamond skin)
    print("  [Reflectance Masking Delta_R = R(atomic H) - R(dielectric n=1.6) through Nominal Skin (P_close=555.2)]")
    for Ps in [565.0, 577.0, 600.0]:
        parts = []
        for e, tag in [(0.122, "0.122eV(2Delta)"), (0.30, "0.30eV"), (0.653, "0.653eV(1.9um)")]:
            n_mh = np.sqrt(1.0 - (22.6 ** 2) / (e * (e + 1.0j)))
            if np.imag(n_mh) < 0:
                n_mh = -n_mh
            R_ne, od_f, _ = abeles_skin_eval(e, Ps, Pclose_H26, 12.0, Eg_H26, 0.45, 0.25, 0.20, 2.41, 1.6 + 0j)
            R_mh, _, _ = abeles_skin_eval(e, Ps, Pclose_H26, 12.0, Eg_H26, 0.45, 0.25, 0.20, 2.41, n_mh)
            od_i = exact_A_w(e, Ps, 12.0, Eg_H26, 5000.0, 3500.0, pauli=True)
            parts.append(f"{tag}: OD={od_f+od_i:.2f}, R_diel={R_ne:.3f}, R_MH={R_mh:.3f}, dR={R_mh-R_ne:+.3f}")
        print(f"    Ps={Ps:5.1f} GPa | " + " | ".join(parts))

    # 4d. Universal overshoot check under curved models M2 (Hencky FREE_C) & M5 (Quadratic FIXED_C5000)
    print("  [Universal Pinch-Off Overshoot Across Curved Models (Nominal skin, a=12 um)]")
    for mode, mkey in [("FREE_C", "M2: Hencky ln(rho/rho0)"), ("FIXED_C5000", "M5: Quadratic rho")]:
        info = fitted_models[mode][mkey]
        par = info["par"]
        mfn = info["fn"]
        efn = lambda r, _mfn=mfn, _par=par: _mfn(r, _par)
        Pc = info["P_close"]
        Pp, _ = find_pinch(Pc, efn, par[1], 0.45, 0.25, 0.20)
        print(f"    {mkey:26s} ({mode:11s}): P_close={Pc:6.1f} GPa -> P_pinch={Pp:6.1f} GPa "
              f"(overshoot +{Pp-Pc:.1f} GPa)")
        assert 15.0 < (Pp - Pc) < 45.0


# ==============================================================================
# SUITE 5: RESULT 5 - PRESSURE-SCALE CROSS-CALIBRATION, QMC+SSCHA & BIFURCATION
# ==============================================================================
def run_suite_5(data):
    print("\n" + "=" * 78)
    print("SUITE 5: RESULT 5 - PRESSURE-SCALE CROSS-CALIBRATION, QMC+SSCHA & BIFURCATION")
    print("=" * 78)

    # Raman edge scales:
    # Akahama & Kawamura (2006) [AK06]: P = K0 * dnu/nu0 * (1 + 0.5*(K0p-1)*dnu/nu0), K0=547, K0p=3.75, nu0=1334
    # Eremets et al., Nat. Commun. 14, 907 (2023): P = 517*x + 764*x^2, x = (nu - 1332.5)/1332.5
    # Hilberer et al., Nat. Commun. 17, 2644 (2026) (Loubeyre/Dewaele): P = 575*x + 661.25*x^2, x = (nu - 1334)/1334
    def P_AK06(nu):
        x = (nu - 1334.0) / 1334.0
        return 547.0 * x * (1.0 + 0.5 * (3.75 - 1.0) * x)

    def P_Eremets23(nu):
        x = (nu - 1332.5) / 1332.5
        return 517.0 * x + 764.0 * (x ** 2)

    def P_Hilberer26(nu):
        x = (nu - 1334.0) / 1334.0
        return 575.0 * x + 661.25 * (x ** 2)

    def nu_from_AK06(P_ak):
        return optimize.brentq(lambda nu: P_AK06(nu) - P_ak, 1334.0, 2600.0)

    # Check Eremets23 vs Hilberer26 agreement across 350-505 GPa and 415-505 GPa
    nus_350 = np.linspace(1888.0, 2055.0, 100)
    nus_415 = np.linspace(1963.0, 2055.0, 100)
    max_diff_350 = float(np.max(np.abs(P_Eremets23(nus_350) - P_Hilberer26(nus_350))))
    max_diff_415 = float(np.max(np.abs(P_Eremets23(nus_415) - P_Hilberer26(nus_415))))
    print(f"  [Scale agreement Eremets 2023 vs Hilberer 2026]: "
          f"350-505 GPa max |dP| = {max_diff_350:.2f} GPa; 415-505 GPa max |dP| = {max_diff_415:.2f} GPa")
    assert max_diff_350 < 4.7 and max_diff_415 < 2.6

    landmarks = [
        ("Eremets 2019 H2 semimetal (360 AK06)", nu_from_AK06(360.0)),
        ("Loubeyre 2020 H2 gap closure (425 AK06)", nu_from_AK06(425.0)),
        ("Eremets 2019 H2 max (440 AK06)", nu_from_AK06(440.0)),
        ("Loubeyre 2022 D2 gap closure (460 AK06)", nu_from_AK06(460.0)),
        ("DS 2017 Eremets-reinterpreted step (1885 cm^-1)", 1885.0),
        ("DS 2017 Eremets-reinterpreted step (1910 cm^-1)", 1910.0),
        ("DS 2017 claimed Raman edge (2034 cm^-1)", 2034.0),
        ("DS 2017 Eremets mid-step (2054 cm^-1)", 2054.0),
    ]
    print("  [Unified Pressure-Scale Cross-Calibration Table]")
    print(f"    {'Landmark':48s} | {'nu(cm^-1)':>9s} | {'AK06':>7s} | {'Erem23':>7s} | {'Hilb26':>7s}")
    for lbl, nu in landmarks:
        print(f"    {lbl:48s} | {nu:9.1f} | {P_AK06(nu):7.1f} | {P_Eremets23(nu):7.1f} | {P_Hilberer26(nu):7.1f}")

    # Audited QMC+SSCHA transition intervals (Monacelli et al., Nat. Phys. 19, 845 (2023), scifile.tex & scifile_SM.tex)
    mon = data["monacelli2023"]
    # H: 577 +/- 10 GPa (scifile.tex l.80/284), also 577 +/- 15 GPa (l.300) -> lower = 577 - 15 = 562 GPa;
    #    D-centroid systematic bound = 616 GPa (scifile_SM.tex l.716) -> upper = 616 + 10 = 626 GPa.
    # D: 640 +/- 14 GPa (scifile.tex l.80/285/307) -> lower = 640 - 14 = 626 GPa;
    #    D-centroid systematic bound = 683 GPa (scifile_SM.tex l.739) -> upper = 683 + 14 = 697 GPa.
    H_cen, H_sig, H_h, H_d = mon["published_H_VI_atom_GPa"]
    D_cen, D_sig, D_h, D_d = mon["published_D_VI_atom_GPa"]
    H_lo = H_cen - 15.0
    H_hi = H_d + H_sig
    D_lo = D_cen - D_sig
    D_hi = D_d + D_sig
    print("  [Audited QMC+SSCHA Molecular-to-Atomic Transition Intervals (Monacelli 2023)]")
    print(f"    Raw .dat crossing H (Cs-IV vs C2/c): {mon['H_CsIV_vs_C2c'][0]:.1f} GPa (slope {mon['H_CsIV_vs_C2c'][1]:.4f} meV/H/GPa)")
    print(f"    Raw .dat crossing D (Cs-IV vs C2/c): {mon['D_CsIV_vs_C2c'][0]:.1f} GPa (slope {mon['D_CsIV_vs_C2c'][1]:.4f} meV/D/GPa)")
    print(f"    H audited interval: [{H_lo:.0f}, {H_hi:.0f}] GPa (central {H_cen:.0f} +/- {H_sig:.0f}, D-centroid {H_d:.0f}, FN shift +{mon['FN_nodal_shift_GPa']:.0f} GPa)")
    print(f"    D audited interval: [{D_lo:.0f}, {D_hi:.0f}] GPa (central {D_cen:.0f} +/- {D_sig:.0f}, D-centroid {D_d:.0f}, FN shift +{mon['FN_nodal_shift_GPa']:.0f} GPa)")
    # Verify Loubeyre 2022 D2 non-dissociation at 451 GPa rules out Azadi 2014's 374/390 GPa
    P_D2_L22 = P_Hilberer26(nu_from_AK06(460.0))
    assert P_D2_L22 > 450.0 and H_lo > 550.0 and D_lo > 620.0
    print(f"    [Experimental lower bound] Loubeyre 2022 D2 molecular up to {P_D2_L22:.1f} GPa (Hilb26) -> rules out Azadi 2014 (374/390 GPa) by >60 GPa")


def main():
    t0 = time.perf_counter()
    data, sha, src_mode = load_verified_data()
    print("=" * 78)
    print("PC-000497 VERIFICATION SUITE")
    print(f"Data source : {src_mode}")
    print(f"Data SHA-256: {sha}")
    print("=" * 78)

    run_suite_1(data)
    fitted_models = run_suite_2(data)
    run_suite_3(data)
    run_suite_4(fitted_models)
    run_suite_5(data)

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {elapsed:.2f} s")
    print("=" * 78)
    assert elapsed < 60.0, f"Runtime exceeded 60 s: {elapsed:.2f} s"


if __name__ == "__main__":
    main()
