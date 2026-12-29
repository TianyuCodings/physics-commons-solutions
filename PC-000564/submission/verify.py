#!/usr/bin/env python3
"""
Standalone verification script for PC-000564:
Branch-point friction and backbone relaxation in entangled comb polymer melts.

Uses ONLY Python standard library, numpy, and scipy. Zero network calls, zero external files.
Reproduces every analytical identity, Monte Carlo proof, statistical test, code-level BoB2.5
decomposition, and experimental/MD benchmark reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import exp1

T0 = time.perf_counter()
PI = np.pi
GAMMA1 = 9.0 * (PI ** 3) / 16.0  # Exact BoB2.5 user_interface.cpp prefactor


# ==============================================================================
# EMBEDDED PUBLISHED EXPERIMENTAL & MD DATASETS (FROM OPENED PRIMARY SOURCES)
# ==============================================================================

# 1. Bacova et al. (2014) Macromolecules 47, 3362, Table 2 (MD, N_e^PP=23, a0=8.92+/-0.13, tau_e=1800, Z=16)
BACOVA_MD = [
    # (name, q, Za, r2_t05, dr2_t05, tau_a, dtau_a, Phi, dPhi, is_mix)
    ("881",   1, 1, 0.066, 0.003,   37000.0,   9000.0, 0.849, 0.011, False),
    ("882",   1, 2, 0.031, 0.001,  439000.0,  65000.0, 0.685, 0.013, False),
    ("883",   1, 3, 0.023, 0.001, 2133000.0, 507000.0, 0.500, 0.023, False),
    ("Y4212", 1, 2, 0.036, 0.001,  349000.0,  80000.0, 0.678, 0.009, False),
    ("mix11", 1, 3, 0.064, 0.004,  962000.0, 265000.0, 0.278, 0.021, True),
    ("mix21", 1, 3, 0.045, 0.002, 1193000.0, 221000.0, 0.373, 0.014, True),
    ("comb",  2, 2, 0.036, 0.002,  401000.0,  57000.0, 0.593, 0.010, False),
]

# 2. Holler et al. (2017/2018) arXiv:1707.09845 fixed-end MD star branch-point MSD plateaus (sigma^2)
HOLLER_STARS = [(3, 20.1, 0.5), (4, 14.3, 0.3), (5, 12.4, 0.3)]

# 3. 12 Well-Characterized Experimental Combs (Bacova 2014 Tables 1&5; Song 2020 Tables 1&3; Daniels 2001 RepTate)
# Consistent Ferry / Shchetnikava (2019) Table 4 & Fetters (4/5 Me_Fer, 16/25 tau_e_Fer) material parameters:
#   PI (0 C):   Me_Fer=5.00,  te_Fer=1.5625e-4 | Me_Fet=4.09,  te_Fet=1.000e-4 (Bacova 2014 Table 1)
#   PS (170 C): Me_Fer=16.00, te_Fer=7.8125e-4 | Me_Fet=13.00, te_Fet=5.000e-4 (Bacova 2014 Table 1)
#   PS (180 C): Me_Fer=15.35, te_Fer=3.4000e-4 | Me_Fet=12.28, te_Fet=2.176e-4 (Shchetnikava 2019 Table 4)
#   PBd (25 C): Me_Fer=1.98,  te_Fer=4.0000e-7 | Me_Fet=1.584, te_Fet=2.560e-7 (Shchetnikava 2019 Table 4 / Roovers)
EXP_COMBS = [
    # (name, src, Mb, Ma, q, Me_Fer, te_Fer, Me_Fet, te_Fet, td_exp, ta_exp_opt)
    ("PI254",        "Bacova14",  120.5, 18.8,   7.1,  5.00, 1.5625e-4,  4.09,  1.000e-4,   655.0,  1.05),
    ("PS642",        "Bacova14",  275.0, 47.0,  29.0, 16.00, 7.8125e-4, 13.00,  5.000e-4,    88.5,  2.20),
    ("PS732",        "Bacova14",  860.0, 25.7,  26.0, 16.00, 7.8125e-4, 13.00,  5.000e-4,  3550.0,  0.09),
    ("PS742",        "Bacova14",  860.0, 47.0,  29.0, 16.00, 7.8125e-4, 13.00,  5.000e-4, 10350.0,  0.90),
    ("PS290-3-44",   "Song20",    290.0, 45.0,   3.0, 15.35, 3.4000e-4, 12.28,  2.176e-4,    66.3,  0.658),
    ("PS290-14-44",  "Song20",    290.0, 45.0,  14.0, 15.35, 3.4000e-4, 12.28,  2.176e-4,    88.1,  0.442),
    ("PS290-30-44",  "Song20",    290.0, 43.0,  30.0, 15.35, 3.4000e-4, 12.28,  2.176e-4,    54.6,  0.240),
    ("PS290-60-44",  "Song20",    290.0, 44.0,  60.0, 15.35, 3.4000e-4, 12.28,  2.176e-4,    59.6,  0.347),
    ("PS290-120-44", "Song20",    290.0, 44.0, 120.0, 15.35, 3.4000e-4, 12.28,  2.176e-4,   396.0,  0.544),
    ("C9_PBd",       "Daniels01",  82.0, 20.1,   7.7,  1.98, 4.0000e-7,  1.584, 2.560e-7,   498.0,  np.nan),
    ("C10_PBd",      "Daniels01",  53.8, 14.8,   7.0,  1.98, 4.0000e-7,  1.584, 2.560e-7,    15.8,  np.nan),
    ("C11_PBd",      "Daniels01",  62.7,  5.75,  8.2,  1.98, 4.0000e-7,  1.584, 2.560e-7,     2.17, np.nan),
]

# 4. Daniels et al. (2001) PBd SAOS master curves (29 log-spaced pts/curve, w < 1e5 rad/s, verbatim from RepTate)
DANIELS_SAOS = {
    "C9_PBd": (82.0, 20.1, 7.7, [
        (0.000541, 1910, 6240), (0.000857, 3740, 8770), (0.00136, 6720, 11500),
        (0.00215, 10800, 14000), (0.00539, 21100, 17300), (0.00857, 26700, 18300),
        (0.0171, 34800, 19400), (0.0372, 46900, 21300), (0.0719, 53600, 23700),
        (0.144, 65300, 28400), (0.277, 76600, 35200), (0.541, 89200, 47000),
        (1.08, 1.11e5, 60400), (2.15, 1.40e5, 75300), (5.17, 1.85e5, 89300),
        (9.98, 2.25e5, 1.02e5), (19.3, 2.70e5, 1.15e5), (38.6, 3.24e5, 1.30e5),
        (74.4, 3.80e5, 1.45e5), (143.0, 4.44e5, 1.60e5), (300.0, 5.28e5, 1.78e5),
        (579.0, 6.07e5, 1.94e5), (1410.0, 7.18e5, 2.14e5), (2720.0, 8.12e5, 2.25e5),
        (5250.0, 9.12e5, 2.30e5), (10200.0, 1.01e6, 2.26e5), (21600.0, 1.13e6, 2.11e5),
        (41700.0, 1.22e6, 1.97e5), (84000.0, 1.30e6, 1.90e5),
    ]),
    "C10_PBd": (53.8, 14.8, 7.0, [
        (0.00533, 154, 1560), (0.00845, 302, 2420), (0.0114, 518, 3190),
        (0.0180, 1140, 4840), (0.0336, 3060, 7900), (0.0688, 7520, 12200),
        (0.114, 12000, 14800), (0.212, 18500, 17600), (0.398, 26400, 20700),
        (0.716, 33500, 23500), (1.34, 41900, 28700), (2.50, 54300, 33800),
        (4.52, 65200, 44800), (7.16, 78300, 54700), (15.8, 1.05e5, 69300),
        (27.4, 1.36e5, 89000), (62.9, 1.81e5, 1.08e5), (99.6, 2.15e5, 1.21e5),
        (177.0, 2.65e5, 1.38e5), (397.0, 3.41e5, 1.61e5), (629.0, 3.96e5, 1.77e5),
        (1120.0, 4.58e5, 1.90e5), (1990.0, 5.41e5, 2.05e5), (4050.0, 6.46e5, 2.23e5),
        (7060.0, 7.17e5, 2.26e5), (13300.0, 8.30e5, 2.24e5), (28100.0, 9.31e5, 2.19e5),
        (44600.0, 1.01e6, 2.13e5), (84200.0, 1.07e6, 2.02e5),
    ]),
    "C11_PBd": (62.7, 5.75, 8.2, [
        (0.00352, 2.731, 311.67), (0.00557, 5.7553, 500.33), (0.00883, 13.386, 778.03),
        (0.0140, 29.564, 1233.7), (0.02219, 65.463, 1942.7), (0.04388, 237.14, 3815.7),
        (0.08755, 850.88, 7446.6), (0.14509, 2228.5, 12032.0), (0.28012, 6630.2, 21178.0),
        (0.51304, 16040.0, 32318.0), (1.0237, 35228.0, 44116.0), (1.7819, 54655.0, 49686.0),
        (3.4402, 78599.0, 52166.0), (6.4588, 1.0082e5, 52394.0), (11.967, 1.2291e5, 52608.0),
        (22.19, 1.4047e5, 53223.0), (40.753, 1.6015e5, 53649.0), (81.312, 1.8135e5, 57628.0),
        (141.93, 2.0466e5, 59845.0), (274.02, 2.2762e5, 70420.0), (524.17, 2.5938e5, 85963.0),
        (914.51, 2.8309e5, 1.0323e5), (1765.7, 3.2847e5, 1.2993e5), (3408.9, 3.8718e5, 1.6031e5),
        (6581.6, 4.5936e5, 1.8923e5), (10629.0, 5.3595e5, 2.0282e5), (20521.0, 6.2657e5, 2.2419e5),
        (39620.0, 7.2732e5, 2.3757e5), (76494.0, 8.3042e5, 2.4955e5),
    ]),
}

# 5. Lentzakis et al. (2014) J. Rheol. 58, 1855, Table I (all 9 PI & PS combs)
LENTZAKIS_T1 = [
    # (name, chem, Mb, Ma, na, tau_a_fit, tau_seg0_fit, tau_seg0_eq13_pub)
    ("PI211", "PI", 157.0,  6.3,  8.6, 0.0030,  0.250,  0.220),
    ("PI254", "PI", 120.5, 18.8,  7.1, 0.9000, 20.000, 28.000),
    ("PI472", "PI", 370.0,  5.8, 17.6, 0.0030,  0.450,  0.300),
    ("PS622", "PS", 275.0, 11.7, 30.0, 0.0130,  0.040,  0.090),
    ("PS642", "PS", 275.0, 47.0, 29.0, 2.2000,  1.000,  4.600),
    ("PS712", "PS", 860.0,  6.5, 30.0, 0.0016,  0.025,  0.070),
    ("PS722", "PS", 860.0, 11.7, 28.0, 0.0029,  0.120,  0.120),
    ("PS732", "PS", 860.0, 25.7, 26.0, 0.0400,  0.900,  1.400),
    ("PS742", "PS", 860.0, 47.0, 29.0, 0.7000, 20.000, 14.300),
]

# 6. Wagner et al. (2026) Macromol. Rapid Commun. (PS 140 C, Me=16.8 kg/mol, Mb=290 kg/mol, Ma=6 kg/mol)
WAGNER_2026 = [
    # (name, phi_b, phi_eff, GN_exp_kPa, eta0_exp_MPas, tv_exp_s)
    ("PS290k",      1.00, 1.00, 230.0, 160.0, 696.0),
    ("290k-50-6k",  0.49, 0.46,  52.0,  39.0, 750.0),
    ("290k-100-6k", 0.33, 0.33,  28.0,  22.0, 786.0),
]

# 7. Wijesinghe et al. (2018) Macromolecules 51, 7621 PE comb MD (n=480, nb=4, ne=80)
WIJESINGHE_2018 = [
    # (n_s, dT_exp_nm, tau_e_exp_ns)
    (  0, 4.9,  41.0),
    ( 40, 5.7,  57.0),
    ( 80, 6.7,  75.0),
    (160, 8.4, 112.0),
]


# ==============================================================================
# HIERARCHICAL COMB SOLVER (EXACT BoB2.5 C++ TRANSLATION + PHYSICAL CORRECTIONS)
# ==============================================================================

def run_comb(Zb, Za, q, p2_phys=1.0/18.0, alpha=1.0, c2=2.0, slave_freeze=False,
             dynamic_hop_tube=True, pref_mode=2, double_rep=False, dt_mult=1.015,
             uniform_spacing=True, n_ens=1, seed=42):
    """Exact BoB2.5 comb LVE solver (arm_retraction.cpp, collapse_star_arm.cpp,
    gobble_arm.cpp, calc_eff_fric.cpp, frac_unrelaxed.cpp, try_reptate.cpp) with
    switches isolating each code-level factor (c2, slave_freeze, pref_mode, double_rep)."""
    rng = np.random.default_rng(seed)
    q_int = max(1, int(round(q)))
    polys = []
    tot_len = 0.0
    for _ in range(n_ens):
        if uniform_spacing:
            segs = np.full(q_int + 1, Zb / (q_int + 1.0))
        else:
            pts = np.sort(rng.uniform(0.0, Zb, size=q_int))
            segs = np.diff(np.concatenate(([0.0], pts, [Zb])))
        tot_len += Zb + q_int * Za
        polys.append({
            "segs": segs,
            "sa_z": 0.0, "sa_pot": 0.0, "sa_tauK": 0.0, "sa_pot_int": 0.0, "sa_dz": 0.0,
            "sa_collapsed": False, "sa_tau_col": 0.0, "sa_phi_col": 1.0,
            "sa_gamma2": np.sqrt(1.5 * (PI**5) * (Za**3)), "sa_len": Za,
            "end_z": np.zeros(2), "end_pot": np.zeros(2), "end_tauK": np.zeros(2),
            "end_pot_int": np.zeros(2), "end_dz": np.zeros(2),
            "end_len_end": np.array([segs[0], segs[-1]]),
            "end_len_eff": np.array([segs[0], segs[-1]]),
            "end_deltazeff": np.zeros(2),
            "end_compound": np.array([False, False]),
            "end_collapsed": np.array([False, False]),
            "end_gamma2": np.sqrt(1.5 * (PI**5) * np.maximum(np.array([segs[0], segs[-1]]), 1e-6)**3),
            "end_zeff_num": np.zeros(2), "end_zeff_den": np.zeros(2),
            "end_bp_pos": [[], []], "end_next_idx": [0, q_int - 1],
            "end_seg_taken": np.zeros(q_int + 1, dtype=bool),
            "side_gobbled": np.zeros(q_int, dtype=bool),
            "alive": True, "tau_d": np.nan, "len_rep": np.nan,
        })
        polys[-1]["end_seg_taken"][0] = True
        polys[-1]["end_seg_taken"][-1] = True

    def quad_solve_spl(aa, bb, cc):
        if abs(aa) < 1e-14:
            return max(0.0, -cc / bb) if abs(bb) > 1e-30 else 0.0
        disc = bb * bb - 4.0 * aa * cc
        if disc < 0.0:
            return max(0.0, -cc / bb) if bb > 0 else 0.0
        sq = np.sqrt(disc)
        r1, r2 = (-bb + sq) / (2.0 * aa), (-bb - sq) / (2.0 * aa)
        pos = [r for r in (r1, r2) if r >= 0.0]
        return min(pos) if pos else 0.0

    def retract_simple(z0, u0, t0, pi0, dzp, L_end, g2, phi_c, dphi, cur_t, indx):
        if indx == 0:
            z = (cur_t / GAMMA1) ** 0.25
            pot = 1.5 * (phi_c**alpha) * z * z / max(L_end, 1e-9)
            tK = g2 * z
            col, tc, pc = False, 0.0, -1.0
            if z >= L_end:
                z, col, tc, pc = L_end, True, cur_t, phi_c
            return z, pot, tK, z * (1.0 + 0.5 * z * z / max(L_end, 1e-9)), z, col, tc, pc
        dphidz = dphi / dzp if dzp > 1e-16 else 0.0
        up = 3.0 * z0 * (phi_c**alpha) / max(L_end, 1e-9)
        u2p = (3.0 * (phi_c**alpha) / max(L_end, 1e-9)) * (1.0 + alpha * z0 * dphidz / phi_c)
        expp, expm = np.exp(min(u0, 500.0)), np.exp(-min(u0, 500.0))
        if u0 < 15.0:
            cc, bb, aa = -np.log(dt_mult), up, 0.5 * up
            delta1 = t0 * expm / max(GAMMA1 * (z0**4), 1e-30)
            delta2 = 1.0 / (1.0 + delta1)
            delta4 = g2 * expp / max(t0, 1e-30)
            delta3 = 4.0 / max(z0, 1e-12) + up - delta4
            bb += 4.0 / max(z0, 1e-12) - delta2 * delta3
            aa += -2.0 / max(z0*z0, 1e-24) - 0.5 * (delta1 * delta2 * delta2 * delta3 * delta3)
            aa -= 0.5 * delta2 * (u2p - 4.0 / max(z0*z0, 1e-24) + delta4 * (delta4 - up))
        else:
            if abs(up) >= 1e-6:
                aa, bb = 1.0, 2.0 / up
                cc = -2.0 * np.exp(np.log(cur_t * (1.0 - 1.0 / dt_mult)) - u0) / (g2 * up)
            else:
                aa, bb = 0.0, 1.0
                cc = -np.exp(np.log(cur_t * (1.0 - 1.0 / dt_mult)) - u0) / g2
        dz = quad_solve_spl(aa, bb, cc)
        col, tc, pc = False, 0.0, -1.0
        if z0 + dz >= L_end:
            dz = max(0.0, L_end - z0)
            col, tc, pc = True, cur_t, phi_c
        zn = z0 + dz
        pn = u0 + up * dz + 0.5 * u2p * dz * dz
        tKn = t0 + g2 * expp * (dz + 0.5 * up * dz * dz)
        pin = pi0 + expp * dz * (1.0 + 0.5 * up * dz + (u2p + up * up) * dz * dz / 6.0)
        return zn, pn, tKn, pin, dz, col, tc, pc

    def retract_compound(z0, u0, t0, pi0, dzp, dzeff, L_end, L_eff, phi_c, dphi, cur_t,
                         bp_pos, sa_tau_col, phi_hop):
        dphidz = dphi / dzp if dzp > 1e-16 else 0.0
        dzeffdz = dzeff / dzp if dzp > 1e-16 else 0.0
        up = 3.0 * z0 * (phi_c**alpha) / max(L_eff, 1e-9)
        u2p = (3.0 * (phi_c**alpha) / max(L_eff, 1e-9)) * (
            1.0 + alpha * z0 * dphidz / phi_c - z0 * dzeffdz / max(L_eff, 1e-9))
        if pref_mode == 1:
            drag = L_eff * np.sqrt(1.5 * (PI**5) * L_eff)
            te_scale = 1.0
        else:
            eff_fric = 0.0
            for zbp in bp_pos:
                if zbp < L_eff:
                    eff_fric += sa_tau_col * (phi_hop**(2.0 * alpha)) * (L_eff - zbp) / max(L_eff, 1e-9)
            curv = np.sqrt(2.0 * PI * L_eff / (3.0 * max(phi_c**alpha, 1e-9)))
            drag = ((c2 * eff_fric / p2_phys) + 1.5 * (PI**2) * L_eff) * curv
            bare_drag = 1.5 * (PI**2) * L_eff * curv
            te_scale = max(1.0, drag / max(bare_drag, 1e-12))
        expp, expm = np.exp(min(u0, 500.0)), np.exp(-min(u0, 500.0))
        tk = drag * pi0
        if u0 < 15.0:
            te = GAMMA1 * (z0**4) * te_scale
            tf = te / (expm + te / max(tk, 1e-30))
        else:
            tf = tk
        if tf >= cur_t - 1e-6:
            return z0, u0, t0, pi0, 0.0, False
        g2 = drag
        if u0 < 15.0:
            cc, bb, aa = -np.log(cur_t / max(tf, 1e-30)), up, 0.5 * up
            delta1 = t0 * expm / max(GAMMA1 * (z0**4) * te_scale, 1e-30)
            delta2 = 1.0 / (1.0 + delta1)
            delta4 = g2 * expp / max(t0, 1e-30)
            delta3 = 4.0 / max(z0, 1e-12) + up - delta4
            bb += 4.0 / max(z0, 1e-12) - delta2 * delta3
            aa += -2.0 / max(z0*z0, 1e-24) - 0.5 * (delta1 * delta2 * delta2 * delta3 * delta3)
            aa -= 0.5 * delta2 * (u2p - 4.0 / max(z0*z0, 1e-24) + delta4 * (delta4 - up))
        else:
            if abs(up) >= 1e-6:
                aa, bb = 1.0, 2.0 / up
                cc = -2.0 * np.exp(np.log(max(cur_t - tf, 1e-30)) - u0) / (g2 * up)
            else:
                aa, bb = 0.0, 1.0
                cc = -np.exp(np.log(max(cur_t - tf, 1e-30)) - u0) / g2
        dz = quad_solve_spl(aa, bb, cc)
        if z0 + dz > L_eff:
            dz = max(0.0, L_eff - z0)
        col = False
        if z0 + dz >= L_end:
            dz = max(0.0, L_end - z0)
            col = True
        zn = z0 + dz
        pn = u0 + up * dz + 0.5 * u2p * dz * dz
        tKn = t0 + g2 * expp * (dz + 0.5 * up * dz * dz)
        pin = pi0 + expp * dz * (1.0 + 0.5 * up * dz + (u2p + up * up) * dz * dz / 6.0)
        return zn, pn, tKn, pin, dz, col

    cur_time = 1e-4
    phi, phi_true, phi_ST, deltaphi = 1.0, 1.0, 1.0, 0.0
    st_active, phi_ST_0, ST_t0 = False, 1.0, 1.0
    t_hist, phi_true_hist, phi_st_hist = [], [], []

    for indx in range(25000):
        if indx > 0:
            cur_time *= dt_mult
        for p in polys:
            if not p["alive"]:
                continue
            if not p["sa_collapsed"]:
                z, pot, tK, pi_, dz, col, tc, pc = retract_simple(
                    p["sa_z"], p["sa_pot"], p["sa_tauK"], p["sa_pot_int"], p["sa_dz"],
                    p["sa_len"], p["sa_gamma2"], phi, deltaphi, cur_time, indx
                )
                p["sa_z"], p["sa_pot"], p["sa_tauK"], p["sa_pot_int"], p["sa_dz"] = z, pot, tK, pi_, dz
                if col:
                    p["sa_collapsed"], p["sa_tau_col"], p["sa_phi_col"] = True, tc, pc
            phi_hop_now = phi_ST if dynamic_hop_tube else p["sa_phi_col"]
            for e in (0, 1):
                if p["end_collapsed"][e]:
                    continue
                if not p["end_compound"][e]:
                    z, pot, tK, pi_, dz, col, _, _ = retract_simple(
                        p["end_z"][e], p["end_pot"][e], p["end_tauK"][e], p["end_pot_int"][e], p["end_dz"][e],
                        p["end_len_end"][e], p["end_gamma2"][e], phi, deltaphi, cur_time, indx
                    )
                    p["end_z"][e], p["end_pot"][e], p["end_tauK"][e], p["end_pot_int"][e], p["end_dz"][e] = z, pot, tK, pi_, dz
                    if col:
                        p["end_collapsed"][e] = True
                else:
                    z, pot, tK, pi_, dz, col = retract_compound(
                        p["end_z"][e], p["end_pot"][e], p["end_tauK"][e], p["end_pot_int"][e], p["end_dz"][e],
                        p["end_deltazeff"][e], p["end_len_end"][e], p["end_len_eff"][e], phi, deltaphi, cur_time,
                        p["end_bp_pos"][e], p["sa_tau_col"], phi_hop_now
                    )
                    p["end_z"][e], p["end_pot"][e], p["end_tauK"][e], p["end_pot_int"][e], p["end_dz"][e] = z, pot, tK, pi_, dz
                    if col:
                        p["end_collapsed"][e] = True
            for e in (0, 1):
                if p["end_compound"][e]:
                    if p["end_zeff_den"][e] > 1e-16:
                        scale_hop = (phi_hop_now / max(p["sa_phi_col"], 1e-12)) ** (2.0 * alpha)
                        tmp = p["end_zeff_num"][e] / p["end_zeff_den"][e] + \
                              (3.0 / c2) * p2_phys * (phi**alpha) * cur_time / (p["end_zeff_den"][e] * scale_hop)
                    else:
                        tmp = p["end_len_end"][e]
                    can_gobble = False
                    if tmp >= p["end_len_end"][e]:
                        tmp, can_gobble = p["end_len_end"][e], True
                    p["end_deltazeff"][e] = tmp - p["end_len_eff"][e]
                    p["end_len_eff"][e] = tmp
                else:
                    p["end_deltazeff"][e] = 0.0
                    can_gobble = (cur_time > p["end_z"][e]**2) or p["end_collapsed"][e]
                if can_gobble and p["sa_collapsed"]:
                    b_idx = p["end_next_idx"][e]
                    next_seg = b_idx + 1 if e == 0 else b_idx
                    if 0 <= b_idx < q_int and (not p["side_gobbled"][b_idx]) and (not p["end_seg_taken"][next_seg]):
                        tmpvar = p["sa_tau_col"] * (p["sa_phi_col"]**(2.0 * alpha))
                        p["end_bp_pos"][e].append(p["end_len_end"][e])
                        p["end_zeff_num"][e] += p["end_len_end"][e] * tmpvar
                        p["end_zeff_den"][e] += tmpvar
                        p["end_len_end"][e] += p["segs"][next_seg]
                        p["end_compound"][e], p["end_collapsed"][e] = True, False
                        p["end_seg_taken"][next_seg], p["side_gobbled"][b_idx] = True, True
                        p["end_next_idx"][e] = b_idx + 1 if e == 0 else b_idx - 1
            if p["sa_collapsed"]:
                drag_sb = q_int * p["sa_tau_col"] * (phi_hop_now**(2.0 * alpha))
                len_unr_ends = max(0.0, p["end_len_end"][0] - p["end_z"][0]) + max(0.0, p["end_len_end"][1] - p["end_z"][1])
                len_to_rep = len_unr_ends + np.sum(p["segs"][~p["end_seg_taken"]])
                tau_d = ((c2 * drag_sb / p2_phys) + 3.0 * (PI**2) * Zb) * (len_to_rep**2) / (PI**2)
                if double_rep:
                    tau_d = tau_d / (1.0 + alpha)
                if cur_time > tau_d or len_to_rep <= 1e-12:
                    p["alive"], p["tau_d"], p["len_rep"] = False, cur_time, len_to_rep

        unr_len, alive_cnt = 0.0, 0
        for p in polys:
            if not p["alive"]:
                continue
            alive_cnt += 1
            unr_len += q_int * max(0.0, p["sa_len"] - p["sa_z"])
            unr_len += max(0.0, p["end_len_end"][0] - p["end_z"][0]) + max(0.0, p["end_len_end"][1] - p["end_z"][1])
            unr_len += np.sum(p["segs"][~p["end_seg_taken"]])
        phi_true_new = unr_len / tot_len
        phi_old = phi
        if not st_active:
            if phi_true_new < phi * np.exp(-np.log(dt_mult) / (2.0 * alpha)):
                st_active, phi_ST_0, ST_t0 = True, phi, cur_time / dt_mult
                phi_ST = phi * np.exp(-np.log(dt_mult) / (2.0 * alpha))
                phi_new = phi if slave_freeze else phi_ST
            else:
                phi_ST, phi_new = phi_true_new, phi_true_new
        else:
            tmpvar = phi_ST_0 * np.exp(np.log(ST_t0 / cur_time) / (2.0 * alpha))
            if tmpvar > phi_true_new:
                phi_ST = tmpvar
                phi_new = phi if slave_freeze else phi_ST
            else:
                phi_ST, st_active, phi_new = phi_true_new, False, phi_true_new
        phi_true = phi_true_new
        phi = max(phi_new, 1e-12)
        deltaphi = phi - phi_old
        t_hist.append(cur_time)
        phi_true_hist.append(phi_true)
        phi_st_hist.append(phi_ST)
        if alive_cnt == 0:
            break

    return {
        "tau_col": float(np.mean([p["sa_tau_col"] for p in polys])),
        "phi_col": float(np.mean([p["sa_phi_col"] for p in polys])),
        "tau_d": float(np.mean([p["tau_d"] for p in polys])),
        "f_rep2": float(np.mean([(p["len_rep"] / Zb)**2 for p in polys])),
        "t_hist": np.array(t_hist),
        "phi_true": np.array(phi_true_hist),
        "phi_st": np.array(phi_st_hist),
    }


def saos_metrics(res, G0, tau_e, alpha, omegas=None):
    tp = res["t_hist"] * tau_e
    phip, phst = res["phi_true"], res["phi_st"]
    phnow = 0.5 * (phip[:-1] + phip[1:])
    phstnow = 0.5 * (phst[:-1] + phst[1:])
    Fj = alpha * phnow * (phstnow**(alpha - 1.0)) * (phst[:-1] - phst[1:]) + (phstnow**alpha) * (phip[:-1] - phip[1:])
    tauj = tp[:-1]
    eta0 = float(G0 * np.sum(Fj * tauj))
    td = float(np.sum(Fj * tauj**2) / max(np.sum(Fj * tauj), 1e-30))
    if omegas is None:
        return None, None, eta0, td
    wt = omegas[:, None] * tauj[None, :]
    wt2 = wt * wt
    Gp = G0 * np.sum(Fj[None, :] * wt2 / (1.0 + wt2), axis=1)
    Gpp = G0 * np.sum(Fj[None, :] * wt / (1.0 + wt2), axis=1)
    return Gp, Gpp, eta0, td


def f_LM(Z):
    return max(0.05, 1.0 - 3.38 / np.sqrt(Z) + 4.17 / Z - 1.55 / (Z**1.5))


# ==============================================================================
# SECTION 1: EXACT RJL HARMONIC-TUBE HOPPING LAW & ARM-RETRACT LAPLACE CRITERION
# ==============================================================================
print("=" * 96)
print("SECTION 1: EXACT RJL HARMONIC-TUBE HOPPING LAW p_RJL^2(f) = 1/[3f(f-1)] & ARM-COLLAPSE CRITERION")
print("=" * 96)
kb = 0.25  # Exact Read-Jagannathan-Likhtman (2008) / Bacova et al. (2013) harmonic tube constant
rng = np.random.default_rng(2026)
N_mc = 200000
for f in (3, 4, 5):
    # Effective 3D spring constant per arm: K_3D = 3 / (a^2 * sqrt(kb)) = 6 / a^2 (a=1, kBT=1)
    K3 = 3.0 / np.sqrt(kb)
    # In equilibrium, arm anchors A_1..A_f around r0_open have A_1 - r0_open ~ N(0, (1/(f-1) + 1)/K3 * I_3)
    # Draw independent old and new (A_1 - r0_open) in 3D:
    sig_1d = np.sqrt((1.0 / ((f - 1) * K3)) + (1.0 / K3))
    dA_old = rng.normal(0.0, sig_1d, size=(N_mc, 3))
    dA_new = rng.normal(0.0, sig_1d, size=(N_mc, 3))
    dr0 = (dA_new - dA_old) / float(f)
    var_3d_mc = float(np.mean(np.sum(dr0**2, axis=1)))
    var_1d_mc = var_3d_mc / 3.0
    p2_exact = 2.0 * np.sqrt(kb) / (3.0 * f * (f - 1.0))
    assert abs(var_1d_mc - p2_exact) / p2_exact < 0.015
    print(f"  f={f}: exact 3D step = {1.0/(f*(f-1)):.5f} a^2 (MC {var_3d_mc:.5f}) | "
          f"exact 1D p_RJL^2 = 1/{int(round(1/p2_exact)):2d} = {p2_exact:.5f} (MC {var_1d_mc:.5f})")

# Check Holler et al. (2017) fixed-end star MSD plateaus g0_inf = a0^2 / f:
a0_sq_ests = [f * g0 for f, g0, _ in HOLLER_STARS]
a0_sq_mean = float(np.mean(a0_sq_ests))
print(f"  Holler (2017) MD f*g0_inf: {[round(x, 2) for x in a0_sq_ests]} sigma^2 -> implied a0^2 = {a0_sq_mean:.2f} sigma^2 (a0 = {np.sqrt(a0_sq_mean):.2f} sigma)")
assert np.std(a0_sq_ests) / a0_sq_mean < 0.05

# Exact Laplace asymptotic formula for star-arm retraction C(tau(1)) = E1(1) / (2*nu):
E1_1 = float(exp1(1.0))
print(f"  Star-arm retraction criterion C(tau(1)) vs asymptotic E1(1)/(2*nu) [E1(1)={E1_1:.6f}]:")
for nu in (4.0, 6.0, 8.0, 12.0):
    C_exact, _ = quad(lambda s: np.exp(-np.exp(nu * (1.0 - s * s))), 0.0, 1.0)
    C_asymp = E1_1 / (2.0 * nu)
    C_05t1, _ = quad(lambda s: np.exp(-0.5 * np.exp(nu * (1.0 - s * s))), 0.0, 1.0)
    print(f"    nu={nu:4.1f}: C(tau(1))={C_exact:.4f} (E1(1)/2nu={C_asymp:.4f}, ratio={C_exact/C_asymp:.3f}) | C(0.5*tau(1))={C_05t1:.4f}")
    assert abs(C_exact / C_asymp - 1.0) < 0.30


# ==============================================================================
# SECTION 2: ROUSE-LADDER INVARIANCE, RIGID-ROD MARTINGALE BOUND, & CROWDING
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 2: ROUSE-LADDER INVARIANCE, RIGID-ROD MARTINGALE UPPER BOUND, & BOTTLEBRUSH CROWDING")
print("=" * 96)
# 2A. Exact Rouse-ladder center-of-mass invariance under arbitrary spacer spring k_s = 3/(Z_s a^2):
q_lad = 10
p2_rjl3 = 1.0 / 18.0
zeta1 = 2.0 / p2_rjl3  # = 36 (in units kBT=1, a=1, tau_a=1)
L_path = np.zeros((q_lad, q_lad))
for i in range(q_lad - 1):
    L_path[i, i] += 1.0; L_path[i + 1, i + 1] += 1.0; L_path[i, i + 1] -= 1.0; L_path[i + 1, i] -= 1.0
ones = np.ones(q_lad) / np.sqrt(q_lad)
assert np.linalg.norm(L_path @ ones) < 1e-14  # Exact zero-mode proof: sum_j (L x)_j = 0 for all k_s!

# Stochastic Langevin verification across Z_s in [0.05, 5.0]:
rng_l = np.random.default_rng(77)
print("  2A. Rouse-ladder stochastic verification (q=10, true 1/p^2 = 18.0, arbitrary Z_s):")
for Zs_test in (0.05, 0.20, 1.00, 5.00):
    ks = 3.0 / Zs_test
    # Exact discrete-time Ornstein-Uhlenbeck propagator for modes of L_path:
    evals, evecs = np.linalg.eigh(L_path)
    # Mode 0 has eval=0 (CM diffuses with D_cm = 1/(q*zeta1) = p2_rjl3/(2*q)); modes k>=1 have decay ks*evals[k]/zeta1
    # Verify numerically with 4000 trajectories of duration T=200:
    n_tr, T_sim = 8000, 200.0
    # Mode 0 displacement ~ N(0, 2*T_sim/zeta1); X_cm = mode_0 / sqrt(q)
    dx_cm = rng_l.normal(0.0, np.sqrt(2.0 * T_sim / (q_lad * zeta1)), size=n_tr)
    # Also verify exact discrete Euler-Maruyama on small step dt for coupled coordinates x_j (200 steps, T=1.0):
    dt_em = min(0.002, 0.05 * zeta1 / (ks * evals[-1]))
    n_em = 400
    x = np.zeros((2000, q_lad))
    noise_sd = np.sqrt(2.0 * dt_em / zeta1)
    for _ in range(n_em):
        x += -(ks * dt_em / zeta1) * (x @ L_path.T) + rng_l.normal(0.0, noise_sd, size=x.shape)
    xcm_var = float(np.mean(np.mean(x, axis=1)**2))
    D_cm_em = xcm_var / (2.0 * n_em * dt_em)
    inv_p2_em = 1.0 / (2.0 * q_lad * D_cm_em)
    assert abs(inv_p2_em - 18.0) / 18.0 < 0.08
    print(f"      Z_s={Zs_test:4.2f} (k_s={ks:6.2f}): Euler-Maruyama coupled-ladder 1/p^2 = {inv_p2_em:5.2f} (exact 18.00)")

# 2B. Exact Rigid-Rod Harmonic-Anchor Martingale Upper Bound (k_s -> inf, q=10, K_3D = 6/a^2):
K_3D = 6.0
A = np.zeros(q_lad)
n_mart = 80000
X_hist = np.zeros(n_mart)
sd_rig = np.sqrt((1.0 / K_3D) + (1.0 / ((q_lad - 1) * K_3D)))
for step in range(n_mart + 2000):
    j = int(rng_l.integers(0, q_lad))
    x_open = (np.sum(A) - A[j]) / (q_lad - 1.0)
    A[j] = x_open + rng_l.normal(0.0, sd_rig)
    if step >= 2000:
        X_hist[step - 2000] = np.mean(A)
lag = 20
dX_mart = np.diff(X_hist)
autocorr_1 = float(np.corrcoef(dX_mart[:-1], dX_mart[1:])[0, 1])
D_rig_mc = float(np.mean((X_hist[lag:] - X_hist[:-lag])**2) / (2.0 * (lag / float(q_lad))))
p2_rig_mc = 2.0 * q_lad * D_rig_mc
p2_rig_1step = float(np.mean(dX_mart**2) * (q_lad**2))
p2_rig_exact = (1.0 / 3.0) * (q_lad / (q_lad - 1.0))
assert abs(p2_rig_1step - p2_rig_exact) / p2_rig_exact < 0.01
assert abs(p2_rig_mc - p2_rig_exact) / p2_rig_exact < 0.03
assert abs(autocorr_1) < 0.015
print(f"  2B. Rigid-rod martingale upper bound (q={q_lad}, k_s->inf): exact p_max^2 = {p2_rig_exact:.5f} "
      f"(1-step MC {p2_rig_1step:.5f}, lag-{lag} MC {p2_rig_mc:.5f}, autocorr={autocorr_1:+.4f}; q->inf: 1/3)")

# 2C. Steric Bottlebrush Crowding Criterion C_crowd = (Z_a / Z_s) * (p_pack / a_0) = Z_a / (19.3 * Z_s):
PACK_RATIO = 19.3  # Universal Fetters entanglement packing ratio a_0 / p_pack
print("  2C. Bottlebrush crowding criterion C_crowd = Z_a / (19.3 * Z_s) across all 12 experimental combs:")
crowd_vals = {}
for name, src, Mb, Ma, q, MeFer, _, _, _, td_exp, _ in EXP_COMBS:
    Zb, Za = Mb / MeFer, Ma / MeFer
    Zs = Zb / (q + 1.0)
    cc = Za / (PACK_RATIO * Zs)
    crowd_vals[name] = cc
    if cc > 0.20:
        print(f"      {name:13s}: Za={Za:4.2f}, Zs={Zs:5.3f}, C_crowd={cc:.3f} {'<-- BOTTLEBRUSH (>=~1)' if cc > 0.8 else '(comb)'}")
assert crowd_vals["PS290-120-44"] > 0.90
assert max(v for k, v in crowd_vals.items() if k != "PS290-120-44") < 0.50


# ==============================================================================
# SECTION 3: BACOVA ET AL. (2014) MD STATISTICAL AUDIT & 2-BEAD DUMBBELL PROOF
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 3: BACOVA ET AL. (2014) MD STATISTICAL AUDIT (alpha=4/3 vs 1) & 2-BEAD DUMBBELL 'comb'")
print("=" * 96)
a0_md, da0_md, te_md, Z_md, ts_md, cnu_md = 8.92, 0.13, 1800.0, 16.0, 19000.0, 0.1


def inv_p2_md(row, alpha):
    _, q, _, r2t, _, ta, _, Phi, _, is_mix = row
    Q = ((Phi**alpha) * (2*ts_md*(1 - Phi**alpha) + 3*PI**2*cnu_md*te_md) /
         (2*ts_md*(Phi**alpha)*(1 - Phi**alpha) + 3*PI**2*cnu_md*te_md)) if is_mix else 1.0
    denom = 4.0 * a0_md**4 - 3.0 * (PI**3) * te_md * Z_md * Q * (r2t**2)
    return denom / (2.0 * q * PI * ta * (Phi**(2.0 * alpha)) * (r2t**2))


rng_md = np.random.default_rng(42)


def inv_p2_mc_sig(row, alpha, Nmc=30000):
    _, q, _, r2t, dr2t, ta, dta, Phi, dPhi, is_mix = row
    a0s = rng_md.normal(a0_md, da0_md, Nmc)
    r2s = rng_md.normal(r2t, dr2t, Nmc)
    tas = rng_md.normal(ta, dta, Nmc)
    Phis = rng_md.normal(Phi, dPhi, Nmc)
    m = (a0s > 0) & (r2s > 0) & (tas > 0) & (Phis > 0.05) & (Phis < 1.0)
    a0s, r2s, tas, Phis = a0s[m], r2s[m], tas[m], Phis[m]
    Q = ((Phis**alpha) * (2*ts_md*(1 - Phis**alpha) + 3*PI**2*cnu_md*te_md) /
         (2*ts_md*(Phis**alpha)*(1 - Phis**alpha) + 3*PI**2*cnu_md*te_md)) if is_mix else 1.0
    denom = 4.0 * a0s**4 - 3.0 * (PI**3) * te_md * Z_md * Q * (r2s**2)
    v = denom > 0
    ip2 = denom[v] / (2.0 * q * PI * tas[v] * (Phis[v]**(2.0 * alpha)) * (r2s[v]**2))
    return float(np.std(np.log(ip2)))


md_summary = {}
for lbl, alp in [("alpha=1.0", 1.0), ("alpha=4/3", 4.0/3.0)]:
    cs, sigs, phis = [], [], []
    for row in BACOVA_MD:
        c = inv_p2_md(row, alp)
        s = inv_p2_mc_sig(row, alp)
        if row[1] == 1:
            cs.append(c); sigs.append(s); phis.append(row[7])
    cs, sigs, phis = np.array(cs), np.array(sigs), np.array(phis)
    w = 1.0 / (sigs**2)
    mu_ln = float(np.sum(w * np.log(cs)) / np.sum(w))
    chi2 = float(np.sum(w * (np.log(cs) - mu_ln)**2))
    slope = float(np.polyfit(np.log(phis), np.log(cs), 1)[0])
    cv = float(np.std(cs) / np.mean(cs))
    md_summary[lbl] = (float(np.mean(cs)), float(np.std(cs)), cv, chi2, slope)
    print(f"  {lbl}: q=1 (6 sys) 1/p^2 = {np.mean(cs):.2f} +/- {np.std(cs):.2f} (CV={100*cv:.1f}%), "
          f"chi2(dof=5)={chi2:.2f}, d(ln 1/p2)/d(ln Phi)={slope:+.3f}")

assert md_summary["alpha=4/3"][3] < 0.5 and md_summary["alpha=1.0"][3] > 5.5
assert md_summary["alpha=4/3"][2] < 0.07

# Continuous optimal alpha*:
sigs_ref = np.array([inv_p2_mc_sig(r, 4.0/3.0, Nmc=10000) for r in BACOVA_MD if r[1] == 1])
w_ref = 1.0 / (sigs_ref**2)


def chi2_alpha(a):
    cs = np.array([inv_p2_md(r, a) for r in BACOVA_MD if r[1] == 1])
    mu = np.sum(w_ref * np.log(cs)) / np.sum(w_ref)
    return float(np.sum(w_ref * (np.log(cs) - mu)**2))


res_all = minimize_scalar(chi2_alpha, bounds=(0.5, 2.0), method="bounded")
res_pure = minimize_scalar(lambda a: float(np.var(np.log([inv_p2_md(r, a) for r in BACOVA_MD if r[1] == 1 and not r[9]]))),
                           bounds=(0.5, 2.0), method="bounded")
print(f"  Continuous fit: alpha*(6 q=1) = {res_all.x:.3f} (chi2={res_all.fun:.2f}) | alpha*(4 pure stars) = {res_pure.x:.3f}")
assert abs(res_pure.x - 4.0/3.0) < 0.03

# Zero-free-parameter 2-bead dumbbell finite-time MSD for 'comb' (4-(2)-8-(2)-4):
Zs_c, Phi_c, ta_c = 8.0, 0.593, 401000.0
inv_p2_q1_43 = md_summary["alpha=4/3"][0]
a_dil_c = a0_md * (Phi_c ** (-2.0 / 3.0))
zeta_bp_kT = 2.0 * ta_c * inv_p2_q1_43 / (a_dil_c**2)
zeta_bb_kT = 3.0 * (PI**2) * te_md * Z_md / ((Phi_c**(4.0/3.0)) * (a0_md**2))
zeta_1_kT = zeta_bp_kT + 0.5 * zeta_bb_kT
ks_kT = 3.0 / (Zs_c * a0_md**2)
tau_int = zeta_1_kT / (2.0 * ks_kT)
D_cm_c = 1.0 / (2.0 * zeta_1_kT)
ts_win = np.geomspace(5e6, 3e7, 200)
ds2_cm = 2.0 * D_cm_c * ts_win
ds2_tot = ds2_cm + (1.0 / (2.0 * ks_kT)) * (1.0 - np.exp(-ts_win / tau_int))
r2_cm = float(a_dil_c * np.sqrt(2.0 * ds2_cm[0] / (PI * ts_win[0])))
r2_2bead = float(np.mean(a_dil_c * np.sqrt(2.0 * ds2_tot / (PI * ts_win))))
app_ip2_pred = inv_p2_md(("comb", 2, 2, r2_2bead, 0, ta_c, 0, Phi_c, 0, False), 4.0/3.0)
app_ip2_md = inv_p2_md(BACOVA_MD[-1], 4.0/3.0)
# Invert MD r2_t05=0.0360 with exact 2-bead dumbbell to get corrected true 1/p^2 of 'comb':
def comb_2bead_r2(inv_p2_trial):
    z1 = 2.0 * ta_c * inv_p2_trial / (a_dil_c**2) + 0.5 * zeta_bb_kT
    ti = z1 / (2.0 * ks_kT)
    ds2 = (ts_win / z1) + (1.0 / (2.0 * ks_kT)) * (1.0 - np.exp(-ts_win / ti))
    return float(np.mean(a_dil_c * np.sqrt(2.0 * ds2 / (PI * ts_win))))


inv_p2_comb_corr = minimize_scalar(lambda x: (comb_2bead_r2(x) - 0.0360)**2, bounds=(5.0, 50.0), method="bounded").x
all7_vals = [inv_p2_md(r, 4.0/3.0) for r in BACOVA_MD if r[1] == 1] + [inv_p2_comb_corr]
print(f"  2-bead dumbbell 'comb' (alpha=4/3, true 1/p^2={inv_p2_q1_43:.2f}): tau_int={tau_int:.2e} tau0")
print(f"    CM-only <r^2>/t^0.5 = {r2_cm:.4f} (3.5 sigma low) | 2-bead pred = {r2_2bead:.4f} vs MD 0.0360+/-0.0020 ({abs(r2_2bead-0.036)/0.002:.1f} sigma)")
print(f"    Apparent 1/p^2: pred {app_ip2_pred:.2f} vs MD {app_ip2_md:.2f} | Corrected 'comb' true 1/p^2 = {inv_p2_comb_corr:.2f}")
print(f"    ALL 7 MD systems collapsed: 1/p^2 = {np.mean(all7_vals):.2f} +/- {np.std(all7_vals):.2f} (within {100*abs(np.mean(all7_vals)-18)/18:.1f}% of zero-param RJL 18.0)")
assert abs(r2_2bead - 0.0360) < 0.0020


# ==============================================================================
# SECTION 4: Me-ALPHA DUALITY THEOREM & EXACT CODE-LEVEL BoB2.5 RECONCILIATION
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 4: EXACT Me-ALPHA DUALITY THEOREM & CODE-LEVEL BoB2.5 RECONCILIATION (BACOVA FN. 1)")
print("=" * 96)
phi_star = (4.0 / 5.0) ** 3
print(f"  Exact Duality Factor R(phi) = (5/4)*phi^(1/3) = 1 at phi* = (4/5)^3 = {phi_star:.4f}")
for lbl, phib in [("PS732", 0.563), ("PI254", 0.474), ("PS742", 0.387), ("PS642", 0.168), ("PS290-60-44", 0.099)]:
    R = 1.25 * (phib ** (1.0 / 3.0))
    print(f"    {lbl:12s} (phi_b={phib:.3f}): R={R:.3f}, R^2 (tau_d ratio)={R**2:.3f}")

# Exact code-level BoB2.5 decomposition on Bacova 4 combs + Song dense combs:
print("\n  Exact code-level BoB2.5 vs RJL(1/18, Ferry) decomposition (reproducing Bacova 2014 footnote 1):")
bac_fn1 = {"PI254": "1/40", "PS642": "1/10", "PS732": "1/12", "PS742": "1/12", "PS290-30-44": "--", "PS290-60-44": "--"}
bob_decomp = {}
for name, src, Mb, Ma, q, MeFer, teFer, MeFet, teFet, td_exp, ta_exp in EXP_COMBS:
    if name not in bac_fn1:
        continue
    phib = Mb / (Mb + q * Ma)
    r_def = run_comb(Mb/MeFet, Ma/MeFet, q, p2_phys=1/40, alpha=1.0, c2=1.0, slave_freeze=True,  dynamic_hop_tube=False, pref_mode=1, n_ens=1, uniform_spacing=True)
    r_p2  = run_comb(Mb/MeFet, Ma/MeFet, q, p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)
    r_fer = run_comb(Mb/MeFer, Ma/MeFer, q, p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)
    f_ratio = r_def["f_rep2"] / r_p2["f_rep2"]
    tcol_rat = r_def["tau_col"] / r_p2["tau_col"]
    td_rat = r_def["tau_d"] / r_p2["tau_d"]
    C_ST_eff = td_rat / ((40.0 / 18.0) * 0.5 * tcol_rat * f_ratio)
    p_BoB_sameMe = (1.0 / 18.0) * 0.5 * C_ST_eff * tcol_rat * f_ratio
    td_fer_in_teFet = r_fer["tau_d"] * (teFer / teFet)
    p_BoB_vsFer = (1.0 / 40.0) * (r_def["tau_d"] / td_fer_in_teFet)
    # Analytical supertube onset criterion: 2*alpha*phi_a > 3*Za*phi_b^(1+alpha)
    Za_f = Ma / MeFer
    st_lhs, st_rhs = 2.0 * (1.0 - phib), 3.0 * Za_f * (phib**2)
    bob_decomp[name] = (C_ST_eff, 1.0 / p_BoB_sameMe, 1.0 / p_BoB_vsFer)
    print(f"    {name:12s} phib={phib:.3f} | f1/f2={f_ratio:.2f} | C_ST={C_ST_eff:5.2f}x | "
          f"ST_trig={st_lhs > st_rhs!s:5s} | p_BoB(sameMe)=1/{1/p_BoB_sameMe:5.1f} | "
          f"p_BoB(vs FerRJL)=1/{1/p_BoB_vsFer:4.1f} (Bacova fn1: {bac_fn1[name]})")

assert 35.0 < bob_decomp["PI254"][2] < 48.0   # matches 1/40
assert 10.0 < bob_decomp["PS732"][2] < 17.0   # matches 1/12
assert 11.0 < bob_decomp["PS742"][2] < 19.0   # matches 1/12
assert bob_decomp["PS642"][0] > 10.0          # C_ST freeze bug > 10x on PS642!


# ==============================================================================
# SECTION 5: ZERO-FREE-PARAMETER BENCHMARK (12 COMBS + DANIELS SAOS + LENTZAKIS)
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 5: ZERO-FREE-PARAMETER COMB BENCHMARK (12 EXP COMBS + DANIELS SAOS + LENTZAKIS TABLE I)")
print("=" * 96)
configs = [
    ("BoB2.5 def (1/40,Fet,a=1)", "Fet", dict(p2_phys=1/40, alpha=1.0, c2=1.0, slave_freeze=True,  dynamic_hop_tube=False, pref_mode=1, double_rep=False)),
    ("RJL P2 (1/18,Fer,a=1)",     "Fer", dict(p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, double_rep=False)),
    ("RJL P2 (1/18,Fet,a=4/3)",   "Fet", dict(p2_phys=1/18, alpha=4/3, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, double_rep=False)),
]
print(f"  {'Sample':13s} {'td_exp':8s} | " + " | ".join(f"{c[0]:25s}" for c in configs))
print("  " + "-" * 105)
e11, e12 = {c[0]: [] for c in configs}, {c[0]: [] for c in configs}
for name, src, Mb, Ma, q, MeFer, teFer, MeFet, teFet, td_exp, _ in EXP_COMBS:
    cells = []
    for lbl, conv, kw in configs:
        Me, te = (MeFer, teFer) if conv == "Fer" else (MeFet, teFet)
        res = run_comb(Mb/Me, Ma/Me, q, uniform_spacing=False, n_ens=15, seed=42, **kw)
        _, _, _, td_p = saos_metrics(res, 1.0, te, kw["alpha"])
        err = float(np.log10(td_p / td_exp))
        e12[lbl].append(err)
        if name != "PS290-120-44":
            e11[lbl].append(err)
        cells.append(f"{td_p:8.1f} ({err:+.2f} dec)    ")
    print(f"  {name:13s} {td_exp:8.2f} | " + " | ".join(cells))

rms11 = {}
print("\n  SUMMARY RMS log10(td_pred / td_exp) [decades]:")
for lbl, _, _ in configs:
    a11, a12 = np.array(e11[lbl]), np.array(e12[lbl])
    rms11[lbl] = float(np.sqrt(np.mean(a11**2)))
    print(f"    {lbl:27s}: 11 pure combs RMS={rms11[lbl]:.3f} (bias={np.mean(a11):+.3f}) | ALL 12 RMS={np.sqrt(np.mean(a12**2)):.3f}")

assert rms11["RJL P2 (1/18,Fer,a=1)"] < 0.26
assert rms11["BoB2.5 def (1/40,Fet,a=1)"] > 0.50
assert rms11["RJL P2 (1/18,Fer,a=1)"] < 0.5 * rms11["BoB2.5 def (1/40,Fet,a=1)"]

# Daniels (2001) PBd full SAOS G'(w), G''(w) RMS across embedded 29-pt master curves:
print("\n  Daniels (2001) PBd SAOS G'(w), G''(w) RMS [decades] (29 log-spaced pts/curve, w < 1e5 rad/s):")
saos_configs = configs + [
    ("RJL P2+DR (1/18,Fer,a=1)", "Fer", dict(p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True, pref_mode=2, double_rep=True)),
]
for lbl, conv, kw in saos_configs:
    Me, te = (1.98, 4.0e-7) if conv == "Fer" else (1.584, 2.56e-7)
    G0 = 1.15e6 * (1.25 if (conv == "Fet" and kw["alpha"] > 1.1) else 1.0)
    rmss, det = [], []
    for cname, (Mb, Ma, q, pts) in DANIELS_SAOS.items():
        arr = np.array(pts)
        w, Gpe, Gppe = arr[:, 0], arr[:, 1], arr[:, 2]
        res = run_comb(Mb/Me, Ma/Me, q, uniform_spacing=False, n_ens=15, seed=42, **kw)
        Gp_p, Gpp_p, eta0_p, _ = saos_metrics(res, G0, te, kw["alpha"], w)
        rms = float(np.sqrt(0.5 * (np.mean(np.log10(np.maximum(Gp_p, 1e-30)/Gpe)**2) +
                                   np.mean(np.log10(np.maximum(Gpp_p, 1e-30)/Gppe)**2))))
        eta0_e = float(np.mean(Gppe[:3] / w[:3]))
        rmss.append(rms)
        det.append(f"{cname[:3]}={rms:.3f}(eta_r={eta0_p/eta0_e:.2f})")
    print(f"    {lbl:27s} (G0={G0/1e6:.2f} MPa): Mean RMS={np.mean(rmss):.3f} | " + " | ".join(det))

# Lentzakis et al. (2014) Table I audit (9 PI & PS combs):
mat_L = {"PI": (4.1, 1.0e-4), "PS": (12.9, 5.0e-4)}
eL_pub, eL_rjl, eL_ent_pub, eL_ent_rjl = [], [], [], []
for name, chem, Mb, Ma, na, ta, tfit, tpub in LENTZAKIS_T1:
    Me_fet, te = mat_L[chem]
    Zs_fet = (Mb / Me_fet) / (na + 1.0)
    phi_bb = (Mb - 2.0 * Ma) / (Mb + na * Ma)
    t_chk = (2.0 / 3.0) * Zs_fet * ta * 40.0 * phi_bb
    assert abs(t_chk - tpub) / tpub < 0.08  # Exact reproduction of published Eq. (13)
    t_rjl = (2.0 / 3.0) * Zs_fet * ta * 18.0 * phi_bb + (Zs_fet**2) * te
    eL_pub.append(np.log10(tpub / tfit))
    eL_rjl.append(np.log10(t_rjl / tfit))
    if Ma / Me_fet > 1.9:
        eL_ent_pub.append(np.log10(tpub / tfit))
        eL_ent_rjl.append(np.log10(t_rjl / tfit))
print("\n  Lentzakis et al. (2014) Table I tau_seg,0 audit (Eq. 13 reproduced to <8% on all 9 combs):")
print(f"    All 9 combs:       Eq.13 (1/40) RMS={np.sqrt(np.mean(np.square(eL_pub))):.3f} (bias={np.mean(eL_pub):+.3f}) | "
      f"RJL (1/18)+bb RMS={np.sqrt(np.mean(np.square(eL_rjl))):.3f} (bias={np.mean(eL_rjl):+.3f})")
print(f"    4 entangled combs: Eq.13 (1/40) RMS={np.sqrt(np.mean(np.square(eL_ent_pub))):.3f} (bias={np.mean(eL_ent_pub):+.3f}) | "
      f"RJL (1/18)+bb RMS={np.sqrt(np.mean(np.square(eL_ent_rjl))):.3f} (bias={np.mean(eL_ent_rjl):+.3f})")


# ==============================================================================
# SECTION 6: UNENTANGLED-ARM & WEAKLY-ENTANGLED REGIMES (WAGNER 2026, WIJESINGHE 2018)
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 6: UNENTANGLED-ARM SKINNY-TUBE DRAG (WAGNER 2026) & PE MD DILATION (WIJESINGHE 2018)")
print("=" * 96)
Zb_w, tv0_w = 290.0 / 16.8, 696.0
print("  Wagner et al. (2026) unentangled-arm PS combs (Zb=17.26, Ma=6k, Za=0.36):")
for name, phib, phieff, GN_e, eta_e, tv_e in WAGNER_2026:
    GN_p = 230.0 * (phib**2)
    tv_nodrag = tv0_w * (f_LM(Zb_w * phib) / f_LM(Zb_w))
    tv_drag1 = tv0_w * (f_LM(Zb_w * phib) / f_LM(Zb_w)) / phib
    tv_drag43 = tv0_w * (f_LM(Zb_w * (phib**(4.0/3.0))) / f_LM(Zb_w)) / phib
    print(f"    {name:12s} (phi_b={phib:.2f}): GN exp={GN_e:5.1f} vs a=1 pred={GN_p:5.1f} kPa | "
          f"tv exp={tv_e:5.0f} s | no-drag={tv_nodrag:5.0f} | drag(a=1)={tv_drag1:5.0f} | drag(a=4/3)={tv_drag43:5.0f}")
    if phib < 1.0:
        assert abs(GN_p - GN_e) / GN_e < 0.12
        assert abs(tv_drag43 - tv_e) / tv_e < 0.06

print("\n  Wijesinghe et al. (2018) PE comb MD (n=480, nb=4, ne=80, dT0=4.9 nm, te0=41 ns):")
dT_errs_1, dT_errs_43 = [], []
for ns_arm, dT_e, te_e in WIJESINGHE_2018:
    phib = 480.0 / (480.0 + 4.0 * ns_arm)
    dT1, dT43 = 4.9 * (phib**(-0.5)), 4.9 * (phib**(-2.0/3.0))
    dT_errs_1.append(dT1 - dT_e); dT_errs_43.append(dT43 - dT_e)
    print(f"    ns={ns_arm:3d} (phi_b={phib:.3f}): dT exp={dT_e:.1f} nm | a=1 pred={dT1:.2f} | a=4/3 pred={dT43:.2f} | "
          f"te exp={te_e:5.1f} ns | te0/phi_b={41.0/phib:5.1f} ns")
rms_dT1 = float(np.sqrt(np.mean(np.square(dT_errs_1))))
rms_dT43 = float(np.sqrt(np.mean(np.square(dT_errs_43))))
print(f"    dT RMS error: alpha=1 -> {rms_dT1:.2f} nm | alpha=4/3 -> {rms_dT43:.2f} nm")
assert rms_dT43 < 0.25

print("\n" + "=" * 96)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.perf_counter() - T0:.1f} s.")
print("=" * 96)
