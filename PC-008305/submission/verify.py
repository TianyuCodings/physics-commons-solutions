#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-008305:
"Net effect of helium fuzz on tungsten surface erosion" (Revision of issue #15163)

Dependencies: Python 3 stdlib + numpy + scipy only (no network, no external files).
Reproduces and asserts every numerical claim, analytical identity, statistical
uncertainty propagation (Ming et al. 2026 Table 1 and Broetzner et al. 2026 SDs),
nonlinear PDE benchmark, convergence check, crossover phase boundary, and
exposure-history result (separated History A1/A2, History B, History C1/C2/C3)
reported in SOLUTION.md.
"""
import math
import time
import numpy as np
from scipy.optimize import brentq
from scipy.linalg import solve_banded
from scipy.stats import norm, truncnorm, gamma

T_START = time.time()
RNG = np.random.default_rng(20261231)

# =============================================================================
# 0. FUNDAMENTAL CONSTANTS & PUBLISHED MATERIAL / SPUTTERING DATASETS
# =============================================================================
M_W = 0.18384          # kg/mol
N_A = 6.02214076e23    # 1/mol
m_W_atom = M_W / N_A   # kg
R_GAS = 8.314462618    # J/(mol K)
SIGMA_SB = 5.670374419e-8
E_CHARGE = 1.602176634e-19
EPS_0 = 8.8541878128e-12

# Tolias & EUROfusion MST1 Team, Nucl. Mater. Energy 13, 42-57 (2017), Sec. III.C
T_M = 3695.0           # K
T_0_REF = 293.15       # K
DH_F_MOL = 52300.0     # J/mol
DH_F_KG = DH_F_MOL / M_W
T_B = 5828.0           # K (normal boiling point of W)
L_V_MOL = 806000.0     # J/mol (standard enthalpy of vaporization of W)
L_V_KG = L_V_MOL / M_W

# Broetzner et al., Phys. Rev. Materials 10, 096001 (2026), dataset doi:10.48436/k3gc1-gq315
BROETZNER_ANGLES = [0, 15, 30, 45, 60, 70, 80, 82, 85]
BROETZNER_FILLS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
BROETZNER_ECKSTEIN = {
    500:  {'Ar': [0.62119884, 1.39466856, 1.00532345, 0.73832892, 2.0396859],
           'D':  [1.18845934e-03, 1.46376946e+00, 5.91075310e-01, 8.30694868e-01, 1.41439404e+00]},
    1000: {'Ar': [1.03985469, 1.30263466, 0.63416938, 0.67890611, 1.53976874],
           'D':  [0.0049733, 1.68528314, 0.343925, 1.19078647, 1.61273387]},
    2000: {'Ar': [1.52733054, 1.25581977, 0.43887246, 0.65186005, 1.28167341],
           'D':  [0.00755085, 1.51087844, 0.20662619, 0.92666017, 1.68204546]},
}
BROETZNER_POR_01 = {
    ('D', 500):  [0.0009678, 0.001006, 0.0010535, 0.0011531, 0.0012887, 0.0014341, 0.0017671, 0.0018823, 0.0021491],
    ('D', 1000): [0.0034118, 0.0035407, 0.0038873, 0.0042934, 0.0049156, 0.0058534, 0.007374, 0.0077515, 0.0085569],
    ('D', 2000): [0.0062321, 0.0066548, 0.0073195, 0.0082092, 0.0097681, 0.0119193, 0.0156017, 0.0165934, 0.0181982],
    ('Ar', 500): [0.2317025, 0.2397257, 0.2545438, 0.270968, 0.2782378, 0.2942573, 0.3425857, 0.3646355, 0.4177588],
    ('Ar', 1000):[0.4166348, 0.4356953, 0.4736185, 0.5134078, 0.5372858, 0.571283, 0.6452612, 0.6802942, 0.7697077],
    ('Ar', 2000):[0.666093, 0.7033483, 0.7756312, 0.8489802, 0.9032998, 0.9711605, 1.0893697, 1.1395435, 1.2741858],
}
# Published 3-structure standard deviations at rho_fil = 0.1 from Porous_Sputter_Yields.csv
BROETZNER_POR_01_STD = {
    ('D', 500):  [0.0001046, 0.0001361, 0.0001157, 0.0001194, 0.0001508, 0.0001010, 0.0001360, 0.0001697, 0.0004221],
    ('D', 1000): [0.0004080, 0.0004024, 0.0003686, 0.0004133, 0.0005270, 0.0004558, 0.0006750, 0.0009152, 0.0017893],
    ('D', 2000): [0.0006564, 0.0007468, 0.0006412, 0.0007183, 0.0010689, 0.0009446, 0.0016077, 0.0021685, 0.0041916],
    ('Ar', 500): [0.0278389, 0.0326617, 0.0331719, 0.0366673, 0.0372823, 0.0206876, 0.0190155, 0.0256484, 0.0693637],
    ('Ar', 1000):[0.0486652, 0.0569695, 0.0567119, 0.0646645, 0.0714321, 0.0443583, 0.0373621, 0.0505726, 0.1292677],
    ('Ar', 2000):[0.0765906, 0.0891273, 0.0870274, 0.1001048, 0.1179436, 0.0782719, 0.0688155, 0.0951934, 0.2246378],
}
BROETZNER_ROUGH = {
    ('D', 500):  [0.0019312, 0.0020196, 0.0021114, 0.0022358, 0.0024476, 0.0026678, 0.0027732, 0.0028872, 0.0030958],
    ('D', 1000): [0.0067384, 0.007053, 0.0074756, 0.0083202, 0.0093092, 0.0111672, 0.0126458, 0.0129994, 0.0131132],
    ('D', 2000): [0.0117904, 0.0124252, 0.0135208, 0.0154364, 0.0185212, 0.0233518, 0.028329, 0.0291668, 0.0299888],
    ('Ar', 500): [0.4770745, 0.498197, 0.5367335, 0.5669105, 0.5477935, 0.5243975, 0.496895, 0.507981, 0.54595],
    ('Ar', 1000):[0.849653, 0.89048, 0.970883, 1.0437615, 1.0439475, 1.028, 0.9559375, 0.9602105, 1.015856],
    ('Ar', 2000):[1.350024, 1.419278, 1.553929, 1.6843505, 1.736759, 1.7673165, 1.655079, 1.649827, 1.7104985],
}
BROETZNER_FILL_45 = {
    ('D', 500):  [0.0011531, 0.0013319, 0.0014265, 0.0015427, 0.001626, 0.0017637, 0.0019288, 0.0019452, 0.0021856],
    ('D', 1000): [0.0042934, 0.0049952, 0.0053134, 0.0056683, 0.0059959, 0.0065399, 0.0070945, 0.0072688, 0.0079597],
    ('D', 2000): [0.0082092, 0.0094997, 0.0101043, 0.0107881, 0.0113822, 0.0123949, 0.0132482, 0.0135569, 0.0149937],
    ('Ar', 500): [0.270968, 0.3189855, 0.3400928, 0.369581, 0.3934488, 0.4307683, 0.477115, 0.4846237, 0.5462],
    ('Ar', 1000):[0.5134078, 0.6000753, 0.6399265, 0.6945217, 0.7342978, 0.8024877, 0.8833057, 0.894581, 1.004994],
    ('Ar', 2000):[0.8489802, 0.9874163, 1.0527667, 1.1372328, 1.197947, 1.3087902, 1.428201, 1.4516938, 1.6188882],
}

# Z. Ming et al., Nucl. Fusion 66, 076022 (2026), Table 1 (1200 K, ~10 nm early-stage fuzz precursor)
MING_TABLE1 = {
    40:  {'flat': (6.7e-4, 2.4e-4), 'fuzz': (4.0e-4, 2.8e-4)},
    100: {'flat': (1.1e-3, 0.4e-3), 'fuzz': (6.3e-4, 3.2e-4)},
}

def sample_truncnorm_pos(mu, sd, low=0.0, size=200_000, rng=RNG):
    a = (low - mu) / sd
    return truncnorm.rvs(a, np.inf, loc=mu, scale=sd, size=size, random_state=rng)

def sample_gamma_mv(mu, sd, size=200_000, rng=RNG):
    """Exact mean- and variance-matched Gamma(k, theta) on (0, inf)."""
    k = (mu / sd) ** 2
    theta = (sd ** 2) / mu
    return gamma.rvs(k, scale=theta, size=size, random_state=rng)

# =============================================================================
# 1. TOLIAS (2017) PURE W PROPERTIES & ENTHALPY TABLE
# =============================================================================
def w_cp_mol(T):
    T = np.asarray(T, dtype=float)
    out = np.empty_like(T)
    m1 = T <= 3080.0
    m2 = (T > 3080.0) & (T < T_M)
    m3 = T >= T_M
    T1 = np.maximum(T[m1], 300.0)
    out[m1] = (21.868372 + 8.068661e-3*T1 - 3.756196e-6*T1**2
               + 1.075862e-9*T1**3 + 1.406637e4/T1**2)
    out[m2] = 2.022 + 1.315e-2 * T[m2]
    out[m3] = 51.3
    return out

def w_k_bulk(T):
    T = np.asarray(T, dtype=float)
    out = np.empty_like(T)
    ms = T < T_M
    ml = ~ms
    Ts = np.maximum(T[ms], 300.0)
    out[ms] = (149.441 - 45.466e-3*Ts + 13.193e-6*Ts**2
               - 1.484e-9*Ts**3 + 3.866e6/Ts**2)
    dT = np.minimum(T[ml], 6500.0) - T_M
    out[ml] = 66.6212 + 0.02086*dT - 3.7585e-6*dT**2
    return out

def w_rho_bulk(T):
    T = np.asarray(T, dtype=float)
    out = np.empty_like(T)
    ms = T < T_M
    ml = ~ms
    dTs = np.maximum(T[ms], 300.0) - T_0_REF
    out[ms] = 1e3 * (19.25 - 2.66207e-4*dTs - 3.0595e-9*dTs**2 - 9.5185e-12*dTs**3)
    dTl = np.minimum(T[ml], 6500.0) - T_M
    out[ml] = 1e3 * (16.267 - 7.679e-4*dTl - 8.091e-8*dTl**2)
    return out

def w_rhocp_bulk(T):
    return w_rho_bulk(T) * (w_cp_mol(T) / M_W)

def _build_enthalpy_table():
    T_s = np.linspace(300.0, T_M, 3401)
    rcp_s = w_rhocp_bulk(T_s)
    H_s = np.zeros_like(T_s)
    H_s[1:] = np.cumsum(0.5 * (rcp_s[:-1] + rcp_s[1:]) * np.diff(T_s))
    H_sol_m = H_s[-1]
    rho_s_m = float(w_rho_bulk(np.array([T_M - 1e-6]))[0])
    dH_melt = rho_s_m * DH_F_KG
    H_liq_m = H_sol_m + dH_melt
    T_l = np.linspace(T_M, 10000.0, 2501)
    rcp_l = w_rhocp_bulk(T_l)
    H_l = np.zeros_like(T_l)
    H_l[0] = H_liq_m
    H_l[1:] = H_liq_m + np.cumsum(0.5 * (rcp_l[:-1] + rcp_l[1:]) * np.diff(T_l))
    return T_s, H_s, H_sol_m, H_liq_m, T_l, H_l, dH_melt

T_SOL_TAB, H_SOL_TAB, H_SOL_M, H_LIQ_M, T_LIQ_TAB, H_LIQ_TAB, DH_MELT_VOL = _build_enthalpy_table()

def H_to_T_and_fl(H_bulk_equiv):
    H = np.asarray(H_bulk_equiv, dtype=float)
    T = np.empty_like(H)
    fl = np.zeros_like(H)
    ms = H <= H_SOL_M
    mm = (H > H_SOL_M) & (H < H_LIQ_M)
    ml = H >= H_LIQ_M
    T[ms] = np.interp(H[ms], H_SOL_TAB, T_SOL_TAB)
    T[mm] = T_M
    fl[mm] = (H[mm] - H_SOL_M) / (H_LIQ_M - H_SOL_M)
    T[ml] = np.interp(H[ml], H_LIQ_TAB, T_LIQ_TAB)
    fl[ml] = 1.0
    return T, fl

def T_to_H_bulk(T):
    T = np.asarray(T, dtype=float)
    H = np.empty_like(T)
    ms = T <= T_M
    H[ms] = np.interp(T[ms], T_SOL_TAB, H_SOL_TAB)
    H[~ms] = np.interp(T[~ms], T_LIQ_TAB, H_LIQ_TAB)
    return H

def w_evap_flux_mass(T_s):
    if T_s < 2000.0:
        return 0.0
    T_c = min(T_s, 9500.0)
    P_sat = 101325.0 * math.exp(-(L_V_MOL / R_GAS) * (1.0 / T_c - 1.0 / T_B))
    return P_sat * math.sqrt(M_W / (2.0 * math.pi * R_GAS * T_c))

# =============================================================================
# 2. EICH ITER ELM WAVEFORM & STRICTLY CONVERGED 1D TWO-LAYER PDE SOLVER
# =============================================================================
EICH_NORM = 0.75 * math.sqrt(math.pi)
PHI_GOLD = 0.5 * (1.0 + math.sqrt(5.0))
EICH_G_PEAK = (1.0 + PHI_GOLD) * PHI_GOLD * math.exp(-PHI_GOLD) / EICH_NORM

def eich_elm_flux(t, F_elm, tau=200e-6):
    if t <= 1e-12:
        return 0.0
    u = tau / t
    u2 = u * u
    return (F_elm / (EICH_NORM * tau)) * (1.0 + u2) * u2 * math.exp(-u2)

def paschalidis_iter_F_perp(f_elm, worst=False):
    """Paschalidis et al. arXiv:2406.10435v2 Eqs. (1)-(2) ITER perpendicular ELM fluence [J/m^2]."""
    ne_ped, Te_ped, W_pl, P_SOL, R_geo = 0.89, 4.7, 350.0, 100.0, 6.2
    a0 = math.radians(4.2)
    dE_elm = 100.0 * (0.3 * P_SOL / f_elm) / W_pl
    if not worst:
        eps_par = 0.28 * (ne_ped**0.75) * (Te_ped**0.98) * (dE_elm**0.52) * (R_geo**1.0)
    else:
        eps_par = 0.42 * (ne_ped**0.90) * (Te_ped**1.08) * (dE_elm**0.68) * (R_geo**1.4)
    return eps_par * math.sin(a0) * 1e6

def build_grid(h0, L_bulk=7.0e-3, n_fuzz=25, n_near=75, n_far=35):
    if h0 > 0.0:
        zf = np.linspace(0.0, h0, n_fuzz + 1)
        z_mid = min(h0 + 1.0e-3, L_bulk)
        dz0 = max(h0 / n_fuzz, 0.25e-6)
        z_near = h0 + np.geomspace(dz0, z_mid - h0, n_near)
        z_far = np.linspace(z_mid, L_bulk, n_far + 1)[1:]
        faces = np.concatenate([zf, z_near, z_far])
        is_fuzz = np.zeros(len(faces) - 1, dtype=bool)
        is_fuzz[:n_fuzz] = True
    else:
        s = np.geomspace(0.5e-6, 1.0e-3, n_near + n_fuzz)
        z_near = np.concatenate([[0.0], s])
        z_far = np.linspace(1.0e-3, L_bulk, n_far + 1)[1:]
        faces = np.concatenate([z_near, z_far])
        is_fuzz = np.zeros(len(faces) - 1, dtype=bool)
    centers = 0.5 * (faces[:-1] + faces[1:])
    dz = np.diff(faces)
    return faces, centers, dz, is_fuzz

def steady_state_profile(q_ss, h0, kappa_r, T_back, L_bulk=7.0e-3, faces=None, centers=None, is_fuzz=None):
    if faces is None:
        faces, centers, _, is_fuzz = build_grid(h0, L_bulk=L_bulk)
    dz = np.diff(faces)
    T = np.full(len(centers), T_back)
    for _ in range(25):
        k_cell = w_k_bulk(T)
        k_cell[is_fuzz] *= kappa_r
        R_cells = dz / k_cell
        R_cum = np.cumsum(R_cells[::-1])[::-1] - 0.5 * R_cells
        T_new = T_back + q_ss * R_cum
        if np.max(np.abs(T_new - T)) < 1e-7:
            return T_new
        T = T_new
    return T

_TBACK_CACHE = {}
def find_Tback_for_bulk_Tss(T_ss_bulk_target, q_ss, L_bulk=7.0e-3):
    key = (round(T_ss_bulk_target, 4), round(q_ss, 2), round(L_bulk, 6))
    if key in _TBACK_CACHE:
        return _TBACK_CACHE[key]
    faces, centers, _, is_fuzz = build_grid(0.0, L_bulk=L_bulk)
    def f(Tb):
        return steady_state_profile(q_ss, 0.0, 1.0, Tb, L_bulk=L_bulk,
                                    faces=faces, centers=centers, is_fuzz=is_fuzz)[0] - T_ss_bulk_target
    res = 300.0 if f(300.0) >= 0 else brentq(f, 300.0, T_ss_bulk_target, xtol=1e-4)
    _TBACK_CACHE[key] = res
    return res

def _newton_step(H_old, T_init, fl_init, dz, is_fuzz, vol_fac, dt, q_in,
                 T_back_eff, kappa_r, rho_fil, include_rad, include_evap, collapse_melt_k):
    N = len(H_old)
    dz_L = 0.5 * dz[:-1]
    dz_R = 0.5 * dz[1:]
    eps_rad = 0.99 if is_fuzz[0] else 0.35
    H_iter = H_old.copy()
    T_iter = T_init.copy()
    fl_iter = fl_init.copy()
    tol = 1e-4 * max(1.0, abs(q_in))

    for it in range(30):
        k_cell = w_k_bulk(T_iter)
        mush = (fl_iter > 0.0) & (fl_iter < 1.0)
        if np.any(mush):
            k_cell[mush] = (1.0 - fl_iter[mush]) * 87.0 + fl_iter[mush] * 66.6212
        if np.any(is_fuzz):
            if collapse_melt_k:
                k_cell[is_fuzz] *= (kappa_r + (rho_fil - kappa_r) * fl_iter[is_fuzz])
            else:
                k_cell[is_fuzz] *= kappa_r

        G = 1.0 / (dz_L / k_cell[:-1] + dz_R / k_cell[1:])
        G_back = k_cell[-1] / (0.5 * dz[-1])

        T0 = float(T_iter[0])
        q_rad = eps_rad * SIGMA_SB * (T0**4 - 300.0**4) if include_rad else 0.0
        dq_rad = 4.0 * eps_rad * SIGMA_SB * T0**3 if include_rad else 0.0
        if include_evap and T0 > 2000.0:
            j_ev = w_evap_flux_mass(T0)
            q_ev = L_V_KG * j_ev
            dq_ev = q_ev * (L_V_MOL / (R_GAS * T0 * T0) - 0.5 / T0)
        else:
            q_ev = 0.0
            dq_ev = 0.0
        q_net_0 = q_in - q_rad - q_ev
        dq_loss_0 = dq_rad + dq_ev

        F_int = G * (T_iter[:-1] - T_iter[1:])
        div_F = np.empty(N)
        div_F[0] = F_int[0] - q_net_0
        div_F[1:-1] = F_int[1:] - F_int[:-1]
        div_F[-1] = G_back * (T_iter[-1] - T_back_eff) - F_int[-1]

        res = (vol_fac * dz / dt) * (H_iter - H_old) + div_F
        if np.max(np.abs(res)) < tol and it >= 1:
            return True, H_iter, T_iter, fl_iter

        C_eff = w_rhocp_bulk(T_iter)
        C_eff[mush] = DH_MELT_VOL / 0.5

        diag = (vol_fac * dz / dt) * C_eff
        diag[0] += G[0] + dq_loss_0
        diag[1:-1] += G[:-1] + G[1:]
        diag[-1] += G[-1] + G_back

        ab = np.zeros((3, N))
        ab[0, 1:] = -G
        ab[1, :] = diag
        ab[2, :-1] = -G

        dT = solve_banded((1, 1), ab, -res)
        max_step = 150.0 if (include_evap and T0 > 4200.0) else 300.0
        m_dT = np.max(np.abs(dT))
        if m_dT > max_step:
            dT *= max_step / m_dT

        H_iter = np.maximum(H_iter + C_eff * dT, 0.0)
        T_iter, fl_iter = H_to_T_and_fl(H_iter)

    return False, H_iter, T_iter, fl_iter

def solve_single_elm(F_elm, h0, porosity=0.90, kappa_r=0.006,
                     q_ss=10.0e6, T_ss_bulk=1200.0, L_bulk=7.0e-3,
                     pulse_type='eich', tau_elm=0.5e-3, tau_eich=200e-6,
                     include_rad=True, include_evap=True, moving_ablation=True,
                     collapse_melt_k=False, n_fuzz=25, dt_peak=0.5e-6, peak_only=False):
    """Strictly converged adaptive-substepping 1D two-layer nonlinear moving-ablation PDE."""
    faces, centers, dz_all, is_fuzz_all = build_grid(h0, L_bulk=L_bulk, n_fuzz=n_fuzz)
    T_back_eff = find_Tback_for_bulk_Tss(T_ss_bulk, q_ss, L_bulk=L_bulk)

    T = steady_state_profile(q_ss, h0, kappa_r, T_back_eff, L_bulk=L_bulk,
                             faces=faces, centers=centers, is_fuzz=is_fuzz_all)
    T_init_surf = float(T[0])
    H_bulk_eq = T_to_H_bulk(T)
    fl = np.zeros_like(T)

    rho_fil = 1.0 - porosity
    vol_fac_all = np.ones_like(T)
    vol_fac_all[is_fuzz_all] = rho_fil

    rho_init = w_rho_bulk(T)
    cell_mass_rem = vol_fac_all * dz_all * rho_init
    init_fuzz_mass = float(np.sum(cell_mass_rem[is_fuzz_all])) if h0 > 0.0 else 0.0

    if pulse_type == 'rect':
        t0 = np.geomspace(1e-7, min(20e-6, 0.2*tau_elm), 30)
        t1 = np.arange(t0[-1] + dt_peak, tau_elm + 1e-12, dt_peak)
        if peak_only:
            t_grid = np.concatenate([[0.0], t0, t1])
        else:
            t2 = np.geomspace(tau_elm + dt_peak, 2.5 * tau_elm, 60)
            t_grid = np.concatenate([[0.0], t0, t1, t2])
    else:
        t_end_peak = 0.42e-3 if peak_only else 1.1e-3
        t1 = np.arange(0.0, t_end_peak + 1e-12, dt_peak)
        if peak_only:
            t_grid = t1
        else:
            t2 = np.geomspace(t_end_peak + dt_peak, 3.5e-3, 60)
            t_grid = np.concatenate([t1, t2])

    top = 0
    N_tot = len(T)
    T_max_surf = T_init_surf
    T_max_iface = float(T[n_fuzz]) if h0 > 0.0 else T_init_surf
    t_at_Tmax = 0.0
    max_melt_fuzz = 0.0
    max_melt_bulk = 0.0
    m_evap_fuzz = 0.0
    m_evap_bulk = 0.0

    for step in range(len(t_grid) - 1):
        sub_queue = [(t_grid[step], t_grid[step + 1])]
        while sub_queue:
            sa, sb = sub_queue.pop()
            dt = sb - sa
            t_mid = 0.5 * (sa + sb)
            q_elm = ((F_elm / tau_elm) if (t_mid <= tau_elm) else 0.0) if pulse_type == 'rect' \
                    else eich_elm_flux(t_mid, F_elm, tau=tau_eich)
            q_in = q_ss + q_elm

            ok, H_new, T_new, fl_new = _newton_step(
                H_bulk_eq[top:], T[top:], fl[top:],
                dz_all[top:], is_fuzz_all[top:], vol_fac_all[top:],
                dt, q_in, T_back_eff, kappa_r, rho_fil,
                include_rad, include_evap, collapse_melt_k
            )
            if not ok:
                assert dt > 1e-10, f"PDE Newton failed at dt={dt:.2e} s"
                sm = 0.5 * (sa + sb)
                sub_queue.append((sm, sb))
                sub_queue.append((sa, sm))
                continue

            H_bulk_eq[top:] = H_new
            T[top:] = T_new
            fl[top:] = fl_new

            if T[top] > T_max_surf:
                T_max_surf = float(T[top])
                t_at_Tmax = sb
            if h0 > 0.0 and top <= n_fuzz and T[n_fuzz] > T_max_iface:
                T_max_iface = float(T[n_fuzz])

            if include_evap and T[top] > 2000.0:
                dm_ev = w_evap_flux_mass(float(T[top])) * dt
                if moving_ablation:
                    rem_dm = dm_ev
                    while rem_dm > 0.0 and top < N_tot - 2:
                        if rem_dm < cell_mass_rem[top]:
                            cell_mass_rem[top] -= rem_dm
                            if is_fuzz_all[top]:
                                m_evap_fuzz += rem_dm
                            else:
                                m_evap_bulk += rem_dm
                            rem_dm = 0.0
                        else:
                            taken = cell_mass_rem[top]
                            cell_mass_rem[top] = 0.0
                            if is_fuzz_all[top]:
                                m_evap_fuzz += taken
                            else:
                                m_evap_bulk += taken
                            rem_dm -= taken
                            top += 1
                else:
                    if is_fuzz_all[top]:
                        m_evap_fuzz += dm_ev
                    else:
                        m_evap_bulk += dm_ev

        if h0 > 0.0:
            h_abl = float(np.sum(dz_all[:min(top, n_fuzz)]))
            if top < n_fuzz:
                frac_rem = cell_mass_rem[top] / (vol_fac_all[top] * dz_all[top] * rho_init[top])
                h_abl += dz_all[top] * (1.0 - frac_rem)
                h_mf_now = float(np.sum(dz_all[top:n_fuzz] * fl[top:n_fuzz]))
            else:
                h_mf_now = 0.0
            max_melt_fuzz = max(max_melt_fuzz, min(h0, h_abl + h_mf_now))
            max_melt_bulk = max(max_melt_bulk, float(np.sum(dz_all[max(top, n_fuzz):] * fl[max(top, n_fuzz):])))
        else:
            max_melt_bulk = max(max_melt_bulk, float(np.sum(dz_all[top:] * fl[top:])))

    h_abl_end = float(np.sum(dz_all[:min(top, n_fuzz)])) if h0 > 0.0 else 0.0
    if h0 > 0.0 and top < n_fuzz:
        frac_rem = cell_mass_rem[top] / (vol_fac_all[top] * dz_all[top] * rho_init[top])
        h_abl_end += dz_all[top] * (1.0 - frac_rem)

    rho_fuzz_mean = (init_fuzz_mass / h0) if h0 > 0.0 else 0.0
    m_melt_unabl = max(0.0, max_melt_fuzz - h_abl_end) * rho_fuzz_mean
    m_destab = m_evap_fuzz + m_melt_unabl

    return {
        'T_init_surf': T_init_surf,
        'T_max_surf': T_max_surf,
        'T_max_iface': T_max_iface,
        't_at_Tmax_us': t_at_Tmax * 1e6,
        'h_abl_fuzz_um': h_abl_end * 1e6,
        'h_melt_tot_fuzz_um': max_melt_fuzz * 1e6,
        'melt_bulk_um': max_melt_bulk * 1e6,
        'm_init_fuzz_mg_m2': init_fuzz_mass * 1e6,
        'm_evap_fuzz_mg_m2': m_evap_fuzz * 1e6,
        'm_evap_bulk_mg_m2': m_evap_bulk * 1e6,
        'm_melt_unabl_mg_m2': m_melt_unabl * 1e6,
        'm_destab_mg_m2': m_destab * 1e6,
    }

def find_Fm(h0, porosity=0.90, kappa_r=0.006, T_ss=1200.0, q_ss=10e6, pulse_type='eich', tau_elm=0.5e-3):
    def g(F):
        r = solve_single_elm(F, h0=h0, porosity=porosity, kappa_r=kappa_r,
                             q_ss=q_ss, T_ss_bulk=T_ss, pulse_type=pulse_type,
                             tau_elm=tau_elm, include_evap=False, n_fuzz=20,
                             dt_peak=4.0e-6, peak_only=True)
        return r['T_max_surf'] - T_M
    lo = 0.02e6
    while g(lo) >= 0:
        lo *= 0.5
    hi = lo * 1.5
    while g(hi) < 0:
        lo = hi
        hi *= 1.5
    return brentq(g, lo, hi, xtol=500.0)

def find_h_crit(F_elm, porosity=0.90, kappa_r=0.006, T_ss=1200.0, q_ss=10e6, pulse_type='eich', tau_elm=0.5e-3):
    r0 = solve_single_elm(F_elm, h0=0.0, porosity=porosity, kappa_r=kappa_r,
                          q_ss=q_ss, T_ss_bulk=T_ss, pulse_type=pulse_type,
                          tau_elm=tau_elm, include_evap=False, n_fuzz=20,
                          dt_peak=4.0e-6, peak_only=True)
    if r0['T_max_surf'] >= T_M:
        return 0.0
    def g(h_um):
        r = solve_single_elm(F_elm, h0=h_um*1e-6, porosity=porosity, kappa_r=kappa_r,
                             q_ss=q_ss, T_ss_bulk=T_ss, pulse_type=pulse_type,
                             tau_elm=tau_elm, include_evap=False, n_fuzz=20,
                             dt_peak=4.0e-6, peak_only=True)
        return r['T_max_surf'] - T_M
    lo = 0.02
    while g(lo) >= 0:
        lo *= 0.5
    hi = lo * 1.6
    while g(hi) < 0 and hi < 50.0:
        lo = hi
        hi *= 1.6
    return brentq(g, lo, hi, xtol=1e-3) * 1e-6

def eckstein_yield(alpha_deg, Y0, alpha0, b, c, f):
    a = math.radians(alpha_deg)
    x = math.cos((a / alpha0 * math.pi / 2.0) ** c)
    return Y0 * (x ** (-f)) * math.exp(b * (1.0 - 1.0 / x))

def sheath_E_field(n_e, T_e_eV, V_sh_V=None):
    """Child-Law sheath electric field [V/m], Hwangbo et al. IEEE TPS 47, 3617 (2019), Eq. (2)."""
    if V_sh_V is None:
        V_sh_V = 3.0 * T_e_eV
    return math.sqrt(E_CHARGE * n_e / EPS_0) * ((8.0 * V_sh_V * T_e_eV) ** 0.25)

# =============================================================================
# VERIFICATION BLOCK 1: STEADY-STATE SPUTTERING, SIGN REVERSALS & UNCERTAINTIES
# =============================================================================
print("=== BLOCK 1: STEADY-STATE SPUTTERING, SIGN REVERSALS & UNCERTAINTY PROPAGATION ===")
idx45 = BROETZNER_ANGLES.index(45)
idx80 = BROETZNER_ANGLES.index(80)
idx82 = BROETZNER_ANGLES.index(82)
idx85 = BROETZNER_ANGLES.index(85)
slopes_m_Yr = []
reversals = {}
for sp in ['D', 'Ar']:
    for E in [500, 1000, 2000]:
        yf_arr = [eckstein_yield(a, *BROETZNER_ECKSTEIN[E][sp]) for a in BROETZNER_ANGLES]
        y01_arr = BROETZNER_POR_01[(sp, E)]
        s01_arr = BROETZNER_POR_01_STD[(sp, E)]
        yr_arr = BROETZNER_ROUGH[(sp, E)]
        ratios = [y01 / yf for y01, yf in zip(y01_arr, yf_arr)]
        s_ratios = [s01 / yf for s01, yf in zip(s01_arr, yf_arr)]
        ys45 = np.array(BROETZNER_FILL_45[(sp, E)])
        m, b = np.polyfit(BROETZNER_FILLS, ys45, 1)
        m_over_Yr = m / yr_arr[idx45]
        slopes_m_Yr.append(m_over_Yr)
        rho_rev_45 = (yf_arr[idx45] - b) / m
        alpha_rev = None
        for i in range(len(ratios) - 1):
            if ratios[i] < 1.0 <= ratios[i + 1]:
                alpha_rev = BROETZNER_ANGLES[i] + (1.0 - ratios[i]) / (ratios[i + 1] - ratios[i]) * (
                    BROETZNER_ANGLES[i + 1] - BROETZNER_ANGLES[i]
                )
                break
        z45 = (yf_arr[idx45] - y01_arr[idx45]) / s01_arr[idx45]
        z80 = (y01_arr[idx80] - yf_arr[idx80]) / s01_arr[idx80]
        z82 = (y01_arr[idx82] - yf_arr[idx82]) / s01_arr[idx82]
        z85 = (y01_arr[idx85] - yf_arr[idx85]) / s01_arr[idx85]
        reversals[(sp, E)] = (alpha_rev, rho_rev_45, ratios[idx45], s_ratios[idx45],
                              ratios[idx80], s_ratios[idx80], ratios[idx82], s_ratios[idx82], z82, z85)
        rev_str = f"{alpha_rev:5.1f} deg" if alpha_rev is not None else "    NONE"
        print(f"  {sp:2s} {E:4d} eV @45d: Yf={yf_arr[idx45]:.5f}, Yr/Yf={yr_arr[idx45]/yf_arr[idx45]:.3f}, "
              f"S={ratios[idx45]:.3f}+/-{s_ratios[idx45]:.3f} ({z45:.1f}sig), m/Yr={m_over_Yr:.3f}, "
              f"rho_rev={rho_rev_45:.3f} | alpha_rev={rev_str}, S@80d={ratios[idx80]:.3f}+/-{s_ratios[idx80]:.3f} ({z80:+.1f}sig)")

mean_m_Yr = float(np.mean(slopes_m_Yr))
assert 0.50 <= mean_m_Yr <= 0.58, f"Expected Broetzner m/Yr ~ 0.54+/-0.04, got {mean_m_Yr}"
assert abs(reversals[('D', 500)][0] - 71.1) < 0.2
assert abs(reversals[('Ar', 500)][0] - 74.0) < 0.2
assert abs(reversals[('Ar', 1000)][0] - 76.5) < 0.2
assert abs(reversals[('Ar', 2000)][0] - 80.2) < 0.2
assert abs(reversals[('D', 500)][1] - 0.448) < 0.01
assert reversals[('D', 500)][4] > 2.15 and reversals[('Ar', 500)][4] > 1.88
assert reversals[('Ar', 2000)][8] > 4.0 and reversals[('Ar', 2000)][9] > 4.5
print(f"  Ar 2000 eV grazing check beyond 80.2 deg: S@82d={reversals[('Ar',2000)][6]:.3f}+/-{reversals[('Ar',2000)][7]:.3f} "
      f"({reversals[('Ar',2000)][8]:+.1f}sig), z@85d={reversals[('Ar',2000)][9]:+.1f}sig")
print(f"  [PASS] Broetzner mean m/Yr at 45 deg = {mean_m_Yr:.3f} (published: 0.54 +/- 0.04); all D/Ar suppressions & grazing reversals resolved (3.7-17.0 sigma).")

# Ming et al. (2026) Table 1 full uncertainty propagation (analytic + TruncNorm MC + Gamma MC)
N_MC = 200_000
ming_mc = {}
print("  -- Ming et al. (2026) Table 1 (1200 K, ~10 nm fuzz precursor) uncertainty propagation --")
for E_He in [40, 100]:
    yf, sf = MING_TABLE1[E_He]['flat']
    yfz, sfz = MING_TABLE1[E_He]['fuzz']
    dY = yf - yfz
    sd_dY = math.hypot(sf, sfz)
    z_dY = dY / sd_dY
    p_le0_g = float(norm.cdf(0.0, loc=dY, scale=sd_dY))
    S_pt = yfz / yf
    sd_S_ana = S_pt * math.hypot(sfz / yfz, sf / yf)

    yf_tn = sample_truncnorm_pos(yf, sf, low=1e-12, size=N_MC)
    yfz_tn = sample_truncnorm_pos(yfz, sfz, low=0.0, size=N_MC)
    S_tn = yfz_tn / yf_tn
    dY_tn = yf_tn - yfz_tn

    yf_gm = sample_gamma_mv(yf, sf, size=N_MC)
    yfz_gm = sample_gamma_mv(yfz, sfz, size=N_MC)
    S_gm = yfz_gm / yf_gm
    dY_gm = yf_gm - yfz_gm

    ming_mc[E_He] = {'yf_tn': yf_tn, 'yfz_tn': yfz_tn, 'dY_tn': dY_tn, 'S_tn': S_tn,
                     'yf_gm': yf_gm, 'yfz_gm': yfz_gm, 'dY_gm': dY_gm, 'S_gm': S_gm,
                     'dY': dY, 'sd_dY': sd_dY, 'z_dY': z_dY, 'S_pt': S_pt, 'sd_S_ana': sd_S_ana}
    print(f"  Ming {E_He:3d} eV He: Yf=({yf*1e4:.1f}+/-{sf*1e4:.1f})e-4, Yfz=({yfz*1e4:.1f}+/-{sfz*1e4:.1f})e-4 | "
          f"dY=({dY*1e4:+.2f}+/-{sd_dY*1e4:.2f})e-4 (z={z_dY:.2f}sig, P_g(dY<=0)={p_le0_g*100:.1f}%)")
    print(f"    Analytic S_fuzz = {S_pt:.3f} +/- {sd_S_ana:.3f} | "
          f"TruncNorm MC: med={np.median(S_tn):.3f}, 68%=[{np.percentile(S_tn,16):.3f}, {np.percentile(S_tn,84):.3f}], "
          f"95%=[{np.percentile(S_tn,2.5):.3f}, {np.percentile(S_tn,97.5):.3f}], P(S>=1)={np.mean(S_tn>=1.0)*100:.1f}%")
    print(f"    Gamma(mv) MC: med={np.median(S_gm):.3f}, 68%=[{np.percentile(S_gm,16):.3f}, {np.percentile(S_gm,84):.3f}], "
          f"95%=[{np.percentile(S_gm,2.5):.3f}, {np.percentile(S_gm,97.5):.3f}], P(S>=1)={np.mean(S_gm>=1.0)*100:.1f}%")
    # Assert unresolved status (< 1 sigma difference, 68% MC CI straddles unity)
    assert z_dY < 1.0, f"Expected Ming {E_He} eV difference < 1 sigma, got {z_dY}"
    assert np.percentile(S_tn, 84) > 1.0 and np.percentile(S_gm, 84) > 1.0

S_rudakov = 1.4e19 / 6.5e19
assert abs(S_rudakov - 0.2154) < 0.001
print(f"  [PASS] Ming Table 1 confirmed statistically unresolved at 40 & 100 eV He (<1 sigma); DIII-D W I ratio={S_rudakov:.4f}.")

# =============================================================================
# VERIFICATION BLOCK 2: EICH ANALYTICAL IDENTITIES & SMOOTH-W BENCHMARKS
# =============================================================================
print("\n=== BLOCK 2: EICH ANALYTICAL IDENTITIES & SMOOTH-W PDE BENCHMARKS ===")
u_quad = np.linspace(0.0, 10.0, 100001)
int_num = float(np.trapezoid((1.0 + u_quad**2) * np.exp(-u_quad**2), u_quad))
assert abs(int_num - EICH_NORM) / EICH_NORM < 1e-10, f"Eich integral mismatch: {int_num} vs {EICH_NORM}"
s_scan = np.linspace(0.1, 3.0, 30001)
u_scan = 1.0 / s_scan
s_pk_num = float(s_scan[np.argmax((1.0 + u_scan**2) * (u_scan**2) * np.exp(-u_scan**2))])
assert abs(s_pk_num - 1.0 / math.sqrt(PHI_GOLD)) < 1e-3

s_grid = np.linspace(0.0, 8.0, 3201)
g_s = np.zeros_like(s_grid)
m_pos = s_grid > 1e-12
u_s = 1.0 / s_grid[m_pos]
g_s[m_pos] = (1.0 + u_s**2) * (u_s**2) * np.exp(-u_s**2) / EICH_NORM
A_s = np.zeros_like(s_grid)
for i in range(1, len(s_grid)):
    s_i = s_grid[i]
    g_mid = 0.5 * (g_s[:i] + g_s[1:i + 1])
    w = 2.0 * (np.sqrt(s_i - s_grid[:i]) - np.sqrt(np.maximum(0.0, s_i - s_grid[1:i + 1])))
    A_s[i] = np.dot(g_mid, w) / math.sqrt(math.pi)
A_max = float(np.max(A_s))
s_A_max = float(s_grid[np.argmax(A_s)])
print(f"  Eich integral = {EICH_NORM:.6f} (quad={int_num:.6f}), g_max = {EICH_G_PEAK:.6f} at s={1/math.sqrt(PHI_GOLD):.4f}")
print(f"  Eich Abel peak A_max = {A_max:.6f} at s={s_A_max:.4f} (t={s_A_max*200:.1f} us)")
assert abs(A_max - 0.5056) < 5e-4 and abs(EICH_G_PEAK - 0.631864) < 1e-5

r_p1 = solve_single_elm(paschalidis_iter_F_perp(1.0), h0=0.0, q_ss=6e6, T_ss_bulk=720.0, pulse_type='eich', dt_peak=2.0e-6)
r_p10 = solve_single_elm(paschalidis_iter_F_perp(10.0), h0=0.0, q_ss=6e6, T_ss_bulk=920.0, pulse_type='eich', dt_peak=2.0e-6)
Fm_laser300_0 = find_Fm(0.0, T_ss=300.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
Fm_laser300_1 = find_Fm(1.0e-6, kappa_r=0.006, T_ss=300.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
Fm_laser300_2 = find_Fm(2.0e-6, kappa_r=0.006, T_ss=300.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
# Sinclair et al., J. Appl. Phys. 123, 133302 (2018) tested W fuzz at steady-state T_ss = 1223 K (1 ms pulses, 0.38-1.51 GW/m^2)
Fm_s18_0 = find_Fm(0.0, T_ss=1223.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
Fm_s18_1 = find_Fm(1.0e-6, kappa_r=0.006, T_ss=1223.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
Fm_s18_2 = find_Fm(2.0e-6, kappa_r=0.006, T_ss=1223.0, q_ss=0.0, pulse_type='rect', tau_elm=1.0e-3)
print(f"  Paschalidis 1 Hz  (F=1.622 MJ/m^2): T_max={r_p1['T_max_surf']:.1f} K (ref 3732 K), melt={r_p1['melt_bulk_um']:.1f} um (ref 8.0 um)")
print(f"  Paschalidis 10 Hz (F=0.490 MJ/m^2): T_max={r_p10['T_max_surf']:.1f} K (ref 1944 K), melt={r_p10['melt_bulk_um']:.1f} um (ref 0.0 um)")
print(f"  1 ms laser F_m @300 K : smooth={Fm_laser300_0/1e6:.3f} (Sinclair 2017/Kajita 2014 ref ~1.4), fuzz(1um)={Fm_laser300_1/1e6:.3f}, fuzz(2um)={Fm_laser300_2/1e6:.3f} MJ/m^2")
print(f"  1 ms laser F_m @1223 K: smooth={Fm_s18_0/1e6:.3f}, fuzz(1um)={Fm_s18_1/1e6:.3f}, fuzz(2um)={Fm_s18_2/1e6:.3f} MJ/m^2 (Sinclair 2018 1223 K onset in (0.38, 0.76] MJ/m^2)")
assert abs(r_p1['T_max_surf'] - 3732.0) / 3732.0 < 0.06
assert abs(r_p10['T_max_surf'] - 1944.0) / 1944.0 < 0.03 and r_p10['melt_bulk_um'] == 0.0
assert 0.38 < Fm_s18_2 / 1e6 < Fm_s18_1 / 1e6 < 0.76
print("  [PASS] Smooth-W Paschalidis (2024) & 300 K / 1223 K Sinclair (2017/2018) benchmarks verified.")

# =============================================================================
# VERIFICATION BLOCK 3: CLOSED-FORM LAPLACE LAW vs 24 NONLINEAR PDE RUNS
# =============================================================================
print("\n=== BLOCK 3: TWO-LAYER LAPLACE THERMAL-BARRIER LAW vs 24 NONLINEAR PDE RUNS ===")
T_mid_eff = 2447.5
k_W_eff = float(w_k_bulk(np.array([T_mid_eff]))[0])
rcp_W_eff = float(w_rhocp_bulk(np.array([T_mid_eff]))[0])
e_W_eff = math.sqrt(k_W_eff * rcp_W_eff)
k_W_fz = float(w_k_bulk(np.array([2800.0]))[0])

max_abs_err = {'eich': 0.0, 'rect': 0.0}
Fm_smooth = {}
for ptype, tau_ref in [('eich', 200e-6), ('rect', 500e-6)]:
    Fm0 = find_Fm(0.0, T_ss=1200.0, q_ss=10e6, pulse_type=ptype, tau_elm=tau_ref)
    Fm_smooth[ptype] = Fm0
    print(f"  {ptype.upper()} (Smooth PDE F_m = {Fm0/1e6:.4f} MJ/m^2):")
    for kr in [0.002, 0.006, 0.010]:
        row = []
        for h_um in [0.5, 1.0, 2.0, 3.0]:
            Fm_pde = find_Fm(h_um*1e-6, porosity=0.90, kappa_r=kr, T_ss=1200.0, q_ss=10e6,
                             pulse_type=ptype, tau_elm=tau_ref)
            xi = (e_W_eff * (h_um * 1e-6) * (1.0 - kr * 0.10)) / (kr * k_W_fz * math.sqrt(tau_ref))
            ratio_ana = (A_max / float(np.max(A_s + xi * g_s))) if ptype == 'eich' \
                        else (1.0 / (1.0 + 0.5 * math.sqrt(math.pi) * xi))
            ratio_pde = Fm_pde / Fm0
            err_pct = 100.0 * (ratio_ana - ratio_pde) / ratio_pde
            max_abs_err[ptype] = max(max_abs_err[ptype], abs(err_pct))
            row.append(f"h={h_um:.1f}:{Fm_pde/1e6:.3f}({ratio_pde:.3f},err={err_pct:+.1f}%)")
        print(f"    kr={kr:.3f}: " + " | ".join(row))
assert max_abs_err['eich'] < 10.0 and max_abs_err['rect'] < 7.0
print(f"  [PASS] All 24 nonlinear PDE thresholds match closed-form Laplace law within "
      f"{max_abs_err['eich']:.1f}% (Eich) and {max_abs_err['rect']:.1f}% (Rect).")

# =============================================================================
# VERIFICATION BLOCK 4: CONVERGENCE & UNIVERSAL SELF-TRIMMING MELT-DEPTH LAW
# =============================================================================
print("\n=== BLOCK 4: MOVING-ABLATION CONVERGENCE & UNIVERSAL SELF-TRIMMING LAW (EICH 0.50 MJ/m^2) ===")
h_crit_050 = find_h_crit(0.50e6, kappa_r=0.006, T_ss=1200.0, q_ss=10e6, pulse_type='eich')
r_std = solve_single_elm(0.50e6, 2.0e-6, kappa_r=0.006, n_fuzz=25, dt_peak=0.50e-6, collapse_melt_k=False)
r_ref = solve_single_elm(0.50e6, 2.0e-6, kappa_r=0.006, n_fuzz=50, dt_peak=0.25e-6, collapse_melt_k=False)
dT_conv = abs(r_std['T_max_surf'] - r_ref['T_max_surf']) / r_ref['T_max_surf'] * 100.0
dev_conv = abs(r_std['m_evap_fuzz_mg_m2'] - r_ref['m_evap_fuzz_mg_m2']) / r_ref['m_evap_fuzz_mg_m2'] * 100.0
print(f"  Nonlinear PDE h_crit(F=0.50 MJ/m^2, kr=0.006) = {h_crit_050*1e6:.4f} um")
print(f"  Mesh/dt check (h0=2.0 um, n=25/0.5us vs n=50/0.25us): dT={dT_conv:.3f}%, devap={dev_conv:.3f}%")
assert dT_conv < 0.5 and dev_conv < 1.5
assert r_std['m_evap_fuzz_mg_m2'] <= r_std['m_init_fuzz_mg_m2'] and r_std['m_evap_bulk_mg_m2'] == 0.0

ablation_summary = {}
for h_um in [0.5, 1.0, 2.0, 3.0]:
    rf = solve_single_elm(0.50e6, h_um*1e-6, kappa_r=0.006, collapse_melt_k=False, n_fuzz=25, dt_peak=0.50e-6)
    rt = solve_single_elm(0.50e6, h_um*1e-6, kappa_r=0.006, collapse_melt_k=True, n_fuzz=25, dt_peak=0.50e-6)
    h_pred = max(0.0, h_um - h_crit_050 * 1e6)
    ablation_summary[h_um] = (rf, rt, h_pred)
    print(f"  h0={h_um:.1f} um | pred={h_pred:.3f} um | "
          f"Beaded(F): h_m={rf['h_melt_tot_fuzz_um']:.3f} (evap={rf['m_evap_fuzz_mg_m2']:6.1f}, tot={rf['m_destab_mg_m2']:6.1f}) | "
          f"Sheet(T): h_m={rt['h_melt_tot_fuzz_um']:.3f} (evap={rt['m_evap_fuzz_mg_m2']:5.1f}, tot={rt['m_destab_mg_m2']:6.1f}) mg/m^2")
    assert rf['m_evap_fuzz_mg_m2'] <= rf['m_init_fuzz_mg_m2'] and rf['m_evap_bulk_mg_m2'] == 0.0
    if h_pred > 0.0:
        assert abs(rf['h_melt_tot_fuzz_um'] - h_pred) / h_pred < 0.07
        assert abs(rt['h_melt_tot_fuzz_um'] - h_pred) / h_pred < 0.05
        assert abs(rf['h_melt_tot_fuzz_um'] - rt['h_melt_tot_fuzz_um']) / h_pred < 0.10
print("  [PASS] Strict mass conservation & universal self-trimming law verified across both molten-k brackets.")

# =============================================================================
# VERIFICATION BLOCK 5: ARCING THRESHOLDS & J_arc,crit WITH UNCERTAINTIES
# =============================================================================
print("\n=== BLOCK 5: CHILD-LAW SHEATH FIELD (Hwangbo 2019 Eq. 2) & J_arc,crit UNCERTAINTIES ===")
E_hw_bench = sheath_E_field(4e18, 6.0, 100.0) / 1e6
assert abs(E_hw_bench - 2.24) < 0.02
sheath_cases = [
    ("Hwangbo Fig.8a check (4e18, 6 eV, 100 V)", 4e18, 6.0, 100.0),
    ("DIII-D He inter-ELM (1e19, 50 eV, float)", 1e19, 50.0, 150.0),
    ("DIII-D He intra-ELM (2.5e19, 250 eV, float)", 2.5e19, 250.0, 750.0),
    ("ITER detached inter-ELM (1e21, 5 eV, float)", 1e21, 5.0, 15.0),
    ("ITER semi-detached (3e20, 15 eV, float)", 3e20, 15.0, 45.0),
    ("ITER attached inter-ELM (1e20, 30 eV, float)", 1e20, 30.0, 90.0),
    ("ITER intra-ELM pedestal (2e20, 200 eV, float)", 2e20, 200.0, 600.0),
]
for lbl, ne, Te, Vsh in sheath_cases:
    E_mv = sheath_E_field(ne, Te, Vsh) / 1e6
    sust = (E_mv >= 2.0) and (Vsh >= 45.0)
    print(f"  {lbl:46s}: E_sh={E_mv:6.2f} MV/m, V_sh={Vsh:5.1f} V -> arc_sustained={sust}")
assert sheath_E_field(1e21, 5.0, 15.0) / 1e6 > 20.0

# 5a. 100 eV He (Ming Table 1) -> carry full statistical uncertainty into J_arc,crit (UNRESOLVED!)
Gamma_He = 5.0e22
gamma_arc_2um = 1.10  # mg/C (Kajita 2019 Sec. III.C, h=2 um)
m100 = ming_mc[100]
print("  -- Regime II J_arc,crit (h0=2 um, gamma_arc=1.1 mg/C): 100 eV He (Ming Table 1, UNRESOLVED) --")
for Rp in [0.90, 0.98]:
    fac = (1.0 - Rp) * Gamma_He * m_W_atom * 1e6 / gamma_arc_2um
    J_pt = fac * m100['dY']
    J_sd = fac * m100['sd_dY']
    J_tn_raw = fac * m100['dY_tn']
    J_tn_pos = np.maximum(0.0, J_tn_raw)
    J_gm_raw = fac * m100['dY_gm']
    J_gm_pos = np.maximum(0.0, J_gm_raw)
    print(f"  ITER 100 eV He (Rp={Rp:.2f}): analytic signed J_arc,crit = {J_pt:.3f} +/- {J_sd:.3f} A/m^2 (z={J_pt/J_sd:.2f}sig, consistent with 0)")
    print(f"    TruncNorm MC (>=0): med={np.median(J_tn_pos):.3f}, 68%=[{np.percentile(J_tn_pos,16):.3f}, {np.percentile(J_tn_pos,84):.3f}], "
          f"95%UB={np.percentile(J_tn_pos,95):.3f} A/m^2, P(J<=0)={np.mean(J_tn_raw<=0)*100:.1f}%")
    print(f"    Gamma(mv) MC (>=0): med={np.median(J_gm_pos):.3f}, 68%=[{np.percentile(J_gm_pos,16):.3f}, {np.percentile(J_gm_pos,84):.3f}], "
          f"95%UB={np.percentile(J_gm_pos,95):.3f} A/m^2, P(J<=0)={np.mean(J_gm_raw<=0)*100:.1f}%")
    assert J_pt - J_sd < 0.0 and np.percentile(J_tn_pos, 16) == 0.0

# 5b. Statistically resolved Broetzner (2026) SDTrimSP-3D benchmarks at alpha=45 deg, p=0.90
Y_D500_f = eckstein_yield(45, *BROETZNER_ECKSTEIN[500]['D'])
Y_D500_fz, s_D500_fz = BROETZNER_POR_01[('D', 500)][idx45], BROETZNER_POR_01_STD[('D', 500)][idx45]
Y_Ar500_f = eckstein_yield(45, *BROETZNER_ECKSTEIN[500]['Ar'])
Y_Ar500_fz, s_Ar500_fz = BROETZNER_POR_01[('Ar', 500)][idx45], BROETZNER_POR_01_STD[('Ar', 500)][idx45]
save_DAr_gross = (1e23*(Y_D500_f - Y_D500_fz) + 5e20*(Y_Ar500_f - Y_Ar500_fz)) * m_W_atom * 1e6
print("  -- Statistically resolved Broetzner (2026) SDTrimSP-3D benchmarks (alpha=45 deg, p=0.90) --")
for lbl, gD, gAr in [("Pure D 500 eV (Gamma_D=1e23)", 1e23, 0.0),
                     ("D+0.5%Ar 500 eV (1e23 + 5e20)", 1e23, 5e20)]:
    sv = (gD*(Y_D500_f - Y_D500_fz) + gAr*(Y_Ar500_f - Y_Ar500_fz)) * m_W_atom * 1e6
    ssv = math.hypot(gD*s_D500_fz, gAr*s_Ar500_fz) * m_W_atom * 1e6
    for Rp in [0.90, 0.98]:
        J = (1.0 - Rp) * sv / gamma_arc_2um
        sJ = (1.0 - Rp) * ssv / gamma_arc_2um
        print(f"  {lbl:30s} (Rp={Rp:.2f}): J_arc,crit = {J:.3f} +/- {sJ:.3f} A/m^2 ({J/sJ:.1f}sig)")
        assert J / sJ > 3.5
print("  [PASS] Hwangbo Eq. (2) benchmark, unresolved 100 eV He J_arc,crit, & resolved Broetzner benchmarks verified.")

# =============================================================================
# VERIFICATION BLOCK 6: HISTORY A — SEPARATED DIII-D He RUN (A1) & D VDE (A2)
# =============================================================================
print("\n=== BLOCK 6: HISTORY A — SEPARATED DIII-D DiMES He RUN (A1) & D VDE DISRUPTION (A2) ===")
A_btn = math.pi * (3.0e-3)**2
M_fuzz_btn_ug = A_btn * 1.0e-6 * 0.10 * 19250.0 * 1e9
dm_strip_d3d = 0.9e-6 * 0.10 * 19250.0 * 1e6  # 1732.5 mg/m^2 (from Rudakov Fig. 4(d) D-VDE FIB depth)
G_sm_d3d = 6.5e19 * m_W_atom * 1e6            # 19.84 mg/(m^2 s) (Rudakov Sec. 3.1 He run #158456-59)
G_fz_d3d = 1.4e19 * m_W_atom * 1e6            # 4.27 mg/(m^2 s)
t_d3d = 11.0
print(f"  History A1 (Series 3 He ELMing H-mode #158456-59, 11 s; NO measured f_arc in Rudakov 2016):")
print(f"    6 mm button area={A_btn*1e6:.2f} mm^2, total 1 um fuzz inventory (p=0.90)={M_fuzz_btn_ug:.2f} ug")
for Rp in [0.0, 0.70, 0.90, 0.95]:
    dG_sp = (1.0 - Rp) * (G_fz_d3d - G_sm_d3d)
    f_crit = abs(dG_sp) * t_d3d / dm_strip_d3d
    m_sp_btn = (1.0 - Rp) * G_fz_d3d * t_d3d * 1e-6 * A_btn * 1e9
    f_max30 = (30.0 - m_sp_btn) / (dm_strip_d3d * 1e-6 * A_btn * 1e9)
    print(f"    Rp={Rp:.2f}: dG_sput={dG_sp:+6.2f} mg/(m^2 s) | f_arc,crit={f_crit*100:5.2f}% | "
          f"30 ug blind-spot ceiling f_arc,max={f_max30*100:5.1f}% (sput_loss={m_sp_btn:.2f} ug)")
    assert 0.004 < f_crit < 0.10 and 0.58 < f_max30 < 0.62

print("    Porosity sensitivity of diagnostic blind spot (Rudakov 2016 did not measure p; baseline p=0.90):")
for p_chk in [0.85, 0.90, 0.95]:
    inv_ug = A_btn * 1.0e-6 * (1.0 - p_chk) * 19250.0 * 1e9
    dm_p = 0.9e-6 * (1.0 - p_chk) * 19250.0 * 1e6
    fc_lo = 0.05 * (G_sm_d3d - G_fz_d3d) * t_d3d / dm_p * 100.0
    fc_hi = 1.00 * (G_sm_d3d - G_fz_d3d) * t_d3d / dm_p * 100.0
    fm_lo = (30.0 - G_fz_d3d * t_d3d * 1e-6 * A_btn * 1e9) / (dm_p * 1e-6 * A_btn * 1e9) * 100.0
    fm_hi = (30.0 - 0.05 * G_fz_d3d * t_d3d * 1e-6 * A_btn * 1e9) / (dm_p * 1e-6 * A_btn * 1e9) * 100.0
    print(f"      p={p_chk:.2f}: inventory={inv_ug:5.2f} ug | f_arc,crit=[{fc_lo:4.2f}%, {fc_hi:5.2f}%] | "
          f"30 ug ceiling f_arc,max=[{min(fm_lo,100.0):5.1f}%, {min(fm_hi,100.0):5.1f}%]"
          + (" (entire button < 30 ug!)" if inv_ug < 30.0 else ""))
    assert fc_hi < min(fm_lo, 100.0)

print("    Parametric sensitivity scan over ASSUMED f_arc (NOT measured in Rudakov 2016):")
for f_arc in [0.0, 0.01, 0.04, 0.10, 0.20, 0.50]:
    cols = []
    for Rp in [0.0, 0.70, 0.90, 0.95]:
        dG_sp = (1.0 - Rp) * (G_fz_d3d - G_sm_d3d)
        dG_net = dG_sp + f_arc * dm_strip_d3d / t_d3d
        m_btn = (f_arc * dm_strip_d3d + (1.0 - Rp) * G_fz_d3d * t_d3d) * 1e-6 * A_btn * 1e9
        cols.append(f"Rp={Rp:.2f}:{dG_net:+6.2f}({m_btn:4.1f}ug)")
        if f_arc == 0.20:
            assert dG_net > 15.0 and m_btn < 12.0 < 30.0
        if f_arc == 0.50:
            assert m_btn < 30.0
    print(f"      assumed f_arc={f_arc*100:4.1f}% | " + " | ".join(cols))

print("  History A2 (Separated Series 1 Deuterium VDE disruption #150245-48: 20 MW/m^2, 4 ms, F=0.080 MJ/m^2):")
for T0 in [300.0, 500.0]:
    row = []
    for kr in [0.002, 0.006, 0.010]:
        r_vde = solve_single_elm(0.080e6, h0=1.0e-6, porosity=0.90, kappa_r=kr,
                                 q_ss=0.0, T_ss_bulk=T0, pulse_type='rect', tau_elm=4.0e-3,
                                 include_rad=True, include_evap=False, n_fuzz=20, dt_peak=20e-6, peak_only=True)
        dT_pde = r_vde['T_max_surf'] - r_vde['T_init_surf']
        k_b = float(w_k_bulk(np.array([T0 + 50.0]))[0])
        rcp_b = float(w_rhocp_bulk(np.array([T0 + 50.0]))[0])
        e_b = math.sqrt(k_b * rcp_b)
        dT_ana = 2.0 * 20e6 * math.sqrt(4e-3 / math.pi) / e_b + 20e6 * 1e-6 * (1.0 - kr * 0.1) / (kr * k_b)
        assert abs(dT_pde - dT_ana) / dT_pde < 0.02 and r_vde['T_max_surf'] < 700.0 < T_M
        row.append(f"kr={kr:.3f}:PDE dT={dT_pde:5.1f}K (Eq7:{dT_ana:5.1f}K, Tmax={r_vde['T_max_surf']:5.1f}K)")
    print(f"    T_init={T0:5.1f} K: " + " | ".join(row))
assert abs(M_fuzz_btn_ug - 54.43) < 0.1
print("  [PASS] Separated History A1 (He parametric blind spot) & A2 (D-VDE nonlinear PDE) verified.")

# =============================================================================
# VERIFICATION BLOCK 7: HISTORY B — NON-REGENERATIVE EXHAUSTION CRITERION
# =============================================================================
print("\n=== BLOCK 7: HISTORY B — NON-REGENERATIVE FINITE-INVENTORY EXHAUSTION CRITERION ===")
rho_f = 1900.0
M_rem_050 = h_crit_050 * rho_f * 1e6
M_destab_050 = (2.0e-6 - h_crit_050) * rho_f * 1e6
Y_D1000_f = eckstein_yield(45, *BROETZNER_ECKSTEIN[1000]['D'])
Y_D1000_fz, s_D1000_fz = BROETZNER_POR_01[('D', 1000)][idx45], BROETZNER_POR_01_STD[('D', 1000)][idx45]
exh_cases = [
    ("Pure D 500 eV @45d", Y_D500_fz / Y_D500_f, s_D500_fz / Y_D500_f),
    ("Pure D 1000 eV @45d", Y_D1000_fz / Y_D1000_f, s_D1000_fz / Y_D1000_f),
    ("D+0.5%Ar 500 eV @45d",
     (1e23*Y_D500_fz + 5e20*Y_Ar500_fz) / (1e23*Y_D500_f + 5e20*Y_Ar500_f),
     math.hypot(1e23*s_D500_fz, 5e20*s_Ar500_fz) / (1e23*Y_D500_f + 5e20*Y_Ar500_f)),
    ("Pure Ar 500 eV @45d", Y_Ar500_fz / Y_Ar500_f, s_Ar500_fz / Y_Ar500_f),
]
h_ratio_m1 = 2.0e-6 / h_crit_050 - 1.0
for lbl, S, sS in exh_cases:
    f_crit_inf = (1.0 - S) / (S * h_ratio_m1)
    # df_crit/dS = -1 / (S^2 * h_ratio_m1)
    sf_crit_inf = sS / (S * S * h_ratio_m1)
    dM_save_max = M_rem_050 * (1.0 / S - 1.0)
    print(f"  {lbl:22s}: S={S:.3f}+/-{sS:.3f} | max_saving={dM_save_max:7.1f} mg/m^2 | "
          f"f_loss,crit(inf)={f_crit_inf:.3f}+/-{sf_crit_inf:.3f}")
f_evap_2um_beaded = ablation_summary[2.0][0]['m_evap_fuzz_mg_m2'] / M_destab_050
S_DAr = exh_cases[2][1]
f_crit_DAr = (1.0 - S_DAr) / (S_DAr * h_ratio_m1)
t_exh_DAr_90 = M_rem_050 / (0.10 * (1e23*Y_D500_fz + 5e20*Y_Ar500_fz) * m_W_atom * 1e6)
t_star_evap_90 = ablation_summary[2.0][0]['m_evap_fuzz_mg_m2'] / (0.10 * save_DAr_gross)
print(f"  D+0.5%Ar @Rp=0.90: t_exhaust={t_exh_DAr_90:.1f} s < t*(beaded evap)={t_star_evap_90:.1f} s "
      f"(f_evap={f_evap_2um_beaded:.3f} > f_crit_inf={f_crit_DAr:.3f} -> permanently net destructive)")
assert f_evap_2um_beaded > f_crit_DAr and t_star_evap_90 > t_exh_DAr_90
print("  [PASS] Parameter-free non-regenerative finite-inventory exhaustion criterion verified.")

# =============================================================================
# VERIFICATION BLOCK 8: HISTORY C — 400 s ITER RATCHETING WITH FULL UNCERTAINTIES
# =============================================================================
print("\n=== BLOCK 8: HISTORY C — REGENERATIVE 400 s ITER BURN (C1 UNRESOLVED He, C2 Y=0, C3 RESOLVED D) ===")
iter_freqs = [1.0, 5.0, 10.0, 20.0, 50.0]
hc_iter = {}
hc_iter_1400 = {}
for f_e in iter_freqs:
    Fp = paschalidis_iter_F_perp(f_e, worst=False)
    hc_iter[f_e] = {kr: find_h_crit(Fp, kappa_r=kr, T_ss=1200.0, q_ss=10e6, pulse_type='eich')
                    for kr in [0.002, 0.006, 0.010]}
    hc_iter_1400[f_e] = find_h_crit(Fp, kappa_r=0.006, T_ss=1400.0, q_ss=10e6, pulse_type='eich')
    print(f"  ITER Eich f={f_e:4.1f} Hz (F={Fp/1e6:.3f} MJ/m^2): "
          f"h_crit@1200K = {hc_iter[f_e][0.002]*1e6:.3f} (kr=0.002), "
          f"{hc_iter[f_e][0.006]*1e6:.3f} (kr=0.006), {hc_iter[f_e][0.010]*1e6:.3f} um (kr=0.010) | "
          f"h_crit@1400K (kr=0.006) = {hc_iter_1400[f_e]*1e6:.3f} um")
for f_e in [5.0, 10.0, 20.0, 50.0]:
    assert 0.0 < hc_iter_1400[f_e] < hc_iter[f_e][0.006]

C_low, C_nom = 1.026e-38, 3.20e-38  # Rudakov 2016; Kajita 2022 Fig. 6 (within Petty 2015 [1.80, 3.90]e-38)
v_ann_1400 = 500e-9 / 1800.0
T_burn = 400.0
h0_iter = 1.0e-6

def integrate_history_c_vec(C_val, va, hc, f_e, vs_arr):
    dt_e = 1.0 / f_e
    n_steps = int(round(T_burn * f_e))
    h = np.full_like(vs_arr, h0_iter, dtype=float)
    h_trim = np.zeros_like(vs_arr, dtype=float)
    for _ in range(n_steps):
        hm = h + 0.5 * dt_e * (C_val * Gamma_He / (2.0 * np.maximum(h, 50e-9)) - vs_arr - va)
        h = np.maximum(0.0, h + dt_e * (C_val * Gamma_He / (2.0 * np.maximum(hm, 50e-9)) - vs_arr - va))
        over = h > hc
        if np.any(over):
            h_trim[over] += (h[over] - hc)
            h[over] = hc
    return h_trim * rho_f * 1e6  # mg/m^2

# C1 & C2: 100 eV pure He (Ming Table 1 full MC propagation vs classical sub-threshold Y=0 limit)
N_HC = 20_000
yf_hc = m100['yf_tn'][:N_HC]
yfz_hc = m100['yfz_tn'][:N_HC]
yf_hc_gm = m100['yf_gm'][:N_HC]
yfz_hc_gm = m100['yfz_gm'][:N_HC]
Y_He100_f, Y_He100_fz = MING_TABLE1[100]['flat'][0], MING_TABLE1[100]['fuzz'][0]
s_He100_fz = MING_TABLE1[100]['fuzz'][1]

print("\n  -- History C1 (100 eV He, Ming Table 1 MC, sputtering credit UNRESOLVED) & C2 (Y=0 sub-threshold; self-consistent h_crit(T_ss)) --")
M_ref_check = {}
for Rp in [0.90, 0.98]:
    Gs_pt = (1.0 - Rp) * Gamma_He * Y_He100_f * m_W_atom * 1e6
    Gf_pt = (1.0 - Rp) * Gamma_He * Y_He100_fz * m_W_atom * 1e6
    vs_pt = (Gf_pt * 1e-6) / rho_f
    vs_sd = vs_pt * (s_He100_fz / Y_He100_fz)
    sv_pt = Gs_pt - Gf_pt
    sv_sd = (1.0 - Rp) * Gamma_He * m100['sd_dY'] * m_W_atom * 1e6
    vs_mc = (1.0 - Rp) * Gamma_He * yfz_hc * m_W_atom / rho_f
    sv_mc = (1.0 - Rp) * Gamma_He * (yf_hc - yfz_hc) * m_W_atom * 1e6
    print(f"  Rp={Rp:.2f}: save={sv_pt:.3f}+/-{sv_sd:.3f} mg/(m^2 s) (UNRESOLVED, 0.92sig), "
          f"v_sput={vs_pt*1e9:.3f}+/-{vs_sd*1e9:.3f} nm/s")
    for T_lbl, va, hc_map in [("1200K", 0.0, {f: hc_iter[f][0.006] for f in iter_freqs}),
                              ("1400K", v_ann_1400, hc_iter_1400)]:
        for C_lbl, C_val in [("C_low", C_low), ("C_nom", C_nom)]:
            heq_pt = C_val * Gamma_He / (2.0 * (vs_pt + va))
            heq_mc = C_val * Gamma_He / (2.0 * np.maximum(vs_mc + va, 1e-15))
            parts = []
            for f_e in [5.0, 10.0, 20.0, 50.0]:
                hc = hc_map[f_e]
                M_pt = float(integrate_history_c_vec(C_val, va, hc, f_e, np.array([vs_pt]))[0])
                M_y0 = float(integrate_history_c_vec(C_val, va, hc, f_e, np.array([0.0]))[0])
                M_mc = integrate_history_c_vec(C_val, va, hc, f_e, vs_mc)
                M_ref_check[(Rp, T_lbl, C_lbl, f_e)] = M_pt
                M_init = max(0.0, h0_iter - hc) * rho_f * 1e6
                M_rat_pt = max(0.0, M_pt - M_init)
                v_rat_ana = max(0.0, C_val * Gamma_He / (2.0 * hc) - vs_pt - va)
                if h0_iter >= hc and v_rat_ana > 0:
                    M_rat_ana = v_rat_ana * T_burn * rho_f * 1e6
                    assert abs(M_rat_pt - M_rat_ana) / M_rat_ana < 0.02
                if f_e == 50.0:
                    # Assert 50 Hz thermal shutoff across 100% of MC samples AND Y=0 sub-threshold limit at both 1200 K & 1400 K!
                    assert M_pt == 0.0 and M_y0 == 0.0 and float(np.max(M_mc)) == 0.0
                    parts.append("50Hz:M=0(100%MC,Y=0:0)")
                elif np.all(M_mc > 0):
                    fc_raw = (sv_mc * T_burn) / M_mc
                    fc_pos = np.maximum(0.0, fc_raw)
                    fc_pt = (sv_pt * T_burn) / M_pt
                    assert np.percentile(fc_pos, 16) == 0.0  # Unresolved above zero!
                    parts.append(f"{int(f_e)}Hz:M={M_pt:.0f}[{np.percentile(M_mc,16):.0f}-{np.percentile(M_mc,84):.0f},Y0={M_y0:.0f}]"
                                 f"(fc={fc_pt:.3f};68%[0,{np.percentile(fc_pos,84):.3f}],95%UB={np.percentile(fc_pos,95):.3f})")
                else:
                    p_tr = float(np.mean(M_mc > 0) * 100.0)
                    parts.append(f"{int(f_e)}Hz:M={M_pt:.0f}[{np.percentile(M_mc,16):.0f}-{np.percentile(M_mc,84):.0f},Y0={M_y0:.0f},P>0={p_tr:.0f}%]")
            print(f"    {T_lbl} {C_lbl} (heq={heq_pt*1e6:.2f}[{np.percentile(heq_mc,16)*1e6:.2f}-{np.percentile(heq_mc,84)*1e6:.2f}]um): "
                  + " | ".join(parts))

# Verify that at C_nom (5-20 Hz), reduced thermal margin at 1400 K outweighs 1400 K annealing
for Rp in [0.90, 0.98]:
    for f_e in [5.0, 10.0, 20.0]:
        assert M_ref_check[(Rp, "1400K", "C_nom", f_e)] > M_ref_check[(Rp, "1200K", "C_nom", f_e)]

# Multi-pulse 50 Hz crossover duration in Y_He=0 limit (C_nom) at 1200 K & 1400 K
for T_lbl, va, hc50 in [("1200K", 0.0, hc_iter[50.0][0.006]), ("1400K", v_ann_1400, hc_iter_1400[50.0])]:
    h_t, t_cr, dt_cr = h0_iter, 0.0, 0.1
    while h_t < hc50 and t_cr < 50000.0:
        hm = h_t + 0.5 * dt_cr * (C_nom * Gamma_He / (2.0 * h_t) - va)
        h_t = h_t + dt_cr * (C_nom * Gamma_He / (2.0 * hm) - va)
        t_cr += dt_cr
    print(f"  50 Hz multi-pulse Y=0 crossover (C_nom, {T_lbl}, h_crit={hc50*1e6:.3f} um): t_cross = {t_cr:.0f} s (> 4x 400 s burn)")
    assert t_cr > 1600.0

# Gamma distribution cross-check on baseline 5 Hz 1200 K C_nom
for Rp in [0.90, 0.98]:
    vs_gm = (1.0 - Rp) * Gamma_He * yfz_hc_gm * m_W_atom / rho_f
    sv_gm = (1.0 - Rp) * Gamma_He * (yf_hc_gm - yfz_hc_gm) * m_W_atom * 1e6
    M_gm = integrate_history_c_vec(C_nom, 0.0, hc_iter[5.0][0.006], 5.0, vs_gm)
    fc_gm_raw = (sv_gm * T_burn) / M_gm
    fc_gm_pos = np.maximum(0.0, fc_gm_raw)
    print(f"  Gamma(mv) cross-check 5Hz 1200K C_nom (Rp={Rp:.2f}): M=[{np.percentile(M_gm,16):.0f}-{np.percentile(M_gm,84):.0f}], "
          f"fc 68%=[{np.percentile(fc_gm_pos,16):.3f},{np.percentile(fc_gm_pos,84):.3f}], 95%UB={np.percentile(fc_gm_pos,95):.3f}, "
          f"P(fc<=0)={np.mean(fc_gm_raw<=0)*100:.1f}%")
    assert np.percentile(fc_gm_pos, 16) == 0.0

# C3: Statistically resolved companion sputtering case (Broetzner 2026: 500 eV D @45 deg, Gamma_D=1e23 + 5% He regrowth)
print("\n  -- History C3 (Statistically resolved companion: Broetzner 2026 D 500 eV @45d, Gamma_D=1e23 + He regrowth) --")
yfz_D_mc = sample_truncnorm_pos(Y_D500_fz, s_D500_fz, low=0.0, size=N_HC)
for Rp in [0.90, 0.98]:
    Gs_D = (1.0 - Rp) * 1e23 * Y_D500_f * m_W_atom * 1e6
    Gf_D = (1.0 - Rp) * 1e23 * Y_D500_fz * m_W_atom * 1e6
    sv_D_mc = (1.0 - Rp) * 1e23 * (Y_D500_f - yfz_D_mc) * m_W_atom * 1e6
    vs_D_mc = (1.0 - Rp) * 1e23 * yfz_D_mc * m_W_atom / rho_f
    vs_D_pt = (Gf_D * 1e-6) / rho_f
    heq_D = C_nom * Gamma_He / (2.0 * vs_D_pt)
    parts = []
    for f_e in [5.0, 10.0, 20.0, 50.0]:
        hc = hc_iter[f_e][0.006]
        M_pt = float(integrate_history_c_vec(C_nom, 0.0, hc, f_e, np.array([vs_D_pt]))[0])
        M_mc = integrate_history_c_vec(C_nom, 0.0, hc, f_e, vs_D_mc)
        if f_e == 50.0:
            assert M_pt == 0.0 and float(np.max(M_mc)) == 0.0
            parts.append("50Hz:M=0")
        elif M_pt > 0 and np.all(M_mc > 0):
            fc_mc = (sv_D_mc * T_burn) / M_mc
            fc_pt = ((Gs_D - Gf_D) * T_burn) / M_pt
            assert np.percentile(fc_mc, 2.5) > 0.0  # Strictly positive at >95% confidence!
            parts.append(f"{int(f_e)}Hz:M={M_pt:.0f}[{np.percentile(M_mc,16):.0f}-{np.percentile(M_mc,84):.0f}]"
                         f"(fc={fc_pt:.3f}[68%:{np.percentile(fc_mc,16):.3f}-{np.percentile(fc_mc,84):.3f}])")
        else:
            parts.append(f"{int(f_e)}Hz:M={M_pt:.0f}[{np.percentile(M_mc,16):.0f}-{np.percentile(M_mc,84):.0f}]")
    print(f"  1200K C_nom Rp={Rp:.2f} (save={Gs_D-Gf_D:.3f} mg/m^2/s, heq={heq_D*1e6:.2f}um): " + " | ".join(parts))

print(f"\nALL 8 VERIFICATION BLOCKS PASSED in {time.time() - T_START:.2f} s.")
