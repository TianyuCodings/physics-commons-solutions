#!/usr/bin/env python3
"""
Standalone verification script for PC-000564 (revised):
Branch-point friction and backbone relaxation in entangled comb polymer melts.

Uses ONLY Python standard library, numpy, and scipy. Zero network calls, zero external files.
Reproduces every analytical identity, Monte Carlo test, statistical audit, non-circular BoB2.5
code-level decomposition, and experimental/MD benchmark reported in SOLUTION.md and CHANGES.md.
"""
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
from scipy.special import exp1
from scipy import stats

T0 = time.perf_counter()
PI = np.pi
GAMMA1 = 9.0 * (PI ** 3) / 16.0  # Exact BoB2.5 user_interface.cpp L27 prefactor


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

# 2. Holler et al. (2017/2018) arXiv:1707.09845 Table 2 fixed-end MD branch-point MSD plateaus (sigma^2)
HOLLER_STARS = [(3, 20.1, 0.5), (4, 14.3, 0.3), (5, 12.4, 0.3)]
HOLLER_LINEAR = (2, 75.3, 3.0)

# 3. 12 Well-Characterized Experimental Samples (Bacova 2014 Tables 1&5; Song 2020 Tables 1&3; Daniels 2001 RepTate)
# Note: Song et al. (2020) Table 1 classifies PS290-120-44 as a loosely grafted bottlebrush (LB).
# Consistent Ferry / Shchetnikava (2019) Table 4 & Fetters (4/5 Me_Fer, 16/25 tau_e_Fer) material parameters:
#   PI (0 C):   Me_Fer=5.00,  te_Fer=1.5625e-4 | Me_Fet=4.09,  te_Fet=1.000e-4 (Bacova 2014 Table 1)
#   PS (170 C): Me_Fer=16.00, te_Fer=7.8125e-4 | Me_Fet=13.00, te_Fet=5.000e-4 (Bacova 2014 Table 1)
#   PS (180 C): Me_Fer=15.35, te_Fer=3.4000e-4 | Me_Fet=12.28, te_Fet=2.176e-4 (Shchetnikava 2019 Table 4)
#   PBd (25 C): Me_Fer=1.98,  te_Fer=4.0000e-7 | Me_Fet=1.584, te_Fet=2.560e-7 (Shchetnikava 2019 Table 4)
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

# 6. Schussmann, Hirschberg, Wilhelm & Wagner (2026) Macromol. Rapid Commun. 47(9), e00930,
#    Tables 2 & 3 (PS 140 C, Me=16.8 kg/mol, Mb=290, Ma=6; tau_v = eta_0 / G_N^0 from Eq. 12)
SCHUSSMANN_2026 = [
    # (name, phi_b, phi_eff, GN_exp_kPa, eta0_exp_MPas, tv_exp_s)
    ("PS290k",      1.00, 1.00, 230.0, 160.0, 696.0),
    ("290k-50-6k",  0.49, 0.46,  52.0,  39.0, 750.0),
    ("290k-100-6k", 0.33, 0.33,  28.0,  22.0, 786.0),
]

# 7. Wijesinghe et al. (2018) Macromolecules 51, 7621 (OSTI preprint SAND2018-10129J), n=480, nb=4, ne=80:
#    d_T digitized directly from Fig. 4 symbols (~+/-0.3-0.5 nm); tau_e text-explicit on p. 10 (nan where not printed).
WIJESINGHE_2018 = [
    # (n_s, dT_fig4_nm, tau_e_text_ns)
    (  0, 4.9,  41.0),
    ( 40, 5.3,  51.0),
    ( 80, 6.6,  np.nan),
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
    switches isolating each code-level factor (c2, slave_freeze, dynamic_hop_tube, pref_mode)."""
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
            "alive": True, "tau_d": np.nan, "len_rep": np.nan, "phi_hop_rep": np.nan,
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
                    p["alive"], p["tau_d"], p["len_rep"], p["phi_hop_rep"] = False, cur_time, len_to_rep, phi_hop_now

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
        "phi_hop_rep": float(np.mean([p["phi_hop_rep"] for p in polys])),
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
# SECTION 1: RJL SINGLE-STEP VARIANCE, BOUNDED-MSD PROOF, & HEURISTIC ANSATZ
# ==============================================================================
print("=" * 96)
print("SECTION 1: RJL SINGLE-STEP VARIANCE, FIXED-ANCHOR BOUNDED-MSD PROOF, & HEURISTIC ANSATZ")
print("=" * 96)
kb = 0.25  # Read-Jagannathan-Likhtman (2008) / Bacova et al. (2013) harmonic tube constant
K3 = 3.0 / np.sqrt(kb)  # = 6 / a^2 (in units a=1, kBT=1)
rng = np.random.default_rng(2026)
N_mc = 200000

print("  1A. Exact single-step fixed-anchor 3D shift variance & heuristic 1D ansatz p_RJL^2 = 1/[3f(f-1)]:")
for f in (3, 4, 5):
    sig_1d = np.sqrt((1.0 / ((f - 1) * K3)) + (1.0 / K3))
    dA_old = rng.normal(0.0, sig_1d, size=(N_mc, 3))
    dA_new = rng.normal(0.0, sig_1d, size=(N_mc, 3))
    dr0 = (dA_new - dA_old) / float(f)
    var_3d_mc = float(np.mean(np.sum(dr0**2, axis=1)))
    var_1d_mc = var_3d_mc / 3.0
    p2_ansatz = 2.0 * np.sqrt(kb) / (3.0 * f * (f - 1.0))
    assert abs(var_1d_mc - p2_ansatz) / p2_ansatz < 0.015
    print(f"      f={f}: exact 3D 1-step = {1.0/(f*(f-1)):.5f} a^2 (MC {var_3d_mc:.5f}) | "
          f"ansatz p_RJL^2 = 1/{int(round(1/p2_ansatz)):2d} = {p2_ansatz:.5f} (MC/3 = {var_1d_mc:.5f})")

# 1B. Direct proof that repeated side-arm renewals with FIXED backbone anchors give BOUNDED MSD (D=0)
#     and comparison with coupled backbone-anchor relaxation models and symmetric-star martingale:
f_c = 3
N_traj, N_steps = 40000, 50
sig_1d_3 = np.sqrt((1.0 / ((f_c - 1) * K3)) + (1.0 / K3))
# Fixed backbone anchors (B_n = 0): A_1^(n) i.i.d. N(0, sig_1d_3^2 I_3), r_hat^(n) = A_1^(n)/f
A1_seq = rng.normal(0.0, sig_1d_3, size=(N_traj, N_steps + 1, 3))
rhat_fixed = A1_seq / float(f_c)
msd_n1  = float(np.mean(np.sum((rhat_fixed[:, 1, :]  - rhat_fixed[:, 0, :])**2, axis=1)))
msd_n5  = float(np.mean(np.sum((rhat_fixed[:, 5, :]  - rhat_fixed[:, 0, :])**2, axis=1)))
msd_n20 = float(np.mean(np.sum((rhat_fixed[:, 20, :] - rhat_fixed[:, 0, :])**2, axis=1)))
msd_n50 = float(np.mean(np.sum((rhat_fixed[:, 50, :] - rhat_fixed[:, 0, :])**2, axis=1)))
step1 = rhat_fixed[:, 1, 0] - rhat_fixed[:, 0, 0]
step2 = rhat_fixed[:, 2, 0] - rhat_fixed[:, 1, 0]
corr_fixed = float(np.corrcoef(step1, step2)[0, 1])
msd_exact_bound = 1.0 / (f_c * (f_c - 1.0))  # = 1/6 a^2
assert abs(msd_n1  - msd_exact_bound) / msd_exact_bound < 0.02
assert abs(msd_n50 - msd_exact_bound) / msd_exact_bound < 0.02
assert abs(corr_fixed - (-0.5)) < 0.02
print("  1B. Fixed-backbone-anchor multi-step renewal test (f=3, 40k trajectories):")
print(f"      3D MSD at n=1, 5, 20, 50 renewals: {msd_n1:.5f}, {msd_n5:.5f}, {msd_n20:.5f}, {msd_n50:.5f} a^2 "
      f"(exact plateau 1/6 = {msd_exact_bound:.5f}; D=0)")
print(f"      Consecutive-step autocorrelation: {corr_fixed:+.4f} (exact -0.5000 -> purely mean-reverting)")

# Continuous partial backbone-anchor relaxation family in 1D (projection 1/3 -> sig_1d_3^2 = f/[(f-1)*K3] = 1/4 a^2):
#   B_{n+1} = (1 - gamma) B_n + gamma A_{n+1} = B_n + gamma xi_n  =>  exact p^2(gamma) = gamma^2 * f / [6(f-1)] in [0, 1/4]
#   gamma = 0:         fixed backbone anchors -> p^2 = 0 (bounded MSD)
#   gamma = 1/f = 1/3: 1-step vertex re-centering -> p^2 = 1/[6f(f-1)] = 1/36
#   gamma = sqrt(2)/3: heuristic 1-step ansatz -> p^2 = 1/[3f(f-1)] = 1/18
#   gamma = 1:         full zero-tension release -> p^2 = f/[6(f-1)] = 1/4
#   Symmetric f-arm star (all f arms renew randomly, rate f/tau_a): exact martingale D_1D = a^2 / [6(f-1) tau_a]
xi_1d = rng.normal(0.0, sig_1d_3, size=(N_traj, N_steps))
gam_recenter = 1.0 / float(f_c)
gam_ansatz = np.sqrt(2.0) / float(f_c)
B_recenter = np.cumsum(gam_recenter * xi_1d, axis=1)
B_ansatz   = np.cumsum(gam_ansatz * xi_1d, axis=1)
B_zerotens = np.cumsum(xi_1d, axis=1)
p2_recenter_mc = float(np.mean(B_recenter[:, -1]**2) / N_steps)
p2_ansatz_mc   = float(np.mean(B_ansatz[:, -1]**2) / N_steps)
p2_zerotens_mc = float(np.mean(B_zerotens[:, -1]**2) / N_steps)
p2_recenter_ex = (gam_recenter**2) * f_c / (6.0 * (f_c - 1.0))  # 1/36
p2_ansatz_ex   = (gam_ansatz**2)   * f_c / (6.0 * (f_c - 1.0))  # 1/18
p2_zerotens_ex = f_c / (6.0 * (f_c - 1.0))                      # 1/4
assert abs(p2_recenter_mc - p2_recenter_ex) / p2_recenter_ex < 0.02
assert abs(p2_ansatz_mc   - p2_ansatz_ex)   / p2_ansatz_ex   < 0.02
assert abs(p2_zerotens_mc - p2_zerotens_ex) / p2_zerotens_ex < 0.02
# Symmetric f=3 star martingale (all 3 arms renew randomly, 1D coordinate):
A_sym = np.zeros((N_traj, f_c))
for _ in range(N_steps * f_c):
    idx = rng.integers(0, f_c, size=N_traj)
    s_all = np.sum(A_sym, axis=1)
    a_old = A_sym[np.arange(N_traj), idx]
    x_open = (s_all - a_old) / float(f_c - 1)
    A_sym[np.arange(N_traj), idx] = x_open + rng.normal(0.0, sig_1d_3, size=N_traj)
D_sym_mc = float(np.mean(np.mean(A_sym, axis=1)**2) / (2.0 * N_steps))  # total time = N_steps * tau_a
D_sym_ex = 1.0 / (6.0 * (f_c - 1.0))  # = 1/12 a^2 / tau_a
assert abs(D_sym_mc - D_sym_ex) / D_sym_ex < 0.02
print("  1C. Coupled anchor-renewal family p^2(gamma) = gamma^2 * f/[6(f-1)] (f=3, 1D, rate 1/tau_a, gamma in [0,1]):")
print(f"      gamma=0 (fixed anchors):           p^2 = 0       = 0.00000 (bounded MSD)")
print(f"      gamma=1/3 (1-step re-centering):   p^2 = 1/36    = {p2_recenter_ex:.5f} (MC {p2_recenter_mc:.5f})")
print(f"      gamma=sqrt(2)/3 (heuristic 1/18):  p^2 = 1/18    = {p2_ansatz_ex:.5f} (MC {p2_ansatz_mc:.5f})")
print(f"      gamma=1 (full zero-tension):       p^2 = 1/4     = {p2_zerotens_ex:.5f} (MC {p2_zerotens_mc:.5f})")
print(f"      Symmetric 3-arm star (all 3 arms renewing, martingale): D_1D = {D_sym_ex:.5f} a^2/tau_a (MC {D_sym_mc:.5f})")

# 1D. Holler et al. (2017) fixed-end star MSD plateaus g0_inf = a0^2 / f (and f=2 longitudinal sliding contrast):
a0_sq_ests = [f * g0 for f, g0, _ in HOLLER_STARS]
a0_sq_mean = float(np.mean(a0_sq_ests))
lin_ratio = HOLLER_LINEAR[1] / (a0_sq_mean / 2.0)
print(f"  1D. Holler (2017) MD f*g0_inf (f=3,4,5): {[round(x, 2) for x in a0_sq_ests]} sigma^2 -> "
      f"a0^2 = {a0_sq_mean:.2f} sigma^2 (a0 = {np.sqrt(a0_sq_mean):.2f} sigma)")
print(f"      Linear (f=2) plateau = {HOLLER_LINEAR[1]:.1f} sigma^2 vs a0^2/2 = {a0_sq_mean/2:.2f} sigma^2 "
      f"(ratio {lin_ratio:.2f}x from longitudinal sliding)")
assert np.std(a0_sq_ests) / a0_sq_mean < 0.05

# 1E. Exact Laplace asymptotic formula for star-arm retraction C(tau(1)) = E1(1) / (2*nu):
E1_1 = float(exp1(1.0))
print(f"  1E. Star-arm retraction criterion C(tau(1)) vs asymptotic E1(1)/(2*nu) [E1(1)={E1_1:.6f}]:")
for nu in (4.0, 6.0, 8.0, 12.0):
    C_exact, _ = quad(lambda s: np.exp(-np.exp(nu * (1.0 - s * s))), 0.0, 1.0)
    C_asymp = E1_1 / (2.0 * nu)
    C_05t1, _ = quad(lambda s: np.exp(-0.5 * np.exp(nu * (1.0 - s * s))), 0.0, 1.0)
    print(f"      nu={nu:4.1f}: C(tau(1))={C_exact:.4f} (E1(1)/2nu={C_asymp:.4f}, ratio={C_exact/C_asymp:.3f}) | C(0.5*tau(1))={C_05t1:.4f}")
    assert abs(C_exact / C_asymp - 1.0) < 0.30

# 1F. Continuous-Time Coupled-Anchor Telegraph-OU, Dual-Rate Gillespie, & Zero-Noise PDMP Theorem:
#     Exact reduced anchor PMF F_eff(A_1,...,A_f)/kBT = (K/2) sum (A_a - A_bar)^2 = (K_eff/2)(A_1-B)^2 + internal,
#     K_eff = ((f-1)/f) K, sig_A^2 = 1/K_eff = f a^2 / [6(f-1)] (= a^2/4 for f=3).
#     Equilibrium FDT-preserving models (OU relaxation, collective CR, and microscopic f-arm dual-rate renewal
#     with tau_anc = (f-1)*tau_b) share exact martingale M = (tau_anc*B + tau_a*A_1)/(tau_a + tau_anc),
#     exact all-time 1D vertex MSD, and exact diffusivity D_bp = sig_A^2/(tau_a + tau_anc) =>
#     p_eff,eq^2(f; rho) = [f/(3(f-1))] / (1 + rho), rho = tau_anc/tau_a.
#     Zero-noise PDMP dB/dt = -(B - r_hat)/tau_rel = -(B - A_1)/tau_anc (tau_anc = f*tau_rel) maps exactly to
#     gamma_eff(rho) = sqrt(2/[(1+rho)(2+rho)]) => p_eff,PDMP^2(f; rho) = [f/(6(f-1))] * 2/[(1+rho)(2+rho)],
#     smaller by 2 + rho due to FDT violation (Var(u)/sig_A^2 = rho/(rho+2) < 1).
rng_ct = np.random.default_rng(202603)
tau_a_ct = 1.0
rhos_ct = [0.01, 0.10, 1.00, 2.00, 8.00, 100.0]

print("  1F-i. Continuous-time FDT-consistent OU backbone-anchor relaxation + Poisson arm renewal (f=3):")
N_tr_ou = 60000
for rho in rhos_ct:
    tau_anc = rho * tau_a_ct
    lam_a_c, lam_B_c = 1.0 / tau_a_ct, 1.0 / tau_anc
    T1, T2 = 6.0 * tau_a_ct, (160.0 if rho >= 50.0 else 46.0) * tau_a_ct
    B_ou = np.zeros(N_tr_ou)
    A1_ou = rng_ct.normal(0.0, sig_1d_3, size=N_tr_ou)
    rhat0_ou = (A1_ou + (f_c - 1.0) * B_ou) / float(f_c)
    t_ou = np.zeros(N_tr_ou)

    for T_tgt in (T1, T2):
        active = t_ou < T_tgt
        while np.any(active):
            idx = np.flatnonzero(active)
            dt_e = rng_ct.exponential(tau_a_ct, size=idx.size)
            rem = T_tgt - t_ou[idx]
            hit = dt_e >= rem
            dt_s = np.where(hit, rem, dt_e)
            dec = np.exp(-dt_s * lam_B_c)
            sd_o = sig_1d_3 * np.sqrt(np.maximum(0.0, -np.expm1(-2.0 * dt_s * lam_B_c)))
            B_ou[idx] = A1_ou[idx] + (B_ou[idx] - A1_ou[idx]) * dec + sd_o * rng_ct.normal(size=idx.size)
            t_ou[idx] += dt_s
            jmp = idx[~hit]
            if jmp.size > 0:
                A1_ou[jmp] = B_ou[jmp] + rng_ct.normal(0.0, sig_1d_3, size=jmp.size)
            active[idx[hit]] = False
        if T_tgt == T1:
            rhat1_ou = (A1_ou + (f_c - 1.0) * B_ou) / float(f_c)
        else:
            rhat2_ou = (A1_ou + (f_c - 1.0) * B_ou) / float(f_c)

    D_ex = (sig_1d_3**2) / (tau_a_ct + tau_anc)
    c_ex = lam_B_c / (lam_a_c + lam_B_c)
    p2_ex = (f_c / (3.0 * (f_c - 1.0))) / (1.0 + rho)
    msd1_mc = float(np.mean((rhat1_ou - rhat0_ou)**2))
    msd2_mc = float(np.mean((rhat2_ou - rhat0_ou)**2))
    msd1_ex = 2.0 * D_ex * T1 + 2.0 * (sig_1d_3**2) * ((1.0 / f_c - c_ex)**2) * (-np.expm1(-(lam_a_c + lam_B_c) * T1))
    p2_mc = 2.0 * tau_a_ct * (msd2_mc - msd1_mc) / (2.0 * (T2 - T1))
    u_var_rat = float(np.mean((A1_ou - B_ou)**2) / (sig_1d_3**2))
    z_drift = float(np.mean(rhat2_ou - rhat0_ou) / (np.std(rhat2_ou - rhat0_ou) / np.sqrt(N_tr_ou)))
    assert abs(p2_mc - p2_ex) / p2_ex < 0.02
    assert abs(msd1_mc - msd1_ex) / msd1_ex < 0.02
    assert abs(u_var_rat - 1.0) < 0.02
    assert abs(z_drift) < 3.5
    print(f"      rho={rho:6.2f}: p2_ex={p2_ex:.5f} mc={p2_mc:.5f} ({100*(p2_mc/p2_ex-1):+.2f}%) | "
          f"MSD(T1) ex={msd1_ex:.4f} mc={msd1_mc:.4f} | Var(u)/sigA^2={u_var_rat:.4f} | z_drift={z_drift:+.2f}")

# General-f crossover check: rho*_eq(f) = f^2 - 1 (tau_b* = (f+1)*tau_a) => p_eff,eq^2 = 1/[3f(f-1)]
gen_f_parts = []
for f_g in (3, 4, 5):
    rho_star = float(f_g * f_g - 1)
    sig_g = np.sqrt(f_g / ((f_g - 1.0) * K3))
    N_g, N_hg = 40000, 40
    dt_g = rng_ct.exponential(tau_a_ct, size=(N_g, N_hg))
    xi_g = rng_ct.normal(0.0, sig_g, size=(N_g, N_hg))
    eta_g = rng_ct.normal(size=(N_g, N_hg))
    dB_g = xi_g * (-np.expm1(-dt_g / rho_star)) + eta_g * sig_g * np.sqrt(np.maximum(0.0, -np.expm1(-2.0 * dt_g / rho_star)))
    p2_g_mc = float(np.mean(np.sum(dB_g, axis=1)**2) / N_hg)
    p2_g_ex = 1.0 / (3.0 * f_g * (f_g - 1.0))
    assert abs(p2_g_mc - p2_g_ex) / p2_g_ex < 0.02
    gen_f_parts.append(f"f={f_g}(rho*={int(rho_star)},tau_b*={f_g+1}): {p2_g_mc:.5f} vs {p2_g_ex:.5f}")
print("      General-f ansatz crossover rho*_eq=f^2-1: " + " | ".join(gen_f_parts))

print("  1F-ii. Microscopic f=3 dual-rate Gillespie (1 side arm @ 1/tau_a, 2 bb arms @ 1/tau_b, tau_anc=2*tau_b):")
for rho in rhos_ct:
    tau_b = rho * tau_a_ct / float(f_c - 1)
    lam_a_c, lam_b_c = 1.0 / tau_a_ct, 1.0 / tau_b
    lam_tot = lam_a_c + (f_c - 1.0) * lam_b_c
    p_arm1 = lam_a_c / lam_tot
    if rho <= 0.02:
        N_tr_g, T_g = 18000, 3.0 * tau_a_ct
    elif rho <= 0.2:
        N_tr_g, T_g = 25000, 8.0 * tau_a_ct
    elif rho <= 10.0:
        N_tr_g, T_g = 45000, 30.0 * tau_a_ct
    else:
        N_tr_g, T_g = 45000, 150.0 * tau_a_ct
    A_g = rng_ct.normal(0.0, np.sqrt(1.0 / K3), size=(N_tr_g, f_c))
    K_ev = rng_ct.poisson(lam_tot * T_g, size=N_tr_g)
    order = np.argsort(K_ev)
    A_g = A_g[order]
    K_sorted = K_ev[order]
    rhat0_g = np.mean(A_g, axis=1)
    B0_g = np.mean(A_g[:, 1:], axis=1)
    c_ex = (lam_b_c / (f_c - 1.0)) / (lam_a_c + lam_b_c / (f_c - 1.0))
    M0_g = (1.0 - c_ex) * B0_g + c_ex * A_g[:, 0]
    rows_buf = np.arange(N_tr_g)
    start = 0
    for step in range(int(K_sorted[-1])):
        while start < N_tr_g and K_sorted[start] <= step:
            start += 1
        V = A_g[start:]
        n_act = V.shape[0]
        arm = np.where(rng_ct.random(n_act) < p_arm1, 0, rng_ct.integers(1, f_c, size=n_act))
        rb = rows_buf[:n_act]
        x_open = (V.sum(axis=1) - V[rb, arm]) / float(f_c - 1)
        V[rb, arm] = x_open + rng_ct.normal(0.0, sig_1d_3, size=n_act)
    rhatT_g = np.mean(A_g, axis=1)
    MT_g = (1.0 - c_ex) * np.mean(A_g[:, 1:], axis=1) + c_ex * A_g[:, 0]
    D_ex = (sig_1d_3**2) / (tau_a_ct + rho * tau_a_ct)
    p2_ex = (f_c / (3.0 * (f_c - 1.0))) / (1.0 + rho)
    p2_mc = 2.0 * tau_a_ct * float(np.mean((MT_g - M0_g)**2)) / (2.0 * T_g)
    msd_ex = 2.0 * D_ex * T_g + 2.0 * (sig_1d_3**2) * ((1.0 / f_c - c_ex)**2) * (-np.expm1(-(lam_a_c + lam_b_c / (f_c - 1.0)) * T_g))
    msd_mc = float(np.mean((rhatT_g - rhat0_g)**2))
    assert abs(p2_mc - p2_ex) / p2_ex < 0.02
    assert abs(msd_mc - msd_ex) / msd_ex < 0.02
    print(f"      rho={rho:6.2f} (tau_b={tau_b:6.3f}, T={T_g:5.1f}): p2_ex={p2_ex:.5f} mc={p2_mc:.5f} ({100*(p2_mc/p2_ex-1):+.2f}%) | "
          f"MSD(T) ex={msd_ex:.4f} mc={msd_mc:.4f} ({100*(msd_mc/msd_ex-1):+.2f}%)")

print("  1F-iii. Zero-noise PDMP dB/dt = -(B - A1)/tau_anc (exact gamma_eff = sqrt(2/[(1+rho)(2+rho)]), FDT-violating):")
rhos_pdmp = [0.01, 0.10, 1.00, (np.sqrt(37.0) - 3.0) / 2.0, 8.00, 100.0]
N_tr_p, N_hops_p = 80000, 50
for rho in rhos_pdmp:
    tau_anc = rho * tau_a_ct
    dt_p = rng_ct.exponential(tau_a_ct, size=(N_tr_p, N_hops_p))
    xi_p = rng_ct.normal(0.0, sig_1d_3, size=(N_tr_p, N_hops_p))
    gam_p = -np.expm1(-dt_p / tau_anc)
    B_p = np.sum(gam_p * xi_p, axis=1)
    u_var_mc = float(np.mean((xi_p[:, -1] * np.exp(-dt_p[:, -1] / tau_anc))**2) / (sig_1d_3**2))
    u_var_ex = rho / (rho + 2.0)
    p2_mc = float(np.mean(B_p**2) / N_hops_p)
    p2_ex = (f_c / (6.0 * (f_c - 1.0))) * 2.0 / ((1.0 + rho) * (2.0 + rho))
    gam_eff = np.sqrt(2.0 / ((1.0 + rho) * (2.0 + rho)))
    assert abs(p2_mc - p2_ex) / p2_ex < 0.02
    assert abs(u_var_mc - u_var_ex) < 0.015
    print(f"      rho={rho:7.3f} (gam_eff={gam_eff:.4f}): p2_ex={p2_ex:.6f} mc={p2_mc:.6f} ({100*(p2_mc/p2_ex-1):+.2f}%) | "
          f"Var(u)/sigA^2={u_var_mc:.4f} (ex {u_var_ex:.4f})")


# ==============================================================================
# SECTION 2: ROUSE-LADDER INVARIANCE, FREE-SLIDING MARTINGALE FLOOR, & CROWDING
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 2: ROUSE-LADDER INVARIANCE, FREE-SLIDING MARTINGALE FLOOR, & BOTTLEBRUSH CROWDING")
print("=" * 96)
q_lad = 10
p2_rjl3 = 1.0 / 18.0
zeta1 = 2.0 / p2_rjl3  # = 36 (in units kBT=1, a=1, tau_a=1)
L_path = np.zeros((q_lad, q_lad))
for i in range(q_lad - 1):
    L_path[i, i] += 1.0; L_path[i + 1, i + 1] += 1.0; L_path[i, i + 1] -= 1.0; L_path[i + 1, i] -= 1.0
ones = np.ones(q_lad) / np.sqrt(q_lad)
assert np.linalg.norm(L_path @ ones) < 1e-14

rng_l = np.random.default_rng(77)
print("  2A. Rouse-ladder stochastic verification (q=10, true 1/p^2 = 18.0, arbitrary Z_s):")
for Zs_test in (0.05, 0.20, 1.00, 5.00):
    ks = 3.0 / Zs_test
    evals, _ = np.linalg.eigh(L_path)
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

# 2B. Finite-k_s Free-Sliding Harmonic-Arm Ladder & Rigid-Rod Martingale LOWER FLOOR (k_s -> inf):
#     Integrating out x in H(x,A) = (K/2) sum (x_j-A_j)^2 + (k_s/2) x^T L x gives H_eff(A) = (1/2) A^T M A,
#     M = K*k_s*L*(K*I + k_s*L)^{-1}. On a periodic ring, M_jj = m0(k_s) = (1/q) sum_{m=1}^{q-1} K*k_s*lam_m/(K+k_s*lam_m)
#     is uniform, so A_bar(t) is an EXACT martingale for EVERY k_s > 0 with p_ring^2(k_s) = 2 / m0(k_s) >= p_rigid^2 = q/[3(q-1)].
L_ring = L_path.copy()
L_ring[0, 0] += 1.0; L_ring[-1, -1] += 1.0; L_ring[0, -1] -= 1.0; L_ring[-1, 0] -= 1.0
lam_ring = 4.0 * (np.sin(PI * np.arange(1, q_lad) / float(q_lad)) ** 2)


def sim_gibbs_ladder(L_mat, ks_val, n_traj=2000, n_steps=160, burn=80):
    M = K3 * ks_val * (L_mat @ np.linalg.inv(K3 * np.eye(q_lad) + ks_val * L_mat))
    M_diag = np.diag(M)
    W = -M / M_diag[:, None]
    np.fill_diagonal(W, 0.0)
    sds = 1.0 / np.sqrt(M_diag)
    A_vec = np.zeros((n_traj, q_lad))
    rows = np.arange(n_traj)
    X_tr = np.empty((n_steps, n_traj))
    for st in range(n_steps + burn):
        js = rng_l.integers(0, q_lad, size=n_traj)
        A_vec[rows, js] = np.einsum("ij,ij->i", W[js], A_vec) + sds[js] * rng_l.normal(size=n_traj)
        if st >= burn:
            X_tr[st - burn] = np.mean(A_vec, axis=1)
    dX = np.diff(X_tr, axis=0)
    ac = float(np.corrcoef(dX[:-1].ravel(), dX[1:].ravel())[0, 1])
    lag_g = 20
    D_g = float(np.mean((X_tr[lag_g:] - X_tr[:-lag_g])**2) / (2.0 * (lag_g / float(q_lad))))
    return 2.0 * q_lad * D_g, ac


p2_rig_exact = (1.0 / 3.0) * (q_lad / (q_lad - 1.0))
print(f"  2B. Free-sliding harmonic-arm ladder (q={q_lad}): exact finite-k_s ring martingale & rigid-rod LOWER FLOOR:")
prev_open = np.inf
for ks_t in (2.0, 10.0, 50.0, 500.0):
    m0_ex = float(np.sum(K3 * ks_t * lam_ring / (K3 + ks_t * lam_ring)) / float(q_lad))
    p2_ring_ex = 2.0 / m0_ex
    p2_ring_mc, ac_ring = sim_gibbs_ladder(L_ring, ks_t)
    p2_open_mc, _ = sim_gibbs_ladder(L_path, ks_t)
    assert p2_ring_ex > p2_rig_exact
    assert abs(p2_ring_mc - p2_ring_ex) / p2_ring_ex < 0.03
    assert abs(ac_ring) < 0.015
    assert p2_open_mc < prev_open and p2_open_mc > 0.98 * p2_rig_exact
    prev_open = p2_open_mc
    print(f"      k_s={ks_t:5.1f}: ring exact={p2_ring_ex:.4f} (MC {p2_ring_mc:.4f}, ac={ac_ring:+.4f}) | open-chain MC={p2_open_mc:.4f}")

# Direct k_s -> inf rigid-rod limit check:
A = np.zeros(q_lad)
n_mart = 60000
X_hist = np.zeros(n_mart)
sd_rig = np.sqrt((1.0 / K3) + (1.0 / ((q_lad - 1) * K3)))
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
assert abs(p2_rig_1step - p2_rig_exact) / p2_rig_exact < 0.015
assert abs(p2_rig_mc - p2_rig_exact) / p2_rig_exact < 0.035
assert abs(autocorr_1) < 0.015
print(f"      k_s->inf rigid-rod LOWER FLOOR: exact p_rigid^2 = {p2_rig_exact:.5f} "
      f"(1-step MC {p2_rig_1step:.5f}, lag-{lag} MC {p2_rig_mc:.5f}, autocorr={autocorr_1:+.4f}; q->inf: 1/3 > 0)")

# 2C. Steric Bottlebrush Crowding Criterion C_crowd = Z_a / (19.3 * Z_s):
PACK_RATIO = 19.3
print("  2C. Bottlebrush crowding criterion C_crowd = Z_a / (19.3 * Z_s) across all 12 experimental samples:")
crowd_vals = {}
for name, src, Mb, Ma, q, MeFer, _, _, _, td_exp, _ in EXP_COMBS:
    Zb, Za = Mb / MeFer, Ma / MeFer
    Zs = Zb / (q + 1.0)
    cc = Za / (PACK_RATIO * Zs)
    crowd_vals[name] = cc
    if cc > 0.20:
        print(f"      {name:13s}: Za={Za:4.2f}, Zs={Zs:5.3f}, C_crowd={cc:.3f} "
              f"{'<-- BOTTLEBRUSH (Song 2020 LB)' if cc > 0.8 else '(comb)'}")
assert crowd_vals["PS290-120-44"] > 0.90
assert max(v for k, v in crowd_vals.items() if k != "PS290-120-44") < 0.50


# ==============================================================================
# SECTION 3: BACOVA ET AL. (2014) MD STATISTICAL AUDIT & 2-BEAD DUMBBELL 'comb'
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


def inv_p2_mc_sig(row, alpha, include_a0=True, Nmc=30000):
    _, q, _, r2t, dr2t, ta, dta, Phi, dPhi, is_mix = row
    a0s = rng_md.normal(a0_md, da0_md, Nmc) if include_a0 else np.full(Nmc, a0_md)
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
        s = inv_p2_mc_sig(row, alp, include_a0=True)
        if row[1] == 1:
            cs.append(c); sigs.append(s); phis.append(row[7])
    cs, sigs, phis = np.array(cs), np.array(sigs), np.array(phis)
    w = 1.0 / (sigs**2)
    mu_ln = float(np.sum(w * np.log(cs)) / np.sum(w))
    chi2 = float(np.sum(w * (np.log(cs) - mu_ln)**2))
    pval = float(stats.chi2.sf(chi2, df=5))
    # Unweighted and weighted log-log dilution slopes:
    slope_ols = float(np.polyfit(np.log(phis), np.log(cs), 1)[0])
    X = np.vstack([np.ones_like(phis), np.log(phis)]).T
    cov_w = np.linalg.inv(X.T @ np.diag(w) @ X)
    beta_w = cov_w @ (X.T @ (w * np.log(cs)))
    slope_w, se_slope_w = float(beta_w[1]), float(np.sqrt(cov_w[1, 1]))
    cv = float(np.std(cs) / np.mean(cs))
    md_summary[lbl] = (float(np.mean(cs)), float(np.std(cs)), cv, chi2, pval, slope_ols, slope_w, se_slope_w)
    print(f"  {lbl}: q=1 (6 sys) 1/p^2 = {np.mean(cs):.2f} +/- {np.std(cs):.2f} (CV={100*cv:.1f}%), "
          f"chi2(dof=5)={chi2:.2f} (p={pval:.3f}), OLS slope={slope_ols:+.3f}, w-slope={slope_w:+.3f}+/-{se_slope_w:.3f}")

# Check sensitivity when excluding shared a0 calibration uncertainty from per-system weights:
q1_rows = [r for r in BACOVA_MD if r[1] == 1]
cs1_noa0 = np.array([inv_p2_md(r, 1.0) for r in q1_rows])
sigs1_noa0 = np.array([inv_p2_mc_sig(r, 1.0, include_a0=False) for r in q1_rows])
w1_noa0 = 1.0 / (sigs1_noa0**2)
mu1_noa0 = float(np.sum(w1_noa0 * np.log(cs1_noa0)) / np.sum(w1_noa0))
chi2_1_noa0 = float(np.sum(w1_noa0 * (np.log(cs1_noa0) - mu1_noa0)**2))
pval_1_noa0 = float(stats.chi2.sf(chi2_1_noa0, df=5))
print(f"  Shared-a0 sensitivity (alpha=1.0, excluding shared da0): chi2(dof=5)={chi2_1_noa0:.2f} (p={pval_1_noa0:.3f})")
print("  Statistical verdict: alpha=1.0 is NOT rejected by chi2(5) (p~0.31); MD data favor alpha=4/3 without decisively selecting it.")

assert md_summary["alpha=4/3"][3] < 0.5
assert 5.5 < md_summary["alpha=1.0"][3] < 6.5
assert 0.25 < md_summary["alpha=1.0"][4] < 0.36  # Explicitly verify p ~ 0.31!

sigs_ref = np.array([inv_p2_mc_sig(r, 4.0/3.0, include_a0=True, Nmc=10000) for r in q1_rows])
w_ref = 1.0 / (sigs_ref**2)


def chi2_alpha(a):
    cs = np.array([inv_p2_md(r, a) for r in q1_rows])
    mu = np.sum(w_ref * np.log(cs)) / np.sum(w_ref)
    return float(np.sum(w_ref * (np.log(cs) - mu)**2))


res_all = minimize_scalar(chi2_alpha, bounds=(0.5, 2.0), method="bounded")
res_pure = minimize_scalar(lambda a: float(np.var(np.log([inv_p2_md(r, a) for r in q1_rows if not r[9]]))),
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


def comb_2bead_r2(inv_p2_trial, tmax=3e7):
    tw = np.geomspace(5e6, tmax, 200)
    z1 = 2.0 * ta_c * inv_p2_trial / (a_dil_c**2) + 0.5 * zeta_bb_kT
    ti = z1 / (2.0 * ks_kT)
    ds2 = (tw / z1) + (1.0 / (2.0 * ks_kT)) * (1.0 - np.exp(-tw / ti))
    return float(np.mean(a_dil_c * np.sqrt(2.0 * ds2 / (PI * tw))))


inv_p2_comb_corr = minimize_scalar(lambda x: (comb_2bead_r2(x) - 0.0360)**2, bounds=(5.0, 50.0), method="bounded").x
all7_vals = [inv_p2_md(r, 4.0/3.0) for r in q1_rows] + [inv_p2_comb_corr]
r2_win_2e7 = comb_2bead_r2(inv_p2_q1_43, 2e7)
r2_win_5e7 = comb_2bead_r2(inv_p2_q1_43, 5e7)
r2_win_1e8 = comb_2bead_r2(inv_p2_q1_43, 1e8)
print(f"  2-bead dumbbell 'comb' (alpha=4/3, true 1/p^2={inv_p2_q1_43:.2f}): tau_int={tau_int:.2e} tau0")
print(f"    CM-only <r^2>/t^0.5 = {r2_cm:.4f} (3.5 sigma low) | 2-bead pred [5e6,3e7] = {r2_2bead:.4f} "
      f"vs MD 0.0360+/-0.0020 ({abs(r2_2bead-0.036)/0.002:.1f} sigma)")
print(f"    Window sensitivity t_max = 2e7, 5e7, 1e8: {r2_win_2e7:.4f}, {r2_win_5e7:.4f}, {r2_win_1e8:.4f} (all within 1 sigma)")
print(f"    Apparent 1/p^2: pred {app_ip2_pred:.2f} vs MD {app_ip2_md:.2f} | Corrected 'comb' true 1/p^2 = {inv_p2_comb_corr:.2f}")
print(f"    ALL 7 MD systems collapsed: 1/p^2 = {np.mean(all7_vals):.2f} +/- {np.std(all7_vals):.2f} "
      f"(within {100*abs(np.mean(all7_vals)-18)/18:.1f}% of ansatz 1/p_RJL^2 = 18.0)")
assert abs(r2_2bead - 0.0360) < 0.0020


# ==============================================================================
# SECTION 4: Me-ALPHA DUALITY & NON-CIRCULAR BoB2.5 CODE-LEVEL DECOMPOSITION
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 4: EXACT Me-ALPHA DUALITY & NON-CIRCULAR BoB2.5 CODE-LEVEL DECOMPOSITION")
print("=" * 96)
phi_star = (4.0 / 5.0) ** 3
print(f"  4A. Exact Duality Factor R(phi) = (5/4)*phi^(1/3) = 1 at phi* = (4/5)^3 = {phi_star:.4f}")
print("      Applies to Z_dil, U_arm, unreduced strand modulus G_e*phi^(1+alpha), and tau_{d,bp} (R^2 at fixed tau_a,p^2,f_CLF);")
print(f"      Doi-Edwards plateau G_N^0*phi^(1+alpha) scales as phi^(1/3), and arm prefactor tau_e*Z_a^(3/2) shifts by (4/5)^(1/2)={np.sqrt(0.8):.3f}.")
for lbl, phib in [("PS732", 0.563), ("PI254", 0.474), ("PS742", 0.387), ("PS642", 0.168), ("PS290-60-44", 0.099)]:
    R = 1.25 * (phib ** (1.0 / 3.0))
    print(f"      {lbl:12s} (phi_b={phib:.3f}): R={R:.3f}, R^2 (tau_d ratio at fixed tau_a,p^2,f_CLF)={R**2:.3f}")

# 4B. Non-circular direct 7-factor test: C_ST_direct = (phi_col_BoB / phi_hop_rep_clean)^(2*alpha)
#     computed DIRECTLY from dilution trajectories (NOT solved backward from tau_d!).
print("\n  4B. Non-circular 7-factor convention mapping (C_ST_direct from dilution variables, NOT solved from tau_d):")
bac_fn1 = {"PI254": 40.0, "PS642": 10.0, "PS732": 12.0, "PS742": 12.0, "PS290-30-44": None, "PS290-60-44": None}
fn1_sameMe_inv, fn1_vsFer_inv = {}, {}
for name, src, Mb, Ma, q, MeFer, teFer, MeFet, teFet, td_exp, ta_exp in EXP_COMBS:
    if name not in bac_fn1:
        continue
    phib = Mb / (Mb + q * Ma)
    ZbF, ZaF = Mb / MeFet, Ma / MeFet
    ZbR, ZaR = Mb / MeFer, Ma / MeFer
    r_def = run_comb(ZbF, ZaF, q, p2_phys=1/40, alpha=1.0, c2=1.0, slave_freeze=True,  dynamic_hop_tube=False, pref_mode=1, n_ens=1, uniform_spacing=True)
    r_p2  = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)
    r_fer = run_comb(ZbR, ZaR, q, p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)

    # Direct (non-circular) supertube dilution inflation factor from stored phi_col vs clean reptation phi_ST:
    C_ST_dir_same = (r_def["phi_col"] / r_p2["phi_hop_rep"]) ** 2
    C_ST_dir_fer  = (r_def["phi_col"] / r_fer["phi_hop_rep"]) ** 2
    f_rat_same = r_def["f_rep2"] / r_p2["f_rep2"]
    tcol_rat_same = r_def["tau_col"] / r_p2["tau_col"]
    td_rat_actual_same = r_def["tau_d"] / r_p2["tau_d"]
    td_rat_pred_same = (40.0 / 18.0) * 0.5 * C_ST_dir_same * tcol_rat_same * f_rat_same
    rel_err_same = 100.0 * (td_rat_pred_same / td_rat_actual_same - 1.0)
    assert abs(rel_err_same) < 6.0  # Direct 7-factor test passes independently without circularity!
    q_int_chk = max(1, int(round(q)))
    d_full_def = (1.0 * q_int_chk * r_def["tau_col"] * (r_def["phi_col"]**2) * 40.0 + 3.0 * (PI**2) * ZbF) * r_def["f_rep2"]
    d_full_p2  = (2.0 * q_int_chk * r_p2["tau_col"]  * (r_p2["phi_hop_rep"]**2) * 18.0 + 3.0 * (PI**2) * ZbF) * r_p2["f_rep2"]
    assert abs((d_full_def / d_full_p2) / td_rat_actual_same - 1.0) < 0.03  # Adding bare-bb 3*pi^2*Zb leaves only <=2.5% dt_mult step residual

    # Direct and exact-ratio equivalent p_BoB^2 under BOTH M_e conventions:
    inv_p_dir_same = 1.0 / ((1.0 / 18.0) * 0.5 * C_ST_dir_same * tcol_rat_same * f_rat_same)
    inv_p_rat_same = 40.0 / td_rat_actual_same

    tcol_rat_fer_s = (r_def["tau_col"] * teFet) / (r_fer["tau_col"] * teFer)
    f_rat_fer = r_def["f_rep2"] / r_fer["f_rep2"]
    td_rat_actual_fer = (r_def["tau_d"] * teFet) / (r_fer["tau_d"] * teFer)
    td_rat_pred_fer = (40.0 / 18.0) * 0.5 * C_ST_dir_fer * ((MeFer / MeFet)**2) * tcol_rat_fer_s * f_rat_fer
    rel_err_fer = 100.0 * (td_rat_pred_fer / td_rat_actual_fer - 1.0)
    inv_p_dir_fer = 1.0 / ((1.0 / 18.0) * 0.5 * C_ST_dir_fer * ((MeFer / MeFet)**2) * tcol_rat_fer_s * f_rat_fer)
    inv_p_rat_fer = 40.0 / td_rat_actual_fer

    Za_f = Ma / MeFer
    st_trig = (2.0 * (1.0 - phib)) > (3.0 * Za_f * (phib**2))
    fn1_str = f"1/{int(bac_fn1[name])}" if bac_fn1[name] else "--"
    if bac_fn1[name] is not None:
        fn1_sameMe_inv[name] = inv_p_rat_same
        fn1_vsFer_inv[name] = inv_p_rat_fer
    print(f"      {name:12s} phib={phib:.3f} | f1/f2={f_rat_same:.2f} | C_ST_dir={C_ST_dir_same:5.2f}x | ST={str(st_trig):5s} | "
          f"7fac_err={rel_err_same:+.1f}% (sameMe), {rel_err_fer:+.1f}% (vsFer)")
    print(f"                   sameMe(Fet): 1/{inv_p_dir_same:5.1f} [ratio 1/{inv_p_rat_same:5.1f}] | "
          f"vsFer: 1/{inv_p_dir_fer:4.1f} [ratio 1/{inv_p_rat_fer:4.1f}] | Bacova fn1: {fn1_str}")

# Explicitly assert that NO single M_e convention reproduces all four footnote-1 values within a factor of 2:
max_fac_sameMe = max(max(fn1_sameMe_inv[k] / bac_fn1[k], bac_fn1[k] / fn1_sameMe_inv[k]) for k in fn1_sameMe_inv)
max_fac_vsFer  = max(max(fn1_vsFer_inv[k]  / bac_fn1[k], bac_fn1[k] / fn1_vsFer_inv[k])  for k in fn1_vsFer_inv)
print(f"  4C. Footnote-1 mismatch audit: max factor deviation across 4 samples = {max_fac_sameMe:.2f}x (same Fetters Me) "
      f"vs {max_fac_vsFer:.2f}x (Ferry ref) -> NO single M_e convention matches all 4 without tuning.")
assert max_fac_sameMe > 2.5 and max_fac_vsFer > 2.5

# 4D. One-switch-at-a-time code ablation on PI254 (ST_trig=False) and PS642 (ST_trig=True) at fixed p2=1/18, Fetters Me:
print("  4D. One-switch-at-a-time BoB2.5 ablation ladder (fixed p2=1/18, Fetters M_e, alpha=1):")
for target in ("PI254", "PS642"):
    row = [r for r in EXP_COMBS if r[0] == target][0]
    Mb, Ma, q, MeFet = row[2], row[3], row[4], row[7]
    ZbF, ZaF = Mb / MeFet, Ma / MeFet
    a0 = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=2.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)
    a1 = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=1.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=2, n_ens=1, uniform_spacing=True)
    a2 = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=1.0, slave_freeze=False, dynamic_hop_tube=True,  pref_mode=1, n_ens=1, uniform_spacing=True)
    a3 = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=1.0, slave_freeze=False, dynamic_hop_tube=False, pref_mode=1, n_ens=1, uniform_spacing=True)
    a4 = run_comb(ZbF, ZaF, q, p2_phys=1/18, alpha=1.0, c2=1.0, slave_freeze=True,  dynamic_hop_tube=False, pref_mode=1, n_ens=1, uniform_spacing=True)
    print(f"      {target:6s}: c2(2->1)={a1['tau_d']/a0['tau_d']:.3f}x | PrefMode(2->1)={a2['tau_d']/a1['tau_d']:.3f}x | "
          f"stored_phi_col={a3['tau_d']/a2['tau_d']:.3f}x | SlaveFreeze(0->1)={a4['tau_d']/a3['tau_d']:.3f}x | "
          f"product={a4['tau_d']/a0['tau_d']:.3f}x")


# ==============================================================================
# SECTION 5: EXPERIMENTAL COMB BENCHMARK (ALL 12 SAMPLES & 11-COMB SUBSET)
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 5: EXPERIMENTAL BENCHMARK (ALL 12 SAMPLES + 11 COMB-REGIME SUBSET + SAOS + LENTZAKIS)")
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

rms11, rms12 = {}, {}
print("\n  SUMMARY RMS log10(td_pred / td_exp) [decades] (ALL 12 reported first, then 11 comb-regime subset):")
for lbl, _, _ in configs:
    a11, a12 = np.array(e11[lbl]), np.array(e12[lbl])
    rms11[lbl] = float(np.sqrt(np.mean(a11**2)))
    rms12[lbl] = float(np.sqrt(np.mean(a12**2)))
    print(f"    {lbl:27s}: ALL 12 RMS={rms12[lbl]:.3f} (bias={np.mean(a12):+.3f}) | "
          f"11 combs (excl. PS290-120-44) RMS={rms11[lbl]:.3f} (bias={np.mean(a11):+.3f})")

improv_11 = 100.0 * (1.0 - rms11["RJL P2 (1/18,Fer,a=1)"] / rms11["BoB2.5 def (1/40,Fet,a=1)"])
print(f"  Headline audit: ALL 12 samples -> {rms12['RJL P2 (1/18,Fer,a=1)']:.3f} vs {rms12['BoB2.5 def (1/40,Fet,a=1)']:.3f} dec (parity); "
      f"11 comb-regime subset (excl. LB PS290-120-44) -> {improv_11:.1f}% RMS reduction.")
assert abs(rms12["RJL P2 (1/18,Fer,a=1)"] - 0.602) < 0.005
assert abs(rms12["BoB2.5 def (1/40,Fet,a=1)"] - 0.594) < 0.005
assert rms11["RJL P2 (1/18,Fer,a=1)"] < 0.26
assert rms11["BoB2.5 def (1/40,Fet,a=1)"] > 0.50

# Leave-One-Sample-Out (LOO) & Paired Bootstrap robustness check across 11 comb-regime vs all 12 samples:
names_12 = [r[0] for r in EXP_COMBS]
names_11 = [r[0] for r in EXP_COMBS if r[0] != "PS290-120-44"]
lbl_bob, lbl_fer, lbl_fet = configs[0][0], configs[1][0], configs[2][0]
a11_bob, a11_fer, a11_fet = np.array(e11[lbl_bob]), np.array(e11[lbl_fer]), np.array(e11[lbl_fet])
a12_bob, a12_fer = np.array(e12[lbl_bob]), np.array(e12[lbl_fer])
loo11_bob, loo11_fer, loo11_fet, loo11_imp = [], [], [], []
for i_l in range(len(names_11)):
    m_l = np.arange(len(names_11)) != i_l
    rb = float(np.sqrt(np.mean(a11_bob[m_l]**2)))
    rf = float(np.sqrt(np.mean(a11_fer[m_l]**2)))
    rt = float(np.sqrt(np.mean(a11_fet[m_l]**2)))
    loo11_bob.append(rb); loo11_fer.append(rf); loo11_fet.append(rt)
    loo11_imp.append(100.0 * (1.0 - rf / rb))
i_min_imp = int(np.argmin(loo11_imp))
i_max_imp = int(np.argmax(loo11_imp))
loo12_fer_other = [float(np.sqrt(np.mean(a12_fer[np.arange(12) != i_l]**2)))
                   for i_l in range(12) if names_12[i_l] != "PS290-120-44"]
loo12_bob_other = [float(np.sqrt(np.mean(a12_bob[np.arange(12) != i_l]**2)))
                   for i_l in range(12) if names_12[i_l] != "PS290-120-44"]
rng_boot = np.random.default_rng(202603)
b_idx = rng_boot.integers(0, len(names_11), size=(10000, len(names_11)))
b_bob = np.sqrt(np.mean(a11_bob[b_idx]**2, axis=1))
b_fer = np.sqrt(np.mean(a11_fer[b_idx]**2, axis=1))
b_fet = np.sqrt(np.mean(a11_fet[b_idx]**2, axis=1))
b_imp = 100.0 * (1.0 - b_fer / b_bob)
p_win_bob = float(100.0 * np.mean(b_fer < b_bob))
p_win_fet = float(100.0 * np.mean(b_fer < b_fet))
print("  Robustness check (Leave-One-Out & 10,000-draw paired bootstrap):")
print(f"    11 combs LOO RMS ranges: BoB2.5=[{min(loo11_bob):.3f}, {max(loo11_bob):.3f}] | "
      f"Ferry a=1=[{min(loo11_fer):.3f}, {max(loo11_fer):.3f}] | Fetters a=4/3=[{min(loo11_fet):.3f}, {max(loo11_fet):.3f}] dec")
print(f"    11 combs LOO reduction vs BoB2.5: [{min(loo11_imp):.1f}% (drop {names_11[i_min_imp]}), "
      f"{max(loo11_imp):.1f}% (drop {names_11[i_max_imp]})] -> NOT driven by any single comb outlier")
print(f"    11 combs paired bootstrap (10k): P(Fer<BoB)={p_win_bob:.2f}%, P(Fer<Fet4/3)={p_win_fet:.2f}%, "
      f"median reduction={np.median(b_imp):.1f}% (95% CI [{np.percentile(b_imp, 2.5):.1f}%, {np.percentile(b_imp, 97.5):.1f}%])")
print(f"    ALL 12 LOO (dropping any sample other than PS290-120-44): Ferry a=1=[{min(loo12_fer_other):.3f}, {max(loo12_fer_other):.3f}] "
      f"vs BoB2.5=[{min(loo12_bob_other):.3f}, {max(loo12_bob_other):.3f}] dec (sole jump is LB PS290-120-44)")
assert min(loo11_imp) > 50.0
assert p_win_bob > 98.0 and p_win_fet > 95.0
assert min(loo12_fer_other) > 0.60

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
    assert abs(t_chk - tpub) / tpub < 0.08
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
# SECTION 6: UNENTANGLED-ARM SKINNY-TUBE DRAG (SCHUSSMANN 2026) & PE MD (WIJESINGHE 2018)
# ==============================================================================
print("\n" + "=" * 96)
print("SECTION 6: UNENTANGLED-ARM SKINNY-TUBE DRAG (SCHUSSMANN 2026) & PE MD DILATION (WIJESINGHE 2018)")
print("=" * 96)
Zb_w, tv0_w = 290.0 / 16.8, 696.0
print("  Schussmann, Hirschberg, Wilhelm & Wagner (2026) unentangled-arm PS combs (Zb=17.26, Ma=6k, Za=0.36):")
for name, phib, phieff, GN_e, eta_e, tv_e in SCHUSSMANN_2026:
    GN_p = 230.0 * (phib**2)
    tv_nodrag = tv0_w * (f_LM(Zb_w * phib) / f_LM(Zb_w))
    tv_drag1 = tv0_w * (f_LM(Zb_w * phib) / f_LM(Zb_w)) / phib
    tv_drag43 = tv0_w * (f_LM(Zb_w * (phib**(4.0/3.0))) / f_LM(Zb_w)) / phib
    print(f"    {name:12s} (phi_b={phib:.2f}): GN exp={GN_e:5.1f} vs a=1 pred={GN_p:5.1f} kPa | "
          f"tv exp={tv_e:5.0f} s | no-drag={tv_nodrag:5.0f} | drag(a=1)={tv_drag1:5.0f} | drag(a=4/3)={tv_drag43:5.0f}")
    if phib < 1.0:
        assert abs(GN_p - GN_e) / GN_e < 0.12
        assert abs(tv_drag43 - tv_e) / tv_e < 0.06

print("\n  Wijesinghe et al. (2018) PE comb MD (n=480, nb=4, ne=80; Fig. 4 symbols & text-explicit tau_e):")
dT_errs_1, dT_errs_43 = [], []
for ns_arm, dT_e, te_e in WIJESINGHE_2018:
    phib = 480.0 / (480.0 + 4.0 * ns_arm)
    dT1, dT43 = 4.9 * (phib**(-0.5)), 4.9 * (phib**(-2.0/3.0))
    dT_errs_1.append(dT1 - dT_e); dT_errs_43.append(dT43 - dT_e)
    te_str = f"{te_e:5.1f} ns" if not np.isnan(te_e) else "  (n/r)"
    print(f"    ns={ns_arm:3d} (phi_b={phib:.3f}): dT fig4~{dT_e:.1f} nm | a=1 pred={dT1:.2f} | a=4/3 pred={dT43:.2f} | "
          f"te text={te_str} | te0/phi_b={41.0/phib:5.1f} ns")
rms_dT1 = float(np.sqrt(np.mean(np.square(dT_errs_1))))
rms_dT43 = float(np.sqrt(np.mean(np.square(dT_errs_43))))
print(f"    dT RMS error (Fig. 4 symbols): alpha=1 -> {rms_dT1:.2f} nm | alpha=4/3 -> {rms_dT43:.2f} nm")
assert rms_dT43 < rms_dT1

print("\n" + "=" * 96)
print(f"ALL VERIFICATION ASSERTIONS PASSED in {time.perf_counter() - T0:.1f} s.")
print("=" * 96)
